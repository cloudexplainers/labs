"""Lab only: a second Jellyfin user, `film`, who may open the Movies library and nothing else (for clips/jf-home.mp4)."""
import json
import urllib.request

J = "http://localhost:8096"
AUTH = 'MediaBrowser Client="lab", Device="lab", DeviceId="lab-film", Version="1"'


def http(path, method="GET", body=None, token=None):
    head = {"Authorization": AUTH + (f', Token="{token}"' if token else ""), "Content-Type": "application/json"}
    data = json.dumps(body).encode() if body is not None else None
    with urllib.request.urlopen(urllib.request.Request(J + path, data, head, method=method), timeout=20) as r:
        out = r.read()
    return json.loads(out) if out else None


admin = http("/Users/AuthenticateByName", "POST", {"Username": "home", "Pw": "lab"})["AccessToken"]
movies = next(v["ItemId"] for v in http("/Library/VirtualFolders", token=admin) if v["Name"] == "Movies")
user = next((u for u in http("/Users", token=admin) if u["Name"] == "film"), None) \
    or http("/Users/New", "POST", {"Name": "film", "Password": "lab"}, admin)
policy = http(f"/Users/{user['Id']}", token=admin)["Policy"]
policy.update(IsAdministrator=False, EnableAllFolders=False, EnabledFolders=[movies])
http(f"/Users/{user['Id']}/Policy", "POST", policy, admin)
me = http("/Users/AuthenticateByName", "POST", {"Username": "film", "Pw": "lab"})
print("film sees:", [v["Name"] for v in http(f"/Users/{me['User']['Id']}/Views", token=me["AccessToken"])["Items"]])
print("newest first:", [(i["Name"], i.get("ProductionYear"), bool(i["ImageTags"].get("Primary"))) for i in http(f"/Users/{me['User']['Id']}/Items/Latest?parentId={movies}&limit=16", token=me["AccessToken"])])
