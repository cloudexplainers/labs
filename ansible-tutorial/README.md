# Ansible: Full Tutorial for Beginners

Video: https://youtu.be/qf4wa6v-_dk  
Written version: https://cloudexplainers.com/ansible-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/cpu-online`](lab/cpu-online)
- [`lab/project/app.py`](lab/project/app.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Blank servers to a live app

```sh
# dev@laptop:~/myapp$
curl lb1
time ansible-playbook site.yml
for i in 1 2 3; do curl -s lb1; done
```

### Install Ansible

```sh
# dev@laptop:~$
ansible --version
pipx install --include-deps ansible
pipx ensurepath
ansible --version
```

### Your inventory

```sh
# dev@laptop:~/myapp$
ls
cat app.py
cat inventory.ini
cat ansible.cfg
ansible all -m ping
```

### SSH keys and ad-hoc commands

```sh
# dev@laptop:~/myapp$
ssh-keygen -t ed25519
ssh-copy-id web1
ansible all -m ping
ansible all -a whoami
ansible all -a whoami -b
```

### Your first playbook

```sh
# dev@laptop:~/myapp$
cat site.yml
sed -n 5,8p site.yml
ansible-playbook site.yml
cat templates/app.service.j2
cat group_vars/all.yml
ansible-playbook site.yml
curl -s web1:8000
curl -s web2:8000
ansible-playbook site.yml
```

### Change a setting: handlers

```sh
# dev@laptop:~/myapp$
cat group_vars/all.yml
ansible-playbook site.yml --check --diff
ssh web1 grep GREETING /etc/systemd/system/app.service
ansible-playbook site.yml
curl -s web1:8000
cat site.yml
ansible-playbook site.yml
curl -s web1:8000
ansible web -a 'systemctl restart app' -b
curl -s web1:8000; curl -s web2:8000
```

### A load balancer

```sh
# dev@laptop:~/myapp$
cat templates/lb.conf.j2
tail -23 site.yml
ansible-playbook site.yml
for i in 1 2 3 4; do curl -s lb1; done
```

### Add a server

```sh
# dev@laptop:~/myapp$
cat inventory.ini
ansible web3 -m ping
ansible-playbook site.yml --diff
for i in 1 2 3 4 5 6; do curl -s lb1; done
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
