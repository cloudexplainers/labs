"""A tap on the wire: passes everything between the app (port 8080) and the shop (port 8000) and counts every byte. Port 8081 reads the count."""
import asyncio, json
C = {"up": 0, "down": 0, "connections": 0}


async def pipe(r, w, k):
    try:
        while (b := await r.read(65536)):
            C[k] += len(b)
            w.write(b)
            await w.drain()
    except Exception:
        pass
    finally:
        w.close()


async def conn(r, w):
    C["connections"] += 1
    r2, w2 = await asyncio.open_connection("127.0.0.1", 8000)
    await asyncio.gather(pipe(r, w2, "up"), pipe(r2, w, "down"))


async def read(r, w):
    line = (await r.readline()).decode()
    b = json.dumps(C).encode()
    if "reset" in line:
        C.update(up=0, down=0, connections=0)
    w.write(b"HTTP/1.1 200 OK\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % len(b) + b)
    await w.drain()
    w.close()


async def main():
    await asyncio.start_server(conn, "127.0.0.1", 8080)
    s = await asyncio.start_server(read, "127.0.0.1", 8081)
    await s.serve_forever()
asyncio.run(main())
