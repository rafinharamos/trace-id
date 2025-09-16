from django.http import HttpRequest, HttpResponse
from huble_core import (
    CANON_TRACE_HEADER, get_or_create_trace_id,
    set_current_trace_id, reset_current_trace_id,
    install_outbound_patches,
)

install_outbound_patches()

class HubleTraceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        trace_id, _ = get_or_create_trace_id(request.headers)
        token = set_current_trace_id(trace_id)
        try:
            response = self.get_response(request)
        finally:
            reset_current_trace_id(token)
        response[CANON_TRACE_HEADER] = trace_id
        return response
