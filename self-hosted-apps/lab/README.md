# Twelve self-hosted apps on one old laptop

The files behind the video. You need Docker: Docker Desktop on Windows or a Mac, Docker Engine on Linux.

1. Put this folder on the laptop, and copy `env.example` to `.env`. Set `SERVER` to the laptop's name or address, and every password to one of your own.
2. Open a terminal in this folder and start one app: `docker compose up -d immich`. Its address is in the comment above it in `compose.yaml`.
3. On a small laptop, add the smaller PDF edition: `docker compose -f compose.yaml -f compose.light.yaml up -d stirling`.

**Versions.** `compose.yaml` names the exact version of each app we tested on 27 December 2026. The video's screen shows the moving names instead (such as `immich-server:release`), which gave these same versions that day. To update an app, read its release notes, change the number and run its command again.

**How much memory?** On our 8 GB laptop all twelve started and answered, but they ran out of memory once two of them had real work. Start with one or two.

**The laptop's address.** Type `ipconfig` in a terminal and look for IPv4. Each app's number is in `compose.yaml`.

**The memory limit.** On Windows, Docker's Linux gets a limit in the file `.wslconfig` in your user folder (ours: `memory=3GB`, `swap=2GB` under `[wsl2]`). After adding memory, raise it, then run `wsl --shutdown`.

**The password app needs https.** `docker compose up -d vaultwarden` also starts Caddy, which makes a certificate for it. Your browser warns about it once, because your own server made it. A phone has to trust it first: copy `data/caddy/caddy/pki/authorities/local/root.crt` to the phone and install it as a trusted certificate. If you use Tailscale, its own https certificates avoid the warning.

**Putting a folder back from a backup.** Restore it to a new folder in Backrest, then: `docker compose stop vaultwarden`, move the old `data/vaultwarden` aside, move the restored folder into its place, `docker compose up -d vaultwarden`. Try it once before you depend on it. The safest backup of an app is one taken while that app is stopped, because its database can change during the copy. Keep the backup's own password somewhere outside Vaultwarden, because you need it to get Vaultwarden back.

**After you import passwords.** The file you exported from your browser holds every password as plain text. Delete it, and empty the Recycle Bin.

**Home Assistant in Docker** has no add-on store, and on Windows it may not find devices on your network or see USB sticks by itself. For a whole smart home, its own system on a small computer is easier.

**Pi-hole for the whole house.** Give the laptop a fixed address in your router, then set the router's DNS server to that address. When the laptop is off, asleep or restarting, nothing that uses it can look up a website, so try it on one device first.

Don't open these ports to the internet. To reach the apps from outside, use a private network such as Tailscale.

`compose.lab.yaml`, `film.py`, `takes.py`, `setup.py` and `seed/` were only for filming. `measure.py` made the memory numbers, in `runs/`.
