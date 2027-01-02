#!/bin/bash
# films the same clicks on both builds: film.sh <clip name> <server binary> <port>
cd "$(dirname "$0")"; stdbuf -oL "$2" "$3" > "/tmp/$1.server.txt" 2>&1 & S=$!
sleep 0.6; cd ../../../..
python3 remotion_shorts/videos/rust-rewrite/lab/film_here.py --slug rust-rewrite --name "$1" --url "http://127.0.0.1:$3/" --walkthrough --actions remotion_shorts/videos/rust-rewrite/lab/film-actions.json
kill $S
