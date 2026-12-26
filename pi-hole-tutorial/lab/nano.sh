#!/usr/bin/env bash
# Records the "type nano, paste the file, save" step in a throwaway Ubuntu 24.04 container: writes ../tui.json.
set -euo pipefail
cd "$(dirname "$0")"
docker run --rm --name ce-p269-nano --hostname homelab -v "$PWD":/lab:ro ubuntu:24.04 bash -c '
  exec 3>&1 >&2
  apt-get update -q && apt-get install -qy nano python3-pyte && useradd -m you
  su you -c "python3 /lab/nano_tui.py /lab/nano_steps.json" >&3' > ../tui.json
