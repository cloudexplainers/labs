#!/usr/bin/env python3
"""Counts what one PC does on the network while nobody touches it (runs on os-lab, on the lab's own bridge).
  sudo python3 quiet.py win run1 3600     -> /lab/raw/quiet-win-run1.{pcap,json}
Names come from the DNS queries on the wire, plus the server names in TLS and QUIC hellos, so encrypted DNS does not hide a site.
MB are whole Ethernet frames between the PC and the internet; traffic that stays on the bridge is left out."""
import json, subprocess, sys, time

IP = {"win": "10.77.0.11", "mint": "10.77.0.12"}
pc, tag, secs = sys.argv[1], sys.argv[2], int(sys.argv[3])
out, ip = f"/lab/raw/quiet-{pc}-{tag}", IP[pc]
start = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
subprocess.run(["timeout", str(secs), "tcpdump", "-Z", "root", "-i", "br-lab", "-w", out + ".pcap", "host", ip], stderr=subprocess.DEVNULL)


def fields(flt, *names):
    r = subprocess.run(["tshark", "-r", out + ".pcap", "-Y", flt, "-T", "fields", *sum((["-e", n] for n in names), [])], capture_output=True, text=True, check=True)
    return [l.split("\t") for l in r.stdout.splitlines()]


def size(flt):
    return sum(int(r[0]) for r in fields(flt, "frame.len"))


away = "ip && !(ip.addr == 10.77.0.1) && !(ip.dst == 10.77.0.255) && !(ip.dst >= 224.0.0.0)"
dns = sorted({r[0].lower() for r in fields(f"dns.flags.response == 0 && ip.src == {ip} && udp.dstport == 53", "dns.qry.name") if r[0]})
sni = sorted({r[0].lower() for r in fields(f"tls.handshake.extensions_server_name && ip.src == {ip}", "tls.handshake.extensions_server_name") if r[0]})
res = {"pc": pc, "run": tag, "start": start, "seconds": secs, "dns_names": dns, "tls_names": sni, "names": sorted(set(dns) | set(sni)),
       "tcp_connections_opened": len(fields(f"tcp.flags.syn == 1 && tcp.flags.ack == 0 && ip.src == {ip}", "tcp.stream")),
       "sent_bytes": size(f"{away} && ip.src == {ip}"), "received_bytes": size(f"{away} && ip.dst == {ip}")}
json.dump(res, open(out + ".json", "w"), indent=1)
print({k: (len(v) if isinstance(v, list) else v) for k, v in res.items()})
