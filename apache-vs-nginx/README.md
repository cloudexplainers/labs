# Apache vs Nginx Web Server: Which One Should You Use?

Video: https://youtu.be/ROdRZj9URQk  
Written version: https://cloudexplainers.com/apache-vs-nginx-web-server-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/apache-site.conf`](lab/apache-site.conf)
- [`lab/nginx-main.conf`](lab/nginx-main.conf)
- [`lab/nginx-site.conf`](lab/nginx-site.conf)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Static Files Under Load

```sh
# dev@apache01:~$
apache2 -v | head -1 && apache2ctl -M 2>/dev/null | grep mpm
pgrep -xc apache2
# dev@nginx01:~$
nginx -v 2>&1 && grep -E 'worker_(processes|connections)' /etc/nginx/nginx.conf
pgrep -xc nginx
# dev@apache01:~$
sudo a2dismod -q php8.3 mpm_prefork && sudo a2enmod -q mpm_event && sudo apache2ctl stop && sleep 0.5 && sudo apache2ctl start && apache2ctl -M 2>/dev/null | grep mpm
# dev@bench:~$
wrk -t2 -c500 -d10s --latency http://apache01/
# dev@apache01:~$
pgrep -xc apache2
```

### Dynamic PHP: mod_php vs PHP-FPM

```sh
# dev@bench:~$
curl -s http://apache01/api/info.php && echo
curl -s http://nginx01/api/info.php && echo
```

### .htaccess vs Central Config

```sh
# dev@apache01:~$
echo 'Redirect 302 /old /new.html' > /var/www/site/.htaccess && cat /var/www/site/.htaccess
# dev@bench:~$
curl -sI http://apache01/old | head -5
# dev@apache01:~$
sudo strace -e trace=openat -p <apache_pid> 2>&1 | grep .htaccess
# dev@bench:~$
# 100 conns on /a/b/c/page.html
curl -sI http://nginx01/old | head -4
# dev@nginx01:~$
sudo nginx -t && sudo nginx -s reload
# dev@bench:~$
curl -sI http://nginx01/old | head -5
```

### The Hybrid Reverse Proxy

```sh
# dev@bench:~$
curl -sI http://nginx01/index.html | grep -E 'HTTP/|Server:|X-Served-By:'
curl -si http://nginx01/api/info.php | grep -E 'HTTP/|Server:|X-Served-By:|"server"'
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
