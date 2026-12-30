import hashlib
import json
import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


@app.route(route="hello")
def hello(req: func.HttpRequest) -> func.HttpResponse:
    with open(__file__, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    return func.HttpResponse(
        json.dumps({"message": "Hello, trusted code", "hash": digest}),
        mimetype="application/json",
    )
