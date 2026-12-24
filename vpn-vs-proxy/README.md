# VPN vs Proxy: What's the Difference?

Video: https://youtu.be/6Fyor3gNEtA  
Written version: https://cloudexplainers.com/vpn-vs-proxy-what-s-the-difference/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/film.py`](lab/film.py)
- [`lab/firefox.sh`](lab/firefox.sh)
- [`lab/site/clinic.html`](lab/site/clinic.html)
- [`lab/site/server.py`](lab/site/server.py)
- [`lab/sources.json`](lab/sources.json)
- [`lab/wireshark.sh`](lab/wireshark.sh)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
