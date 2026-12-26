#!/usr/bin/env python3
"""The lab's way out to the real internet (P269), for a machine whose only exit is an HTTPS proxy. Runs on the lab's host.
  :5443  takes any HTTPS connection the home router sends out, reads the site's name from it (SNI) and joins it to that same site
  :5353  answers DNS for 8.8.8.8 with Google's real public DNS (dns.google), :5354 for everything else with Cloudflare's
Nothing is changed or blocked here: what gets blocked in the video is blocked by Pi-hole. HTTPS records (type 65) get an empty answer."""
import asyncio, os, ssl, struct, sys, time
from urllib.parse import urlparse

PX = urlparse(os.environ["HTTPS_PROXY"])
CTX = ssl.create_default_context(cafile=os.environ.get("LAB_CA", "/root/.ccr/ca-bundle.crt"))


def sni(b):
    try:
        p = 43; p += 1 + b[p]; p += 2 + struct.unpack(">H", b[p:p + 2])[0]; p += 1 + b[p]
        end = p + 2 + struct.unpack(">H", b[p:p + 2])[0]; p += 2
        while p < end:
            t, n = struct.unpack(">HH", b[p:p + 4]); p += 4
            if t == 0:
                return b[p + 5:p + 5 + struct.unpack(">H", b[p + 3:p + 5])[0]].decode()
            p += n
    except Exception:
        return None


async def connect(host, tls=None):
    r, w = await asyncio.open_connection(PX.hostname, PX.port)
    w.write(f"CONNECT {host}:443 HTTP/1.1\r\nHost: {host}:443\r\n\r\n".encode())
    head = await asyncio.wait_for(r.readuntil(b"\r\n\r\n"), 30)
    if b" 200" not in head.split(b"\r\n")[0]:
        w.close(); raise OSError(head.split(b"\r\n")[0].decode())
    if tls:
        await w.start_tls(CTX, server_hostname=host)
    return r, w


async def pump(r, w):
    try:
        while (d := await r.read(65536)):
            w.write(d); await w.drain()
    except Exception:
        pass
    finally:
        try: w.close()
        except Exception: pass


async def site(r, w):
    try:
        first = await asyncio.wait_for(r.readexactly(5), 30)
        first += await asyncio.wait_for(r.readexactly(struct.unpack(">H", first[3:5])[0]), 30)
        name = sni(first)
        if not name:
            w.close(); return
        ur, uw = await connect(name)
        uw.write(first)
        await asyncio.gather(pump(r, uw), pump(ur, w))
    except Exception as e:
        print(time.strftime("%T"), "site", locals().get("name"), repr(e)[:120], file=sys.stderr, flush=True)
        w.close()


class DoH:
    """A few kept-open connections to one DNS-over-HTTPS server."""
    def __init__(self, host): self.host, self.free, self.sem = host, [], asyncio.Semaphore(12)

    async def ask(self, q):
        async with self.sem:
            for i in range(3):
                try:
                    r, w = self.free.pop() if self.free and not i else await connect(self.host, tls=True)
                    w.write(f"POST /dns-query HTTP/1.1\r\nHost: {self.host}\r\ncontent-type: application/dns-message\r\naccept: application/dns-message\r\ncontent-length: {len(q)}\r\n\r\n".encode() + q)
                    head = (await asyncio.wait_for(r.readuntil(b"\r\n\r\n"), 8)).decode().lower()
                    body = await r.readexactly(int(head.split("content-length:")[1].split("\r\n")[0]))
                    self.free.append((r, w))
                    return body
                except Exception as e:
                    err = e
            print("dns", self.host, repr(err)[:120], file=sys.stderr, flush=True)


def qtype(q):
    p = 12
    while q[p]: p += 1 + q[p]
    return struct.unpack(">H", q[p + 1:p + 3])[0], p + 5


class Udp(asyncio.DatagramProtocol):
    def __init__(self, doh): self.doh = doh
    def connection_made(self, t): self.t = t
    def datagram_received(self, q, a): asyncio.ensure_future(self.go(q, a))
    async def go(self, q, a):
        ans = await answer(self.doh, q)
        if ans: self.t.sendto(ans if len(ans) < 1400 else ans[:2] + bytes([ans[2] | 2]) + ans[3:12][:1] + q[4:6] + b"\0" * 6 + q[12:qtype(q)[1]], a)


async def answer(doh, q):
    t, end = qtype(q)
    if t == 65:
        return q[:2] + b"\x81\x80" + q[4:6] + b"\0" * 6 + q[12:end]
    return await doh.ask(q)


async def tcp(doh, r, w):
    try:
        while True:
            q = await r.readexactly(struct.unpack(">H", await r.readexactly(2))[0])
            a = await answer(doh, q); w.write(struct.pack(">H", len(a)) + a); await w.drain()
    except Exception:
        w.close()


async def main():
    loop = asyncio.get_running_loop()
    await asyncio.start_server(site, "0.0.0.0", 5443)
    for port, host in ((5353, "dns.google"), (5354, "cloudflare-dns.com")):
        d = DoH(host)
        await loop.create_datagram_endpoint(lambda d=d: Udp(d), local_addr=("0.0.0.0", port))
        await asyncio.start_server(lambda r, w, d=d: tcp(d, r, w), "0.0.0.0", port)
    print("internet up", flush=True)
    await asyncio.Event().wait()

asyncio.run(main())
