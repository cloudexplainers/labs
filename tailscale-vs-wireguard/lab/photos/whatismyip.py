"""The lab's "what is my IP" page: it answers with the address the visitor came from."""
import http.server


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(f"{self.client_address[0]}\n".encode())

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(("", 80), H).serve_forever()
