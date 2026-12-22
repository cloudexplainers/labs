#!/usr/bin/env bash
# On a Linux server: the 10,000-file job on its own disk, then from a container on a folder shared with it (bind mount).
set -euo pipefail
cd "$(dirname "$0")"; R=${1:-9}
gcc -O2 -static -o files-static files.c
mkdir -p own shared
docker run -d --rm --name p249-share --user "$(id -u):$(id -g)" -v "$PWD":/share -w /share/shared alpine:3.22 sleep 3600 >/dev/null
trap 'docker stop -t 1 p249-share >/dev/null' EXIT
for i in $(seq "$R"); do
  echo "own    $(cd own && ../files-static 10000 t)"
  echo "shared $(docker exec p249-share ../files-static 10000 t)"
done
