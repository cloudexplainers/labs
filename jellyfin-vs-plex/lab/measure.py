#!/usr/bin/env python3
"""The Jellyfin vs Plex lab's measurements. Run on the machine that runs the lab, in the lab's folder:
  python3 measure.py setup | match | idle | talk [minutes] | convert | all
Each step adds its results to results.json. Standard library only; Plex is asked over its own API from an allowed address, so no token is needed.
"""
import json, re, statistics, subprocess, sys, time, urllib.parse, urllib.request, glob
J, P, OUT = "http://localhost:8096", "http://localhost:32400", "results.json"
AUTH = 'MediaBrowser Client="lab", Device="lab", DeviceId="lab1", Version="1"'
PH = {"X-Plex-Client-Identifier": "lab1", "X-Plex-Product": "Plex Web", "X-Plex-Platform": "Chrome", "Accept": "application/json"}


def http(url, method="GET", body=None, headers=None, raw=False):
    r = urllib.request.Request(url, method=method, headers=headers or {}, data=None if body is None else json.dumps(body).encode())
    if body is not None:
        r.add_header("Content-Type", "application/json")
    d = urllib.request.urlopen(r, timeout=90).read()
    return d if raw else (json.loads(d) if d.strip() else None)


def save(k, v):
    try:
        d = json.load(open(OUT))
    except FileNotFoundError:
        d = {}
    d[k] = {"at": time.strftime("%Y-%m-%d %H:%M"), **v}
    json.dump(d, open(OUT, "w"), indent=1, ensure_ascii=False)
    print(k, json.dumps(v, indent=1, ensure_ascii=False)[:6000])


def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True).stdout.strip()


_JH = []


def jh():
    """One sign-in per run: a second one from the same device cancels the first."""
    if _JH:
        return _JH[0]
    t = http(J + "/Users/AuthenticateByName", "POST", {"Username": "home", "Pw": "lab"}, {"Authorization": AUTH})["AccessToken"]
    _JH.append(({"Authorization": f'{AUTH}, Token="{t}"'}, t))
    return _JH[0]


def jmovies():
    return http(J + "/Items?Recursive=true&IncludeItemTypes=Movie&Fields=ProviderIds,Path", headers=jh()[0])["Items"]


def psections():
    return {d["title"]: d["key"] for d in http(P + "/library/sections", headers=PH)["MediaContainer"].get("Directory", [])}


def pmovies(name):
    k = psections().get(name)
    return http(f"{P}/library/sections/{k}/all", headers=PH)["MediaContainer"].get("Metadata", []) if k else []


def setup():
    if not http(J + "/System/Info/Public")["StartupWizardCompleted"]:
        http(J + "/Startup/Configuration", "POST", {"ServerName": "homelab", "UICulture": "en-US", "MetadataCountryCode": "US", "PreferredMetadataLanguage": "en"})
        http(J + "/Startup/User")
        http(J + "/Startup/User", "POST", {"Name": "home", "Password": "lab"})
        http(J + "/Startup/Complete", "POST")
    res = {}
    h = jh()[0]
    have = [v["Name"] for v in http(J + "/Library/VirtualFolders", headers=h)]
    for name, path in (("Movies", "/media/movies"), ("Downloads", "/media/downloads")):
        q = urllib.parse.quote(path, safe="")
        if name not in have:
            t = time.time()
            http(f"{J}/Library/VirtualFolders?name={name}&collectionType=movies&paths={q}&refreshLibrary=true", "POST", {"LibraryOptions": {}}, h)
            http(f"{J}/Library/Refresh", "POST", headers=h)
            res[f"jellyfin_{name}_s"] = settle(lambda: sum(1 for i in jmovies() if path in i.get("Path", "") and i.get("ImageTags", {}).get("Primary")), t)
        if name not in psections():
            t = time.time()
            http(f"{P}/library/sections?name={name}&type=movie&agent=tv.plex.agents.movie&scanner=Plex%20Movie&language=en-US&location={q}", "POST", headers=PH)
            res[f"plex_{name}_s"] = settle(lambda: sum(1 for i in pmovies(name) if i.get("thumb")), t)
    save("setup", res)


def settle(count, t0):
    """Seconds until the number of films with a poster stops growing (checked every second, 15 s without a change)."""
    best, when = -1, t0
    while time.time() - t0 < 180:
        n = count()
        if n > best:
            best, when = n, time.time()
        if best > 0 and (best >= 9 or time.time() - when > 15):
            break
        time.sleep(1)
    return {"posters": best, "seconds": round(when - t0, 1)}


def match():
    j = {i["Path"].split("/")[-1]: [i["Name"], i.get("ProductionYear"), i["ProviderIds"].get("Tmdb")] for i in jmovies() if "/downloads/" in i.get("Path", "")}
    p = {i["Media"][0]["Part"][0]["file"].split("/")[-1]: [i["title"], i.get("year"), i.get("guid")] for i in pmovies("Downloads")}
    save("match", {"downloads": {f: {"jellyfin": j[f], "plex": p.get(f)} for f in sorted(j)},
                   "tidy": {"jellyfin": [[i["Name"], i.get("ProductionYear"), bool(i["ProviderIds"].get("Tmdb"))] for i in jmovies() if "/movies/" in i.get("Path", "")],
                            "plex": [[i["title"], i.get("year"), i.get("guid", "").startswith("plex://")] for i in pmovies("Movies")]}})


def cg(name, f):
    cid = sh("docker inspect -f '{{.Id}}' " + name)
    return open(glob.glob(f"/sys/fs/cgroup/**/*{cid}*/{f}", recursive=True)[0]).read()


def cpu(name):
    return int(re.search(r"usage_usec (\d+)", cg(name, "cpu.stat"))[1]) / 1e6


def cores(name, secs):
    a, t = cpu(name), time.time()
    time.sleep(secs)
    return (cpu(name) - a) / (time.time() - t)


def idle():
    """Memory the programs themselves hold (anon, not the disk cache), 6 readings over a minute, nobody watching."""
    r = {n: [] for n in ("jellyfin", "plex")}
    for _ in range(6):
        for n in r:
            r[n].append(int(re.search(r"^anon (\d+)", cg(n, "memory.stat"), re.M)[1]) / 1e6)
        time.sleep(10)
    save("idle", {n: {"mb_median": round(statistics.median(v)), "mb": [round(x) for x in v], "cores": round(cores(n, 10), 3)} for n, v in r.items()})


def talk(minutes=10):
    """Every name each server looks up in this many minutes with nobody watching, then in the minutes after a restart."""
    who = {"172.30.0.10": "jellyfin", "172.30.0.20": "plex"}

    def names(since):
        o = {"jellyfin": {}, "plex": {}}
        for l in sh(f"docker logs --since {since} dns 2>&1").splitlines():
            m = re.search(r"(172\.30\.0\.\d+) (\S+) (\S+)\. (\S+)$", l)
            if m and m[1] in who:
                n = re.sub(r"[0-9a-z]{32,}", "<server id>", m[3])
                o[who[m[1]]][n] = o[who[m[1]]].get(n, 0) + 1
        return o
    s = int(time.time())
    time.sleep(minutes * 60)
    quiet = names(s)
    s = int(time.time())
    sh("docker restart jellyfin plex")
    time.sleep(150)
    save("talk", {"minutes_idle": minutes, "idle": quiet, "restart_150s": names(s)})


def convert():
    """The same 1080p film turned into a smaller 720p stream, video capped at about 3.4 Mbit/s, by each server, on the processor only.
    Plex counts sound and overhead in its limit: 4000 gives 1280x720 at 3419 kbit/s, while 3000 drops the picture to 720x404."""
    h, tok = jh()
    film = next(i for i in jmovies() if i["Name"] == "Big Buck Bunny")["Id"]
    q = urllib.parse.urlencode(dict(DeviceId="lab1", MediaSourceId=film, VideoCodec="h264", AudioCodec="aac", VideoBitrate=3400000, AudioBitrate=128000,
                                    MaxWidth=1280, TranscodingMaxAudioChannels=2, SegmentContainer="ts", PlaySessionId="x1", api_key=tok))
    seg = [l for l in http(f"{J}/Videos/{film}/main.m3u8?{q}", headers=h, raw=True).decode().split("\n") if l and l[0] != "#"]
    t = time.time()
    http(f"{J}/Videos/{film}/{seg[0]}", headers=h, raw=True)
    jr = {"first_piece_s": round(time.time() - t, 2), "cores": round(cores("jellyfin", 10), 2)}
    log = sh("docker exec jellyfin sh -c 'ls -t /config/log/FFmpeg* | head -1 | xargs tail -c 400'")
    jr["speed_x"] = float(re.findall(r"speed=\s*([\d.]+)x", log)[-1])
    http(f"{J}/Videos/ActiveEncodings?deviceId=lab1&playSessionId=x1", "DELETE", headers=h)
    time.sleep(3)
    key = next(i for i in pmovies("Movies") if i["title"] == "Big Buck Bunny")["ratingKey"]
    q = urllib.parse.urlencode({"path": f"/library/metadata/{key}", "protocol": "hls", "directPlay": 0, "directStream": 0, "fastSeek": 1, "videoResolution": "1280x720",
                                "maxVideoBitrate": 4000, "videoQuality": 100, "session": "s1", "mediaIndex": 0, "partIndex": 0,
                                **{k: v for k, v in PH.items() if k != "Accept"},
                                "X-Plex-Client-Profile-Extra": "add-transcode-target(type=videoProfile&context=streaming&protocol=hls&container=mpegts&videoCodec=h264&audioCodec=aac)"})
    http(f"{P}/video/:/transcode/universal/decision?{q}", headers=PH)
    m = http(f"{P}/video/:/transcode/universal/start.m3u8?{q}", headers=PH, raw=True).decode()
    base = f"{P}/video/:/transcode/universal/"
    t = time.time()
    pl = [l for l in m.split("\n") if l and l[0] != "#"][0]
    http(base + pl, headers=PH, raw=True)
    pr, size = {}, re.search(r"RESOLUTION=(\S+?),", m)[1]
    c = cores("plex", 10)
    s = [x for x in http(P + "/transcode/sessions", headers=PH)["MediaContainer"].get("TranscodeSession", []) if x["key"] == "s1"][0]
    pr = {"cores": round(c, 2), "speed_x": round(s.get("speed", 0), 2), "size": size, "throttled": s.get("throttled"), "hw": s.get("transcodeHwRequested")}
    http(f"{P}/video/:/transcode/universal/stop?session=s1", headers=PH, raw=True)
    save("convert", {"jellyfin": jr, "plex": pr, "cpus": int(sh("nproc")), "cpu": sh("lscpu | sed -n 's/^Model name: *//p'")})


if __name__ == "__main__":
    a = sys.argv[1:] or ["all"]
    if a[0] == "all":
        setup(); match(); idle(); convert(); talk()
    elif a[0] == "talk":
        talk(float(a[1]) if len(a) > 1 else 10)
    else:
        globals()[a[0]]()
