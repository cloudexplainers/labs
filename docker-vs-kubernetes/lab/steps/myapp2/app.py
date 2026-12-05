# Your web app: it answers with its version and the name of the machine (or pod) it runs on.
import os
import signal
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "2"
HOST = socket.gethostname()


class App(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/v":
            self.reply(VERSION)
        elif self.path == "/crash":
            self.reply("crashing\n")
            os._exit(1)
        else:
            self.reply(f"myapp v{VERSION} on {HOST}\n")

    def reply(self, body):
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        self.wfile.flush()

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("", 8080), App)


def stop(*_):
    # Asked to stop: finish answering for two seconds, then shut down.
    threading.Thread(target=lambda: (time.sleep(2), server.shutdown())).start()


signal.signal(signal.SIGTERM, stop)
print(f"myapp v{VERSION} listening on port 8080", flush=True)
server.serve_forever()
