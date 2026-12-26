"""Adds to demo_output.json what the recordings showed and the sentences we quote from other people's pages (read 2026-12-25)."""
import json
from pathlib import Path
F = Path(__file__).resolve().parents[1] / "demo_output.json"
D = json.loads(F.read_text())
D["lines"] = {"cmd": "film.py lines: one page, the same sentence over SSE (EventSource) and over a WebSocket; the stream server is stopped for about 3 seconds, then started again",
              "out": "SSE: connected -> redialing... -> connected -> finished: \"Your pizza left the oven two minutes ago. The rider is on Mill Lane now, and should be at your door in about four minutes. Enjoy!\"\nWebSocket: connected -> line dead, stopped at \"The rider\"",
              "note": "the browser's EventSource reconnects by itself and sends the last event's id; our server carries on from that id. The WebSocket page has no reconnect code"}
D["met"] = {"cmd": "Chromium: https://collectionapi.metmuseum.org/public/collection/v1/objects/436535, then .../436121", "out": "title: Wheat Field with Cypresses, artist: Vincent van Gogh\ntitle: A Woman Seated beside a Vase of Flowers (Madame Paul Valpinçon?), artist: Edgar Degas", "note": "public domain, no key needed"}
S = {
    "src_postman": ("Postman, 2025 State of the API", "“we surveyed over 5,700 developers, architects, and executives across the globe” ... “REST still dominates at 93%” ... “Webhooks (50%), WebSockets (35%), and GraphQL (33%)”", "https://www.postman.com/state-of-api/2025/"),
    "src_graphql": ("Facebook engineering, September 14, 2015", "“Back in 2012, we began an effort to rebuild Facebook’s native mobile applications.”", "https://engineering.fb.com/2015/09/14/core-infra/graphql-a-data-query-language/"),
    "src_stripe": ("Stripe docs, webhooks", "“Stripe attempts to deliver events to your destination for up to three days with an exponential back off in live mode.” ... “Without verification, an attacker could send fake webhook events to your endpoint to trigger actions like fulfilling orders”", "https://docs.stripe.com/webhooks"),
    "src_soap": ("W3C, SOAP 1.1", "“W3C Note 08 May 2000”", "https://www.w3.org/TR/2000/NOTE-SOAP-20000508/"),
    "src_grpcweb": ("gRPC blog, the state of gRPC in the browser", "“It is currently impossible to implement the HTTP/2 gRPC spec in the browser” ... “A mandatory proxy for translating between gRPC-Web requests and gRPC HTTP/2 responses.”", "https://grpc.io/blog/state-of-grpc-web/"),
    "src_discord": ("Discord developer docs, Gateway", "“The Gateway API lets apps open secure WebSocket connections with Discord to receive events”", "https://docs.discord.com/developers/events/gateway"),
    "src_openai": ("OpenAI docs, streaming", "“Learn how to stream model responses from the OpenAI API using server-sent events.”", "https://developers.openai.com/api/docs/guides/streaming-responses"),
    "src_claude": ("Claude docs, streaming", "“incrementally stream the response using server-sent events (SSE)”", "https://platform.claude.com/docs/en/build-with-claude/streaming"),
    "src_sse": ("HTML standard, server-sent events", "“Clients will reconnect if the connection is closed”", "https://html.spec.whatwg.org/multipage/server-sent-events.html"),
    "src_mcp": ("MCP specification 2026-07-28, Streamable HTTP", "“The client sends every JSON-RPC request or notification as its own HTTP POST. The server answers each request with either a single JSON object or a Server-Sent Events (SSE) stream”", "https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http"),
}
for k, (cmd, out, url) in S.items():
    D[k] = {"cmd": cmd, "out": out, "source": url, "on": "source"}
F.write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n")
