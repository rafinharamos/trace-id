from rest_framework.decorators import api_view
from rest_framework.response import Response
from huble_core import CANON_TRACE_HEADER

@api_view(["GET"])
def alpha(request):
    tid = request.headers.get(CANON_TRACE_HEADER, "")
    return Response({"from": "django_api", "endpoint": "alpha", "trace_id_on_request": tid})

@api_view(["GET"])
def beta(request):
    tid = request.headers.get(CANON_TRACE_HEADER, "")
    return Response({"from": "django_api", "endpoint": "beta", "trace_id_on_request": tid})
