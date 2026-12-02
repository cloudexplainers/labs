# Nginx: Full Tutorial for Beginners

Video: https://youtu.be/_tfjA7sOKKE  
Written version: https://cloudexplainers.com/nginx-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/app.py`](lab/app.py)
- [`lab/www/assets/app.js`](lab/www/assets/app.js)
- [`lab/www/assets/style.css`](lab/www/assets/style.css)
- [`lab/www/index.html`](lab/www/index.html)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Install and First Look

```sh
# dev@web:~$
sudo apt install -y nginx
nginx -v
systemctl status nginx --no-pager -n 0 | head -n 5
sudo ss -ltn | grep -E 'State|:80|:800'
ps -eo pid,ppid,user,cmd | grep '[n]ginx' | head -n 5
```

### The Config Files

```sh
# dev@web:~$
ls -1 /etc/nginx | grep -E 'nginx.conf|sites-|conf.d|mime.types'
ls -la /etc/nginx/sites-enabled
```

### Serving Static Files

```sh
# dev@web:~$
ls -la /var/www/shop /var/www/shop/assets
sudo ln -s /etc/nginx/sites-available/shop /etc/nginx/sites-enabled/ && sudo rm /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl reload nginx
curl -sI http://localhost | head -n 1
sudo nginx -t
sudo systemctl reload nginx
curl -s http://localhost/ | grep -o '<h1>.*</h1>'
curl -sI http://localhost/assets/app.js | grep -E 'HTTP/|Content-Type|Content-Length'
curl -sI http://localhost/does-not-exist | head -n 3
curl -sH 'Host: localhost' http://127.0.0.1/ | grep -o '<h1>.*</h1>'
curl -sH 'Host: docs.local' http://127.0.0.1/ | grep -o '<h1>.*</h1>'
```

### Reverse Proxy

```sh
# dev@web:~$
curl -s http://127.0.0.1:8001/api/orders
curl -s http://localhost/api/orders
curl -si http://localhost/api/orders | grep -E 'HTTP/|error|path'
curl -s http://localhost/api/whoami
curl -s http://localhost/api/whoami
sudo systemctl stop shop-app1 && curl -sI http://localhost/api/orders | head -n 3
sudo tail -n 1 /var/log/nginx/error.log | fold -s -w 62
grep -n -B1 'proxy_read_timeout' /etc/nginx/sites-available/shop
curl -sI http://localhost/api/slow | head -n 3
sudo grep 'upstream timed out' /var/log/nginx/error.log | tail -n 1 | fold -s -w 62
```

### Load Balancing

```sh
# dev@web:~$
curl -s 'http://localhost/api/orders?n=[1-6]'
sudo systemctl stop shop-app1 && curl -s 'http://localhost/api/orders?n=[1-4]'
grep 'server 127' /etc/nginx/sites-available/shop
curl -s 'http://localhost/api/orders?n=[1-4]'
```

### HTTPS

```sh
# dev@web:~$
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout /etc/nginx/ssl/shop.key -out /etc/nginx/ssl/shop.crt -subj '/CN=localhost'
sudo nginx -t && sudo systemctl reload nginx
curl -sI http://localhost/api/orders | grep -E 'HTTP/|Location:'
curl -skI https://localhost/api/orders | head -n 4
```

### Speed: Gzip and Caching

```sh
# dev@web:~$
curl -sk -H 'Accept-Encoding: gzip' -o /dev/null -w 'bytes received: %{size_download}\n' https://localhost/catalog.json
sudo nginx -t && sudo systemctl reload nginx
curl -sk -H 'Accept-Encoding: gzip' -o /dev/null -w 'bytes received: %{size_download}\n' https://localhost/catalog.json
curl -skI https://localhost/assets/app.js | grep -iE 'HTTP/|cache-control|expires'
```

### Protect It

```sh
# dev@web:~$
for i in 1 2 3 4 5 6 7 8; do echo -n "req $i: "; curl -sk -o /dev/null -w '%{http_code}\n' https://localhost/api/orders; done
dd if=/dev/zero bs=1M count=2 2>/dev/null | curl -sk -o /dev/null -w 'HTTP %{http_code}\n' --data-binary @- https://localhost/api/orders
grep -n 'client_max_body_size' /etc/nginx/sites-available/shop
dd if=/dev/zero bs=1M count=2 2>/dev/null | curl -sk -o /dev/null -w 'HTTP %{http_code}\n' --data-binary @- https://localhost/api/orders
curl -skI https://localhost/ | grep -iE 'HTTP/|server:'
curl -skI https://localhost/ | grep -iE 'HTTP/|server:|x-content|x-frame'
```

### When Something Breaks

```sh
# dev@web:~$
sudo tail -n 5 /var/log/nginx/access.log | awk '{print $7, $9, $10}'
sudo grep 'limiting requests' /var/log/nginx/error.log | tail -n 1 | fold -s -w 62
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
