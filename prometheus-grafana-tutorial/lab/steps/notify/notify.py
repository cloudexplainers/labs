# Stands in for Slack or email: prints each alert Alertmanager sends it.
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer


class Hook(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        for alert in body["alerts"]:
            print(datetime.now().strftime("%H:%M:%S"), alert["status"].upper(), alert["labels"]["alertname"],
                  "-", alert["annotations"].get("summary", ""), flush=True)
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


HTTPServer(("", 5001), Hook).serve_forever()
