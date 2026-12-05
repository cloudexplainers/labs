# Every HTTP Status Code You Need to Know

Video: https://youtu.be/cCnR8BCBwEk  
Written version: https://cloudexplainers.com/every-http-status-code-you-need-to-know/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/app/app.py`](lab/app/app.py)
- [`lab/app/notes.service`](lab/app/notes.service)
- [`lab/nginx/notes.conf`](lab/nginx/notes.conf)
- [`lab/site/docs/index.html`](lab/site/docs/index.html)
- [`lab/site/static/app.js`](lab/site/static/app.js)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Read a status code

```sh
# dev@web01:~$
sudo tail -n 8 /var/log/nginx/access.log
```

### It worked: 200, 201, 204

```sh
# dev@laptop:~$
curl -i http://notes.test/notes
curl -i --json '{"title":"call the bank"}' http://notes.test/notes
curl -i -X DELETE http://notes.test/notes/3
```

### It moved: 301, 302, 307, 308

```sh
# dev@laptop:~$
curl -i http://notes.test/docs
curl -iL http://notes.test/docs
curl -i http://notes.test/account
```

### Nothing changed: 304

```sh
# dev@laptop:~$
curl -I http://notes.test/static/app.js
curl -I -H 'If-None-Match: "6b133995-148"' http://notes.test/static/app.js
```

### A broken request: 400

```sh
# dev@laptop:~$
curl -i --json '{"title": "oops"' http://notes.test/notes
```

### Who are you? 401 and 403

```sh
# dev@laptop:~$
curl -i http://notes.test/admin/stats
curl -i -H 'Authorization: Bearer dev-token' http://notes.test/admin/stats
```

### Wrong path or method: 404, 405

```sh
# dev@laptop:~$
curl -i http://notes.test/notes/99
curl -i -X PUT http://notes.test/notes
```

### A conflict: 409

```sh
# dev@laptop:~$
curl -i --json '{"user":"dev"}' http://notes.test/signup
```

### Too large: 413, and a 100

```sh
# dev@laptop:~$
ls -lh notes-backup.csv
curl -i -F file=@notes-backup.csv http://notes.test/import
# dev@web01:~$
sudo journalctl -u notes -o cat -n 2
grep -n client_max_body_size /etc/nginx/sites-available/notes
sudo nginx -t && sudo systemctl reload nginx
# dev@laptop:~$
curl -i -F file=@notes-backup.csv http://notes.test/import
```

### Can't use it: 422

```sh
# dev@laptop:~$
curl -i --json '{"title":""}' http://notes.test/notes
```

### Too many requests: 429

```sh
# dev@web01:~$
grep -n limit_req /etc/nginx/sites-available/notes
# dev@laptop:~$
for i in $(seq 10); do curl -s -o /dev/null -w '%{http_code} ' http://notes.test/notes; done; echo
# dev@web01:~$
grep -n limit_req /etc/nginx/sites-available/notes
sudo nginx -t && sudo systemctl reload nginx
# dev@laptop:~$
for i in $(seq 10); do curl -s -o /dev/null -w '%{http_code} ' http://notes.test/notes; done; echo
curl -i http://notes.test/notes
```

### The app crashed: 500

```sh
# dev@laptop:~$
curl -i http://notes.test/notes/export
# dev@web01:~$
sudo journalctl -u notes -o cat -n 2
```

### No answer: 502 and 504

```sh
# dev@web01:~$
sudo systemctl stop notes
# dev@laptop:~$
curl -i http://notes.test/notes
# dev@web01:~$
sudo tail -n 1 /var/log/nginx/error.log
sudo systemctl start notes
# dev@laptop:~$
curl -i http://notes.test/notes
# dev@web01:~$
grep -n proxy_read_timeout /etc/nginx/sites-available/notes
# dev@laptop:~$
time curl -i http://notes.test/notes/report
# dev@web01:~$
sudo tail -n 1 /var/log/nginx/error.log
```

### Not right now: 503

```sh
# dev@web01:~$
grep -n -A2 maintenance /etc/nginx/sites-available/notes
sudo touch /var/www/notes/maintenance.on
# dev@laptop:~$
curl -i http://notes.test/notes
# dev@web01:~$
sudo rm /var/www/notes/maintenance.on
# dev@laptop:~$
curl -i http://notes.test/notes
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
