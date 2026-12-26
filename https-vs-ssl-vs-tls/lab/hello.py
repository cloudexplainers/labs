#!/usr/bin/env python3
"""hello <site>: says hello once in each version, SSL 3.0 to TLS 1.3, prints who gets an answer, and hangs up. Needs an OpenSSL built with SSL 3 (lab/Dockerfile)."""
import re, subprocess, sys
for name, flag in [("SSL 3.0", "-ssl3"), ("TLS 1.0", "-tls1"), ("TLS 1.1", "-tls1_1"), ("TLS 1.2", "-tls1_2"), ("TLS 1.3", "-tls1_3")]:
    r = subprocess.run(["/opt/ssl3/bin/openssl", "s_client", "-connect", sys.argv[1] + ":443", *([] if flag == "-ssl3" else ["-servername", sys.argv[1]]), flag, "-cipher", "ALL:@SECLEVEL=0"], input="", capture_output=True, text=True, timeout=12)
    ok = re.search(r"Cipher is (?!\(NONE\))\S+", r.stdout)
    print(f"{name}   {'answers' if ok else 'refused'}")
