#!/usr/bin/env python3
"""Lab only: takes each app through its first-run questions and fills it with made-up data, over its own API.
Usage: SERVER=thinkpad python3 setup.py <seed dir> [app ...]      (only the standard library)"""
import base64, json, os, sys, time, urllib.parse, urllib.request, uuid
from pathlib import Path
H = os.environ.get("LAB_HOST", "localhost"); SEED = Path(sys.argv[1]); PW = "lab-only-pass-1"
env = dict(l.split("=", 1) for l in Path(os.environ.get("LAB_ENV", ".env")).read_text().splitlines() if "=" in l and not l.startswith("#"))


def http(port, path, method="GET", body=None, head=None, raw=False, form=None):
    h = dict(head or {}); data = None
    if form is not None:
        data = urllib.parse.urlencode(form).encode(); h["Content-Type"] = "application/x-www-form-urlencoded"
    elif isinstance(body, bytes):
        data = body
    elif body is not None:
        data = json.dumps(body).encode(); h.setdefault("Content-Type", "application/json")
    with urllib.request.urlopen(urllib.request.Request(f"http://{H}:{port}{path}", data, h, method=method), timeout=90) as r:
        out = r.read()
    return out if raw or not out else json.loads(out)


def multipart(fields, name, fname, blob, mime):
    b = uuid.uuid4().hex; out = b""
    for k, v in fields.items():
        out += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    return out + f'--{b}\r\nContent-Disposition: form-data; name="{name}"; filename="{fname}"\r\nContent-Type: {mime}\r\n\r\n'.encode() + blob + f"\r\n--{b}--\r\n".encode(), {"Content-Type": f"multipart/form-data; boundary={b}"}


def immich():
    me = {"email": "you@example.com", "password": PW}
    try:
        http(2283, "/api/auth/admin-sign-up", "POST", {**me, "name": "You"})
    except urllib.error.HTTPError:
        pass
    a = {"Authorization": "Bearer " + http(2283, "/api/auth/login", "POST", me)["accessToken"]}
    http(2283, "/api/system-metadata/admin-onboarding", "POST", {"isOnboarded": True}, a)
    for i, f in enumerate(sorted((SEED / "photos").glob("*.jpg"))):
        ts = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(f.stat().st_mtime))
        body, h = multipart({"deviceAssetId": f.name, "deviceId": "lab", "fileCreatedAt": ts, "fileModifiedAt": ts}, "assetData", f.name, f.read_bytes(), "image/jpeg")
        http(2283, "/api/assets", "POST", body, {**a, **h})
    print("immich:", http(2283, "/api/assets/statistics", head=a))


def jellyfin():
    auth = 'MediaBrowser Client="lab", Device="lab", DeviceId="lab", Version="1"'
    if not http(8096, "/System/Info/Public")["StartupWizardCompleted"]:
        http(8096, "/Startup/Configuration", "POST", {"ServerName": "home", "UICulture": "en-US", "MetadataCountryCode": "US", "PreferredMetadataLanguage": "en"})
        http(8096, "/Startup/User"); http(8096, "/Startup/User", "POST", {"Name": "you", "Password": PW}); http(8096, "/Startup/Complete", "POST")
    tok = http(8096, "/Users/AuthenticateByName", "POST", {"Username": "you", "Pw": PW}, {"Authorization": auth})["AccessToken"]
    h = {"Authorization": auth + f', Token="{tok}"'}
    if not http(8096, "/Library/VirtualFolders", head=h):
        http(8096, "/Library/VirtualFolders?name=Films&collectionType=movies&refreshLibrary=true", "POST", {"LibraryOptions": {"PathInfos": [{"Path": "/films"}]}}, h)
    time.sleep(3); http(8096, "/Library/Refresh", "POST", head=h)
    for _ in range(12):
        time.sleep(4); it = http(8096, "/Items?Recursive=true&IncludeItemTypes=Movie", head=h)["Items"]
        if len(it) >= len(list((SEED / "films").iterdir())) and all(i["ImageTags"].get("Primary") for i in it):
            break
    print("jellyfin:", [(i["Name"], bool(i["ImageTags"].get("Primary"))) for i in it])


def nextcloud():
    a = {"Authorization": "Basic " + base64.b64encode(f"you:{env['NEXTCLOUD_PASSWORD']}".encode()).decode()}
    for d in ("Taxes", "House", "Holiday plans"):
        try:
            http(8080, "/remote.php/dav/files/you/" + urllib.parse.quote(d), "MKCOL", head=a, raw=True)
        except urllib.error.HTTPError as e:
            assert e.code == 405, e
    for f in sorted((SEED / "pdf").glob("*.pdf")) + sorted((SEED / "paper").glob("*.jpg"))[:3]:
        http(8080, f"/remote.php/dav/files/you/House/{f.name}", "PUT", f.read_bytes(), a, raw=True)
    print("nextcloud: files in place")


def paperless():
    a = {"Authorization": "Token " + http(8000, "/api/token/", "POST", {"username": "you", "password": env["PAPERLESS_PASSWORD"]})["token"]}
    n = http(8000, "/api/documents/", head=a)["count"]
    if n == 0:
        for f in sorted((SEED / "paper").glob("*.jpg")):
            body, h = multipart({"title": f.stem}, "document", f.name, f.read_bytes(), "image/jpeg"); http(8000, "/api/documents/post_document/", "POST", body, {**a, **h})
    for _ in range(40):
        time.sleep(3); n = http(8000, "/api/documents/", head=a)["count"]
        if n >= 6:
            break
    hit = http(8000, "/api/documents/?query=" + urllib.parse.quote("washing machine"), head=a)
    print("paperless:", n, "papers; 'washing machine' finds", [d["title"] for d in hit["results"]])


def mealie():
    tok = None
    for u, p in (("you@example.com", PW), ("changeme@example.com", PW), ("changeme@example.com", "MyPassword")):
        try:
            tok = http(9000, "/api/auth/token", "POST", form={"username": u, "password": p})["access_token"]; break
        except urllib.error.HTTPError:
            pass
    a = {"Authorization": "Bearer " + tok}; me = http(9000, "/api/users/self", head=a)
    if me["email"] != "you@example.com":
        if p == "MyPassword":
            http(9000, "/api/users/password", "PUT", {"currentPassword": p, "newPassword": PW}, a); return mealie()
        http(9000, "/api/users/" + me["id"], "PUT", {**me, "email": "you@example.com", "username": "you", "fullName": "You"}, a)
    print("mealie: signed in as", http(9000, "/api/users/self", head=a)["fullName"] if me["email"] == "you@example.com" else "You (new)")


def homeassistant():
    done = {s["step"]: s["done"] for s in http(8123, "/api/onboarding")}; cid = f"http://{H}:8123/"
    if not done["user"]:
        code = http(8123, "/api/onboarding/users", "POST", {"client_id": cid, "name": "You", "username": "you", "password": PW, "language": "en"})["auth_code"]
        tok = http(8123, "/auth/token", "POST", form={"client_id": cid, "grant_type": "authorization_code", "code": code})["access_token"]; a = {"Authorization": "Bearer " + tok}
        for s in ("core_config", "analytics"):
            http(8123, "/api/onboarding/" + s, "POST", {}, a)
        http(8123, "/api/onboarding/integration", "POST", {"client_id": cid, "redirect_uri": cid}, a)
    print("homeassistant: set up")


def backrest():
    """A repository on the backup drive and a nightly plan for the passwords; the first backup is made on camera."""
    c = http(9898, "/v1.Backrest/GetConfig", "POST", {})
    if not c.get("repos"):
        c.update(instance="thinkpad", auth={"disabled": True}); c = http(9898, "/v1.Backrest/SetConfig", "POST", c)
        http(9898, "/v1.Backrest/AddRepo", "POST", {"repo": {"id": "backup-drive", "uri": "/backup", "password": PW, "autoInitialize": True}})
        c = http(9898, "/v1.Backrest/GetConfig", "POST", {})
        c["plans"] = [{"id": "home-server", "repo": "backup-drive", "paths": ["/home-data/vaultwarden", "/home-data/mealie", "/home-data/nextcloud/data/you"], "schedule": {"cron": "0 3 * * *", "clock": "CLOCK_LOCAL"}, "retention": {"policyTimeBucketed": {"daily": 7, "weekly": 4, "monthly": 6}}}]
        http(9898, "/v1.Backrest/SetConfig", "POST", c)
    print("backrest:", [p["id"] for p in http(9898, "/v1.Backrest/GetConfig", "POST", {})["plans"]])


apps = sys.argv[2:] or ["immich", "jellyfin", "nextcloud", "paperless", "mealie", "homeassistant", "backrest"]
for n in apps:
    try:
        globals()[n]()
    except Exception as e:
        print(n, "FAILED:", repr(e)[:300], getattr(e, "read", lambda: b"")()[:300])
