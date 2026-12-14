# How to Fix SSH 'Host Key Verification Failed' Errors

Video: https://youtu.be/Jcl8SZy93hQ  
Written version: https://cloudexplainers.com/how-to-fix-ssh-host-key-verification-failed-errors/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### The Error

```sh
# dev@laptop:~$
ssh dev@10.42.0.10 hostname; echo "exit: $?"
```

### How Trust Works

```sh
# dev@laptop:~$
ssh -o HashKnownHosts=no dev@10.42.0.10 hostname
cat ~/.ssh/known_hosts
```

### Verify First, Then Fix

```sh
# dev@app-01:~$
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
# dev@laptop:~$
ssh-keyscan -t ed25519 10.42.0.10 2>/dev/null | ssh-keygen -lf -
ssh-keygen -R 10.42.0.10
ssh -o HashKnownHosts=no dev@10.42.0.10 hostname
```

### Cause 2: Automated First Boot

```sh
# dev@laptop:~$
ssh -o BatchMode=yes dev@10.42.0.11 hostname; echo "exit: $?"
ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o HashKnownHosts=no dev@10.42.0.11 hostname
```

### Cause 3: Missing Entry

```sh
# dev@laptop:~$
grep '10.42.0.10' ~/.ssh/known_hosts || echo '(no matches)'
head -n 2 ~/.ssh/known_hosts | cut -c1-76
ssh-keygen -F 10.42.0.10 | cut -c1-76
```

### Cause 3: Hashed & Custom Port

```sh
# dev@laptop:~$
ssh -p 2222 -o BatchMode=yes dev@app-01 hostname; echo "exit: $?"
ssh-keygen -R app-01
ssh-keygen -R '[app-01]:2222'
ssh -p 2222 -o StrictHostKeyChecking=accept-new dev@app-01 hostname
```

### Cause 4: Key Swap & MITM

```sh
# dev@laptop:~$
ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new dev@10.42.0.11 hostname; echo "exit: $?"
ssh -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null dev@10.42.0.11 hostname
```

### Prevent It Next Time

```sh
# dev@laptop:~$
ssh -o UserKnownHostsFile=~/.ssh/known_hosts_ca -o StrictHostKeyChecking=yes dev@10.42.0.11 hostname
# root@app-02:~#
ssh-keygen -s /tmp/host_ca -I app-02-host-v2 -h -n 10.42.0.11,app-02 /etc/ssh/ssh_host_ed25519_key.pub
# dev@laptop:~$
ssh -o UserKnownHostsFile=~/.ssh/known_hosts_ca -o StrictHostKeyChecking=yes dev@10.42.0.11 hostname
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
