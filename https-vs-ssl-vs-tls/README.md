# HTTPS vs SSL vs TLS: What's the Difference?

Video: https://youtu.be/Ta-8xVJllsc  
Written version: https://cloudexplainers.com/https-vs-ssl-vs-tls-what-s-the-difference/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/chrome.sh`](lab/chrome.sh)
- [`lab/dovecot.sh`](lab/dovecot.sh)
- [`lab/film.py`](lab/film.py)
- [`lab/hello.py`](lab/hello.py)
- [`lab/knock.json`](lab/knock.json)
- [`lab/knock/Dockerfile`](lab/knock/Dockerfile)
- [`lab/knock/knock.py`](lab/knock/knock.py)
- [`lab/leafy.conf`](lab/leafy.conf)
- [`lab/mail.sh`](lab/mail.sh)
- [`lab/nginx.conf`](lab/nginx.conf)
- [`lab/site/hello.html`](lab/site/hello.html)
- [`lab/site/index.html`](lab/site/index.html)
- [`lab/sources.json`](lab/sources.json)
- [`lab/up.sh`](lab/up.sh)
- [`lab/visit.sh`](lab/visit.sh)
- [`lab/wireshark.sh`](lab/wireshark.sh)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
