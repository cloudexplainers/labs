# How to Fix Git 'Unable to Get Local Issuer Certificate'

Video: https://youtu.be/3X6ygzfOx8E  
Written version: https://cloudexplainers.com/how-to-fix-git-unable-to-get-local-issuer-certificate/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/make_certs.py`](lab/make_certs.py)
- [`lab/server/git-backend.conf`](lab/server/git-backend.conf)
- [`lab/server/git.conf`](lab/server/git.conf)
- [`lab/server/make_repo.sh`](lab/server/make_repo.sh)
- [`lab/server/mirror.conf`](lab/server/mirror.conf)
- [`lab/server/start.sh`](lab/server/start.sh)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### The error

```sh
[dev@laptop ~]$ git clone https://git.corp.internal/team/app.git
```

### What 'local issuer' means

```sh
[dev@laptop ~]$ openssl s_client -connect git.corp.internal:443 </dev/null 2>/dev/null | grep ' [si]:'
[dev@laptop ~]$ trust list --filter=ca-anchors | grep -c label:
[dev@laptop ~]$ trust list --filter=ca-anchors | grep -c 'label: Corp'
```

### Cause 1: your company's root

```sh
[dev@laptop ~]$ mkdir -p ~/certs && cp ~/Downloads/corp-root-ca.crt ~/certs/
[dev@laptop ~]$ git config --global http.https://git.corp.internal/.sslCAInfo ~/certs/corp-root-ca.crt
[dev@laptop ~]$ git clone https://git.corp.internal/team/app.git
[dev@laptop ~]$ cat ~/.gitconfig
```

### GitHub fails too

```sh
[dev@laptop ~]$ git ls-remote --heads https://github.com/octocat/Hello-World
```

### Why not turn the check off?

```sh
[dev@laptop ~]$ git config --global http.sslVerify false
[dev@laptop ~]$ git ls-remote --heads https://github.com/octocat/Hello-World
[dev@laptop ~]$ echo | openssl s_client -connect expired.corp.internal:443 2>/dev/null | openssl x509 -noout -enddate
[dev@laptop ~]$ git ls-remote https://expired.corp.internal/team/app.git
```

### Cause 2: a proxy on your network

```sh
[dev@laptop ~]$ git config --global --unset http.sslVerify
[dev@laptop ~]$ echo $https_proxy
[dev@laptop ~]$ openssl s_client -proxy proxy.corp.internal:8080 -connect github.com:443 </dev/null 2>/dev/null | grep ' [si]:'
[dev@laptop ~]$ sudo cp ~/Downloads/corp-*.crt /etc/pki/ca-trust/source/anchors/
[dev@laptop ~]$ sudo update-ca-trust
[dev@laptop ~]$ trust list --filter=ca-anchors | grep 'label: Corp'
[dev@laptop ~]$ git ls-remote --heads https://github.com/octocat/Hello-World
[dev@laptop ~]$ git ls-remote https://expired.corp.internal/team/app.git
```

### Cause 3: the missing middle

```sh
[dev@laptop ~]$ git ls-remote https://mirror.corp.internal/team/app.git
[dev@laptop ~]$ openssl s_client -connect mirror.corp.internal:443 </dev/null 2>/dev/null | grep ' [si]:'
# admin@mirror:~$
grep ssl_certificate /etc/nginx/sites-enabled/mirror.conf
cd /etc/nginx/certs
# admin@mirror:/etc/nginx/certs$
cat mirror.crt corp-issuing-ca.crt | sudo tee mirror-fullchain.crt > /dev/null
sudo sed -i 's/mirror.crt/mirror-fullchain.crt/' /etc/nginx/sites-enabled/mirror.conf
sudo nginx -t && sudo nginx -s reload
[dev@laptop ~]$ openssl s_client -connect mirror.corp.internal:443 </dev/null 2>/dev/null | grep ' [si]:'
[dev@laptop ~]$ git ls-remote https://mirror.corp.internal/team/app.git
```

### Cause 4: the wrong CA file

```sh
[dev@laptop ~]$ git config --global http.sslCAInfo ~/certs/corp-root-ca.crt
[dev@laptop ~]$ git ls-remote --heads https://github.com/octocat/Hello-World
[dev@laptop ~]$ git config --show-origin --get-regexp '^http\.'
[dev@laptop ~]$ git config --global --unset http.sslCAInfo
[dev@laptop ~]$ git ls-remote --heads https://github.com/octocat/Hello-World
[dev@laptop ~]$ echo "GIT_SSL_CAINFO=$GIT_SSL_CAINFO"
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
