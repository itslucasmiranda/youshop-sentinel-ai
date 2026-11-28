import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI
import fastapi.routing
from sentinel.api import router
from sentinel.data import seed_demo

os.environ["SENTINEL_LOCAL_AI"] = "0"
seed_demo(Path("sentinel-demo.sqlite3"))
app = FastAPI()
app.include_router(router)

# This Python interpreter already runs in a dedicated browser worker.
async def in_worker(function, *args, **kwargs):
    return function(*args, **kwargs)

fastapi.routing.run_in_threadpool = in_worker


async def call_api(method, url, body):
    parts = urlsplit(url)
    scope = dict(type="http", asgi={"version": "3.0"}, http_version="1.1",
                 scheme="https", method=method, path=parts.path, raw_path=parts.path.encode(),
                 query_string=parts.query.encode(), root_path="", server=("demo", 443),
                 client=("visitante", 0), headers=[(b"content-type", b"application/json")])
    messages = []

    async def receive():
        return {"type": "http.request", "body": body.encode(), "more_body": False}

    async def send(message):
        messages.append(message)

    await app(scope, receive, send)
    status = messages[0]["status"]
    payload = b"".join(message.get("body", b"") for message in messages[1:])
    return json.dumps({"status": status, "body": payload.decode()})
