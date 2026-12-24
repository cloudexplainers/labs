"""The website of P255's lab: clinic.test and mail.test on one machine. It answers over HTTPS and writes one line per visit:
the address the visit came from, who is signed in (from the cookie), and the page."""
import http.server, pathlib, ssl, sys

HERE = pathlib.Path(__file__).parent
LOG = pathlib.Path("/var/log/visits.log")


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        host = self.headers.get("Host", "?").split(":")[0]
        who = "not signed in"
        for c in self.headers.get("Cookie", "").split(";"):
            if c.strip().startswith("session="):
                who = "signed in as " + c.strip()[8:]
        ip = self.client_address[0]
        if self.path != "/favicon.ico":
            with LOG.open("a") as f:
                f.write(f"{ip}  {host}{self.path}  {who}\n")
        extra = {}
        if self.path == "/whoami":
            body, kind = f"You are visiting from {ip}\n".encode(), "text/plain"
        elif host == "clinic.test" and self.path in ("/", "/login"):
            if self.path == "/login":
                extra["Set-Cookie"] = "session=sam; Path=/"
            body, kind = (HERE / "clinic.html").read_text().replace("{{IP}}", ip).encode(), "text/html; charset=utf-8"
        else:
            body, kind = b"ok\n", "text/plain"
        self.send_response(200)
        for k, v in {"Content-Type": kind, "Content-Length": str(len(body)), "Cache-Control": "no-store", **extra}.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


s = http.server.ThreadingHTTPServer(("", 443), H)
c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
c.load_cert_chain("/etc/lab/site.crt", "/etc/lab/site.key")
s.socket = c.wrap_socket(s.socket, server_side=True, do_handshake_on_connect=False)
s.serve_forever()
