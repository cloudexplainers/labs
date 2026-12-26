# How Does sudo Actually Work on Linux?

Video: https://youtu.be/O1wabq-wHD0  
Written version: https://cloudexplainers.com/how-does-sudo-actually-work-on-linux/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/README.md`](lab/README.md)
- [`lab/facts.py`](lab/facts.py)
- [`lab/film.py`](lab/film.py)
- [`lab/pc.py`](lab/pc.py)
- [`lab/pc_prepare.py`](lab/pc_prepare.py)
- [`lab/pc_setup.sh`](lab/pc_setup.sh)
- [`lab/rescue.py`](lab/rescue.py)
- [`lab/rescue_clips.py`](lab/rescue_clips.py)
- [`lab/type.py`](lab/type.py)
- [`lab/up.sh`](lab/up.sh)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Your number

```sh
# you@laptop:~$
cat /etc/hostname
cat /etc/shadow
```

### Build your own

```sh
# you@laptop:~$
cat mysudo.c
gcc mysudo.c -o mysudo
./mysudo whoami
sudo chown root mysudo
sudo chmod u+s mysudo
ls -l mysudo
./mysudo whoami
```

### Three questions

```sh
# dave@laptop:~$
sudo whoami
# you@laptop:~$
sudo journalctl -t sudo -o cat --grep NOT
```

### The handover

```sh
# you@laptop:~$
echo 'Welcome back'
ls -l /etc/motd
sudo echo 'Welcome back' > /etc/motd
```

### One job only

```sh
# dave@laptop:~$
sudo systemctl restart nginx
systemctl is-active nginx
sudo systemctl stop nginx
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
