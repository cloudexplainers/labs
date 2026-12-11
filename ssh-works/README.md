# How SSH Works

Video: https://youtu.be/mtSZ3HbXjNg  
Written version: https://cloudexplainers.com/how-ssh-works/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/legacy.conf`](lab/legacy.conf)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### One login, recorded

```sh
# dev@laptop:~$
ssh -v server hostname 2> login.txt
wc -l login.txt
sudo tcpdump -i eth0 -w login.pcap port 22
tshark -r login.pcap -Y ssh
```

### Step 1: connect

```sh
# dev@laptop:~$
grep -n Connect login.txt
```

### Step 2: versions

```sh
# dev@laptop:~$
echo hello | nc server 22
grep -n version login.txt
```

### Step 3: agree on methods

```sh
# dev@laptop:~$
grep -n 'kex:' login.txt
ssh -v -o KexAlgorithms=curve25519-sha256,mlkem768x25519-sha256 server true 2>&1 | grep 'algorithm:'
ssh legacy
ssh -o KexAlgorithms=+diffie-hellman-group14-sha1 legacy hostname
```

### Step 5: the server's proof

```sh
# dev@laptop:~$
grep -n -i 'host key' login.txt
# dev@server:~$
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
# dev@laptop:~$
ssh -T git@github.com
```

### The switch to encryption

```sh
# dev@laptop:~$
grep -n NEWKEYS login.txt
tshark -r login.pcap -Y frame.number==4 -x
tshark -r login.pcap -Y frame.number==16 -x
ssh -o PubkeyAuthentication=no server hostname
grep -c kettle-blue-42 pw.pcap
grep -c OpenSSH pw.pcap
```

### Step 6: your proof

```sh
# dev@laptop:~$
grep -n -E 'Authenticat|Offering|accepts' login.txt
```

### Step 7: your command

```sh
# dev@laptop:~$
grep -n -E 'channel|command|Exit|Transferred' login.txt
```

### When a step fails

```sh
# dev@laptop:~$
ssh -p 2222 server
ssh server hostname
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
