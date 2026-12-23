#!/usr/bin/env bash
# Set one key to every permission there is, 000 to 777, and ask OpenSSH to open it each time.
key=$1
for n in $(seq 0 511); do
  mode=$(printf '%03o' "$n")
  chmod "$mode" "$key"
  if ssh-keygen -y -f "$key" >/dev/null 2>/tmp/why; then echo "$mode works"
  elif grep -q 'too open' /tmp/why; then echo "$mode too open"
  else echo "$mode you can't read it yourself"; fi
done
chmod 600 "$key"
