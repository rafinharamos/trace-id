from functools import wraps
from chalice import Chalice, Response
from typing import Any

from huble_core import (
    CANON_TRACE_HEADER,
    get_or_create_trace_id,
    set_current_trace_id,
    reset_current_trace_id,
    install_outbound_patches,
)

class HubleChalice(Chalice):
    def __init__(self, *args, install_patches: bool = True, **kwargs):
        super().__init__(*args, **kwargs)
        if install_patches:
            install_outbound_patches()

    def route(self, *args, **kwargs):
        base_decorator = super().route(*args, **kwargs)

        def decorator(func):
            @wraps(func)
            def wrapped(*f_args, **f_kwargs):
                headers = self.current_request.headers or {}
                trace_id, _ = get_or_create_trace_id(headers)
                token = set_current_trace_id(trace_id)
                try:
                    result: Any = func(*f_args, **f_kwargs)
                    if isinstance(result, Response):
                        if CANON_TRACE_HEADER not in (result.headers or {}):
                            result.headers[CANON_TRACE_HEADER] = trace_id
                        return result
                    return Response(body=result, status_code=200, headers={CANON_TRACE_HEADER: trace_id})
                finally:
                    reset_current_trace_id(token)

            return base_decorator(wrapped)
        return decorator
