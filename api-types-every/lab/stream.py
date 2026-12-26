"""The helper's answer, sent one word at a time, two ways: SSE and WebSocket. Its own small server (port 8001), so that we can pull its plug."""
import asyncio
from fastapi import FastAPI, Request, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"])
WORDS = "Your pizza left the oven two minutes ago . The rider is on Mill Lane now , and should be at your door in about four minutes . Enjoy !".split()


@app.get("/answer")
async def sse(req: Request):
    start = int(req.headers.get("last-event-id", -1)) + 1            # the browser says the last word it got

    async def gen():
        yield "retry: 1000\n\n"
        for i in range(start, len(WORDS)):
            yield f"id: {i}\ndata: {WORDS[i]}\n\n"
            await asyncio.sleep(0.4)
        yield "event: done\ndata: -\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream", headers={"Cache-Control": "no-store"})


@app.websocket("/answer-ws")
async def ws(sock: WebSocket):
    await sock.accept()
    for w in WORDS:
        await sock.send_text(w)
        await asyncio.sleep(0.4)
    await sock.close()
