#!/usr/bin/env bash
# Polling: ask GitHub every 5 seconds whether main has a new commit.
last=$(gh api repos/$REPO/commits/main --jq .sha)
n=0
while true; do
  sleep 5
  n=$((n + 1))
  now=$(gh api repos/$REPO/commits/main --jq .sha)
  if [ "$now" != "$last" ]; then
    echo "$(date +%T) check $n: new commit ${now:0:7}"
    break
  fi
  echo "$(date +%T) check $n: nothing new"
done
