"""Tiny WSGI app for the P179 Nginx tutorial lab.
Runs as two instances (app-1 on 127.0.0.1:8001, app-2 on 127.0.0.1:8002) via gunicorn.
"""
import json
import os
import time

SERVER_NAME = os.environ.get("APP_NAME", "app-1")


def app(environ, start_response):
    path = environ.get("PATH_INFO", "/")
    if path == "/api/orders":
        body = json.dumps({"server": SERVER_NAME, "status": "ok", "orders": 42}) + "\n"
        start_response("200 OK", [("Content-Type", "application/json")])
        return [body.encode()]
    if path == "/api/whoami":
        body = json.dumps({
            "server": SERVER_NAME,
            "remote_addr": environ.get("REMOTE_ADDR", ""),
            "x_real_ip": environ.get("HTTP_X_REAL_IP", ""),
            "x_forwarded_for": environ.get("HTTP_X_FORWARDED_FOR", ""),
            "host": environ.get("HTTP_HOST", ""),
        }) + "\n"
        start_response("200 OK", [("Content-Type", "application/json")])
        return [body.encode()]
    if path == "/api/slow":
        time.sleep(2.0)
        body = json.dumps({"server": SERVER_NAME, "slow": True}) + "\n"
        start_response("200 OK", [("Content-Type", "application/json")])
        return [body.encode()]
    body = json.dumps({"error": "not found", "path": path}) + "\n"
    start_response("404 Not Found", [("Content-Type", "application/json")])
    return [body.encode()]
