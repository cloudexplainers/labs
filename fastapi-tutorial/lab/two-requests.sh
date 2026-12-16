#!/usr/bin/env bash
# Send two requests at the same moment and print how long each one took to answer.
for i in 1 2; do
  curl -s -o /dev/null -w "request $i answered after %{time_total} s\n" "$1" &
done
wait
