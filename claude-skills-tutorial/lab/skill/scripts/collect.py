#!/usr/bin/env python3
"""Lists the commits since the last tag, grouped the way our release notes need them."""
import subprocess

def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()

last = git("describe", "--tags", "--abbrev=0")
commits = git("log", f"{last}..HEAD", "--format=%s").splitlines()
groups = {"New": [], "Fixed": [], "Skipped": []}
for c in commits:
    kind, _, text = c.partition(": ")
    groups["New" if kind == "feat" else "Fixed" if kind == "fix" else "Skipped"].append(text or c)

print(f"Since {last}: {len(commits)} commits")
for name in ("New", "Fixed"):
    print(f"{name}:")
    for text in groups[name]:
        print(f"  - {text}")
print(f"Skipped (chore, ci, docs, test): {len(groups['Skipped'])}")
