"""Counts the lines in a Linux source tarball without unpacking it: all of it, and per top folder.  python3 -I count_source.py linux-7.4.tar.xz"""
import collections, json, sys, tarfile
c, files, drv = collections.Counter(), 0, collections.Counter()
with tarfile.open(sys.argv[1], "r|xz") as t:
    for m in t:
        if m.isfile():
            p = m.name.split("/")
            n = t.extractfile(m).read().count(b"\n")
            c[p[1] if len(p) > 2 else "(top)"] += n
            if len(p) > 3 and p[1] == "drivers": drv["/".join(p[1:3])] += n
            files += 1
print(json.dumps({"files": files, "lines": sum(c.values()), "by_folder": c.most_common(12), "drivers": drv.most_common(8)}, indent=1))
