# How to Fix SSH 'Permissions Are Too Open' Errors

Video: https://youtu.be/KwSApiwwTHY  
Written version: https://cloudexplainers.com/how-to-fix-ssh-permissions-are-too-open-errors/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/try_all.sh`](lab/try_all.sh)
- [`lab/windows_raw.json`](lab/windows_raw.json)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### The error

```sh
# you@laptop:~/Downloads$
ssh -i shop-key.pem ubuntu@shop hostname
```

### Read the warning

```sh
# you@laptop:~/Downloads$
ssh -i shop-key.pem ubuntu@shop hostname
# ubuntu@shop:~$
sudo journalctl -u ssh -n 2 --no-pager -o cat
```

### Three doors

```sh
# you@laptop:~/Downloads$
curl -sO http://localhost/shop-key.pem
ls -l shop-key.pem
# you@laptop:~$
ssh-keygen -q -t ed25519 -N '' -f ~/.ssh/new-key
ls -l ~/.ssh/new-key
```

### In WSL

```sh
# mike@flowershop-pc:~$
ssh -i /mnt/c/keys/shop-key.pem ubuntu@shop hostname
chmod 600 /mnt/c/keys/shop-key.pem
```

### On Windows

```sh
PS C:\keys> ssh -i .\shop-key.pem ubuntu@shop hostname
PS C:\keys> icacls .\shop-key.pem /inheritance:r
PS C:\keys> icacls .\shop-key.pem /grant:r "$($env:USERNAME):R"
PS C:\keys> icacls .\shop-key.pem
PS C:\keys> ssh -i .\shop-key.pem ubuntu@shop hostname
```

### The wrong file

```sh
# you@laptop:~/Downloads$
ssh -i shop-key.pub ubuntu@shop hostname
chmod 600 shop-key.pub
```

### Still denied?

```sh
# ubuntu@shop:~$
sudo journalctl -u ssh -n 4 --no-pager -o cat | grep refused
chmod 600 ~/.ssh/authorized_keys
# you@laptop:~$
ssh -i ~/.ssh/shop-key.pem ubuntu@shop hostname
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
