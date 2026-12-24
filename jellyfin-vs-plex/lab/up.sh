#!/usr/bin/env bash
# Builds the lab on a Linux machine: nine free films (Blender open movies, and one in the public domain), then both servers.
#   bash up.sh [folder]      default ~/ce-lab-p265
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); L=${1:-$HOME/ce-lab-p265}; mkdir -p "$L"/{dl,movies,downloads,fourk}; cd "$L"
B=https://download.blender.org; I=https://archive.org/download
get() { [ -s "dl/$1" ] || { curl -fsSL --retry 3 -o "dl/$1.part" "$2" && mv "dl/$1.part" "dl/$1"; }; }
get bbb.zip   $B/demo/movies/BBB/bbb_sunflower_1080p_30fps_normal.mp4.zip &
get bbb4k.zip $B/demo/movies/BBB/bbb_sunflower_2160p_30fps_normal.mp4.zip &
get sintel.zip $B/demo/movies/Sintel.2010.1080p.mkv.zip &
get tos.zip   $B/demo/movies/ToS/tears_of_steel_1080p.mov.zip &
get elephantsdream-1024-h264-st-aac.mov $B/ED/elephantsdream-1024-h264-st-aac.mov &
get "Cosmos Laundromat - First Cycle (1080p).mp4" "$I/CosmosLaundromatFirstCycle/Cosmos%20Laundromat%20-%20First%20Cycle%20%281080p%29.mp4" &
get "Caminandes_ Llamigos-1080p.mp4" "$I/CaminandesLlamigos/Caminandes_%20Llamigos-1080p.mp4" &
get "Sprite Fright (2021).mkv" "$I/sprite-fright-2021/Sprite%20Fright%20%282021%29.mkv" &
get agent327-1080.mp4 $I/agent327operationbarbershop/agent327-1080.mp4 &
get NightOfLivingDead720p.mp4 $I/NightOfTheLivingDead720p1968/NightOfLivingDead720p.mp4 &
for j in $(jobs -p); do wait "$j"; done
for z in bbb bbb4k sintel tos; do [ -d dl/$z ] || python3 -m zipfile -e dl/$z.zip dl/$z; done
# downloads/: exactly the names the films were downloaded with
for f in dl/bbb/*.mp4 dl/sintel/demo/movies/*.mkv dl/tos/*.mov dl/*.mov dl/*.mp4 dl/*.mkv; do ln -f "$f" downloads/; done
# movies/: the folder names both makers ask for, "Title (Year)/Title (Year).ext"
mk() { mkdir -p "movies/$1"; ln -f "downloads/$2" "movies/$1/$1.${2##*.}"; }
mk "Big Buck Bunny (2008)" bbb_sunflower_1080p_30fps_normal.mp4
mk "Sintel (2010)" Sintel.2010.1080p.mkv
mk "Tears of Steel (2012)" tears_of_steel_1080p.mov
mk "Elephants Dream (2006)" elephantsdream-1024-h264-st-aac.mov
mk "Cosmos Laundromat (2015)" "Cosmos Laundromat - First Cycle (1080p).mp4"
mk "Caminandes Llamigos (2016)" "Caminandes_ Llamigos-1080p.mp4"
mk "Sprite Fright (2021)" "Sprite Fright (2021).mkv"
mk "Agent 327 Operation Barbershop (2017)" agent327-1080.mp4
mk "Night of the Living Dead (1968)" NightOfLivingDead720p.mp4
chmod -R a+rX movies downloads
cp "$HERE/compose.yaml" "$HERE/Corefile" .
docker compose up -d
sleep 20; docker compose ps; curl -s localhost:32400/identity | tail -2; curl -s localhost:8096/System/Info/Public; echo; echo LAB UP
