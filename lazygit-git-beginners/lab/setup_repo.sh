#!/usr/bin/env bash
# Off camera: your shop app's repository with one commit on main, pushed to its remote (a bare repository standing in
# for GitHub), then today's unsaved edits: a tax() function, a README line, and a debug print you forgot to remove.
set -euo pipefail
git config --global user.name dev
git config --global user.email dev@laptop
git config --global init.defaultBranch main
git init -q --bare ~/server/shop.git
mkdir -p ~/shop && cd ~/shop && git init -q
cp /srv/lab/v1/cart.py cart.py && cp /srv/lab/v1/README.md README.md
git add . && git commit -qm "First version"
git remote add origin ~/server/shop.git && git push -q -u origin main 2>/dev/null
cp /srv/lab/v2/cart.py cart.py && cp /srv/lab/v2/README.md README.md
