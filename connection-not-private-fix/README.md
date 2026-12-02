# How to Fix Certificate Errors: 'Your Connection Is Not Private'

Video: https://youtu.be/dzNFiwPZZAk  
Written version: https://cloudexplainers.com/how-to-fix-certificate-errors-your-connection-is-not-private/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/nginx/mysite.conf`](lab/nginx/mysite.conf)
- [`lab/nginx/staging.conf`](lab/nginx/staging.conf)
- [`lab/site/index.html`](lab/site/index.html)
- [`lab/staging/index.html`](lab/staging/index.html)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Date invalid: an expired certificate

```sh
# dev@web01:~$
sudo certbot certificates
curl -sSI https://www.mysite.test
sudo certbot renew
curl -vI https://www.mysite.test 2>&1 | grep 'expire date'
systemctl is-enabled certbot.timer
sudo systemctl enable --now certbot.timer
systemctl list-timers certbot.timer
sudo certbot renew --dry-run
```

### Common name invalid: a missing name

```sh
# dev@web01:~$
sudo certbot certificates
sudo certbot --nginx --expand -d www.mysite.test -d mysite.test
sudo certbot certificates
```

### Authority invalid: a self-signed certificate

```sh
# dev@web01:~$
grep -n ssl_certificate /etc/nginx/sites-available/staging.conf
openssl x509 -in /etc/ssl/certs/ssl-cert-snakeoil.pem -noout -subject -issuer
sudo certbot --nginx -d staging.mysite.test
curl -vI https://staging.mysite.test 2>&1 | grep -E 'issuer|expire date'
```

### Is it safe to click Proceed?

```sh
# dev@web01:~$
curl -skv https://staging.mysite.test 2>&1 | grep -E 'SSL connection|issuer:|HTTP/'
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
