# Your app: a tiny web app that says which server answered. It reads two settings from its environment.
import os
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer

GREETING = os.environ.get("GREETING", "Hello")
PORT = int(os.environ.get("PORT", "8000"))


class App(BaseHTTPRequestHandler):
    def do_GET(self):
        body = f"{GREETING} from {socket.gethostname()}\n".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(body)


HTTPServer(("0.0.0.0", PORT), App).serve_forever()
