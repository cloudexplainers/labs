"""Says hello to 20 famous websites once in each version, SSL 3.0 to TLS 1.3, and notes who answers. One ordinary handshake a version, no page is
asked for, then we hang up. First a control: our own SSL 3 server has to answer the same hello, or a "no" would prove nothing. Prints JSON."""
import json, re, subprocess, time
from concurrent.futures import ThreadPoolExecutor

O = "/opt/ssl3/bin/openssl"
SITES = ["www.google.com", "www.youtube.com", "www.facebook.com", "www.instagram.com", "www.wikipedia.org", "www.amazon.com", "www.reddit.com", "www.netflix.com", "www.microsoft.com", "www.apple.com",
         "www.linkedin.com", "x.com", "www.whatsapp.com", "github.com", "chatgpt.com", "www.yahoo.com", "www.ebay.com", "www.paypal.com", "www.bbc.com", "www.nytimes.com"]
VERS = [("SSL 3.0", "-ssl3", "SSLv3"), ("TLS 1.0", "-tls1", "TLSv1"), ("TLS 1.1", "-tls1_1", "TLSv1.1"), ("TLS 1.2", "-tls1_2", "TLSv1.2"), ("TLS 1.3", "-tls1_3", "TLSv1.3")]


def hello(host, port, flag, want):
    for attempt in (1, 2):
        sni = [] if flag == "-ssl3" else ["-servername", host]          # SSL 3 has no field for the site's name
        try:
            r = subprocess.run([O, "s_client", "-connect", f"{host}:{port}", *sni, flag, "-cipher", "ALL:@SECLEVEL=0"], input="", capture_output=True, text=True, timeout=12)
            t = r.stdout + r.stderr
        except subprocess.TimeoutExpired:
            t = "timeout"
        m = re.search(r"Protocol\s*:\s*(\S+)", t) or re.search(r"New, (\S+), Cipher is (?!\(NONE\))", t)
        c = re.search(r"Cipher is (\S+)", t)
        if c and c.group(1) != "(NONE)" and m and m.group(1).rstrip(",") == want:
            return {"yes": True, "said": c.group(1)}
        why = (re.search(r"SSL alert number \d+|alert [a-z ]+|unexpected eof[a-z ]*|timeout|errno=\d+|unsupported protocol|wrong version number", t) or ["?"])[0]
        if why not in ("timeout", "?", "errno=104", "errno=110"): break
        time.sleep(1)
    return {"yes": False, "said": why}


subprocess.run(f"cd /tmp && {O} req -x509 -newkey rsa:2048 -nodes -keyout k.pem -out c.pem -days 30 -subj /CN=control 2>/dev/null", shell=True, check=True)
srv = subprocess.Popen([O, "s_server", "-ssl3", "-cert", "/tmp/c.pem", "-key", "/tmp/k.pem", "-accept", "4433", "-cipher", "ALL:@SECLEVEL=0", "-quiet"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
control = {n: hello("127.0.0.1", 4433, f, w) for n, f, w in VERS}
srv.kill()
assert control["SSL 3.0"]["yes"], control
with ThreadPoolExecutor(5) as ex:
    rows = list(ex.map(lambda s: {"site": s, **{n: hello(s, 443, f, w) for n, f, w in VERS}}, SITES))


def cert(host):
    t = subprocess.run(f"openssl s_client -connect {host}:443 -servername {host} </dev/null 2>/dev/null | openssl x509 -noout -text", shell=True, capture_output=True, text=True).stdout
    return t


ours = cert("cloudexplainers.com")
certs = {s: cert(s) for s in SITES}
print(json.dumps({"when": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "client": subprocess.run([O, "version"], capture_output=True, text=True).stdout.strip(), "control": control, "rows": rows,
                  "totals": {n: sum(r[n]["yes"] for r in rows) for n, _, _ in VERS}, "our_cert": ours,
                  "words_in_certs": {s: {"SSL": len(re.findall("SSL", c)), "TLS": len(re.findall("TLS", c)), "issuer": (re.search(r"Issuer: (.*)", c) or ["", ""])[1]} for s, c in certs.items()}}, indent=1))
