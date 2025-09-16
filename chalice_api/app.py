from huble_chalice import HubleChalice
from huble_core import CANON_TRACE_HEADER

app = HubleChalice(app_name='chalice-api')

@app.route('/gamma', methods=['GET'])
def gamma():
    return {
        "from": "chalice_api",
        "endpoint": "gamma",
        "trace_id_on_request": app.current_request.headers.get(CANON_TRACE_HEADER, ""),
    }

@app.route('/health', methods=['GET'])
def health():
    return {"ok": True}
