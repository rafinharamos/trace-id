import os
import httpx
from fastapi import FastAPI, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
import logging

from huble_core import (
    CANON_TRACE_HEADER, get_or_create_trace_id,
    set_current_trace_id, reset_current_trace_id,
    install_outbound_patches,
)

install_outbound_patches()

log = logging.getLogger("bff")
logging.basicConfig(level=logging.INFO)

class HubleTraceMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        trace_id, _ = get_or_create_trace_id(request.headers)
        token = set_current_trace_id(trace_id)
        try:
            response: Response = await call_next(request)
        finally:
            reset_current_trace_id(token)
        response.headers[CANON_TRACE_HEADER] = trace_id
        return response

app = FastAPI()
app.add_middleware(HubleTraceMiddleware)

DJANGO_BASE = os.getenv("DJANGO_BASE", "http://djangoapi:8000")
CHALICE_BASE = os.getenv("CHALICE_BASE", "http://chaliceapi:8000")

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/fanout")
async def fanout():
    async with httpx.AsyncClient(timeout=5.0) as client:
        r1 = await client.get(f"{DJANGO_BASE}/alpha");  r1.raise_for_status()
        r2 = await client.get(f"{DJANGO_BASE}/beta");   r2.raise_for_status()
        r3 = await client.get(f"{CHALICE_BASE}/gamma"); r3.raise_for_status()
    return {
        "from": "fastapi_bff",
        "alpha": r1.json(),
        "beta":  r2.json(),
        "gamma": r3.json(),
    }

@app.get("/echo")
def echo(request: Request):
    tid = request.headers.get(CANON_TRACE_HEADER, "")
    return {"from": "fastapi_bff", "trace_id_on_request": tid}

@app.get("/debug/fanout_headers")
async def fanout_headers(request: Request):
    inbound = request.headers.get(CANON_TRACE_HEADER)

    async with httpx.AsyncClient(timeout=5.0) as client:
        r1 = await client.get(f"{DJANGO_BASE}/alpha")
        r2 = await client.get(f"{DJANGO_BASE}/beta")
        r3 = await client.get(f"{CHALICE_BASE}/gamma")

    sent = {
        "django_alpha": r1.request.headers.get(CANON_TRACE_HEADER),
        "django_beta":  r2.request.headers.get(CANON_TRACE_HEADER),
        "chalice_gamma": r3.request.headers.get(CANON_TRACE_HEADER),
    }
    received = {
        "django_alpha": r1.headers.get(CANON_TRACE_HEADER),
        "django_beta":  r2.headers.get(CANON_TRACE_HEADER),
        "chalice_gamma": r3.headers.get(CANON_TRACE_HEADER),
    }

    return {
        "bff_inbound_header": inbound,
        "sent_to_upstream": sent,
        "received_from_upstream": received,
        "checks": {
            "sent_all_present": all(bool(v) for v in sent.values()),
            "received_all_present": all(bool(v) for v in received.values()),
            "echo_match_django_alpha": sent["django_alpha"] == received["django_alpha"],
            "echo_match_django_beta":  sent["django_beta"]  == received["django_beta"],
            "echo_match_chalice":      sent["chalice_gamma"] == received["chalice_gamma"],
        },
    }
