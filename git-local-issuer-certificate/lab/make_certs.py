"""Certificates for the lab, made at image build time with the cryptography package.

corp-root-ca.crt       "Corp Internal Root CA": your company's own root certificate authority (private: in no
                       public trust store). IT hands it out as a file.
corp-issuing-ca.crt    "Corp Issuing CA 1": the intermediate CA the root signed; it signs the servers below
git.crt / .key         git.corp.internal, valid for a year from the build
git-fullchain.crt      git.crt + corp-issuing-ca.crt: what a correctly set up server sends
mirror.crt / .key      mirror.corp.internal, valid for a year; mirror-fullchain.crt is built on camera
expired.crt / .key     expired.corp.internal, valid 2025-10-01 to 2026-10-01 (expired); expired-fullchain.crt
inspection.pem         "Corp Inspection CA" key + certificate for the network's TLS inspection proxy (mitmproxy
                       reads it as mitmproxy-ca.pem); corp-inspection-ca.crt is its public part
"""
import datetime as dt
import sys
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
now = dt.datetime.now(dt.timezone.utc)


def name(cn):
    return x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Corp Internal"),
                      x509.NameAttribute(NameOID.COMMON_NAME, cn)])


def pem(c):
    return c.public_bytes(serialization.Encoding.PEM)


def pem_key(k):
    return k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())


def ca(cn, signer=None, pathlen=None):
    key = ec.generate_private_key(ec.SECP256R1())
    skey, scert = signer if signer else (key, None)
    issuer = scert.subject if scert else name(cn)
    b = (x509.CertificateBuilder().subject_name(name(cn)).issuer_name(issuer).public_key(key.public_key())
         .serial_number(x509.random_serial_number())
         .not_valid_before(now - dt.timedelta(days=400)).not_valid_after(now + dt.timedelta(days=3650))
         .add_extension(x509.BasicConstraints(ca=True, path_length=pathlen), critical=True)
         .add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), critical=True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False))
    if scert:
        b = b.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(skey.public_key()), critical=False)
    return key, b.sign(skey, hashes.SHA256())


def leaf(host, ca_key, ca_cert, start, end):
    key = ec.generate_private_key(ec.SECP256R1())
    cert = (x509.CertificateBuilder().subject_name(name(host)).issuer_name(ca_cert.subject)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(start).not_valid_after(end)
            .add_extension(x509.SubjectAlternativeName([x509.DNSName(host)]), critical=False)
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()), critical=False)
            .sign(ca_key, hashes.SHA256()))
    return key, cert


rk, rc = ca("Corp Internal Root CA")
ik, ic = ca("Corp Issuing CA 1", signer=(rk, rc), pathlen=0)
(out / "corp-root-ca.crt").write_bytes(pem(rc))
(out / "corp-issuing-ca.crt").write_bytes(pem(ic))
for host, start, end, stem in [
    ("git.corp.internal", now - dt.timedelta(days=1), now + dt.timedelta(days=365), "git"),
    ("mirror.corp.internal", now - dt.timedelta(days=1), now + dt.timedelta(days=365), "mirror"),
    ("expired.corp.internal", dt.datetime(2025, 10, 1, tzinfo=dt.timezone.utc),
     dt.datetime(2026, 10, 1, tzinfo=dt.timezone.utc), "expired"),
]:
    k, c = leaf(host, ik, ic, start, end)
    (out / f"{stem}.key").write_bytes(pem_key(k))
    (out / f"{stem}.crt").write_bytes(pem(c))
    (out / f"{stem}-fullchain.crt").write_bytes(pem(c) + pem(ic))
pk, pc = ca("Corp Inspection CA")
(out / "inspection.pem").write_bytes(pem_key(pk) + pem(pc))
(out / "corp-inspection-ca.crt").write_bytes(pem(pc))
print("certificates in", out)
