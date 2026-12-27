# Home Assistant: Full Tutorial for Beginners

Video: https://youtu.be/xnrod21mC9I  
Written version: https://cloudexplainers.com/home-assistant-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/README.md`](lab/README.md)
- [`lab/compose.yaml`](lab/compose.yaml)
- [`lab/house/Dockerfile`](lab/house/Dockerfile)
- [`lab/house/house.js`](lab/house/house.js)
- [`lab/house/house.py`](lab/house/house.py)
- [`lab/house/index.html`](lab/house/index.html)
- [`lab/mosquitto.conf`](lab/mosquitto.conf)

## Commands, in the order the video runs them

### No internet

```sh
docker exec homeassistant curl -s -o /dev/null -m 6 https://www.home-assistant.io && echo online || echo offline
iptables -I DOCKER-USER -s 172.18.0.0/16 ! -d 172.18.0.0/16 -j DROP
```

### Wiped out

```sh
# you@laptop:~/home-assistant-tutorial/lab$
docker compose down
rm -rf config
docker compose up -d
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
