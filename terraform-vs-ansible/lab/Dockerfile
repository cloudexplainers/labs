# The lab image for "Terraform vs Ansible": a stock Ubuntu 24.04 in two targets.
#   server  what a fresh cloud server looks like: systemd as PID 1, an SSH server, the user "dev" who can sudo
#           without a password, python3 (Ansible needs it), nothing else. No password and no SSH key: Terraform puts
#           your public key on each server when it creates it, the way a cloud key pair does.
#   laptop  your computer: Terraform (HashiCorp's apt list), Ansible (pipx), the Docker command line, an SSH client,
#           curl and jq. Its Docker is the "cloud" in this lab: Terraform's Docker provider creates the servers and
#           their network there, the way its AWS provider would create EC2 instances and a VPC.
FROM ubuntu:24.04 AS base
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends sudo curl ca-certificates python3 less nano \
      iproute2 procps gnupg \
 && userdel -r ubuntu \
 && useradd -m -s /bin/bash -G sudo dev \
 && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev && chmod 440 /etc/sudoers.d/dev \
 && touch /home/dev/.hushlogin

FROM base AS server
# Each server makes its own SSH host keys at its first boot (as cloud-init does on a real cloud server), so a server
# Terraform builds again is a new machine with new keys.
RUN apt-get install -y --no-install-recommends systemd systemd-sysv dbus openssh-server \
 && rm -f /usr/sbin/policy-rc.d /etc/ssh/ssh_host_* \
 && systemctl mask getty@tty1.service console-getty.service \
 && systemctl disable ssh.socket && systemctl enable ssh.service \
 && mkdir -p /etc/systemd/system/ssh.service.d \
 && printf '[Service]\nExecStartPre=\nExecStartPre=/usr/bin/ssh-keygen -A\nExecStartPre=/usr/sbin/sshd -t\n' \
      > /etc/systemd/system/ssh.service.d/hostkeys.conf \
 && install -d -m 700 -o dev -g dev /home/dev/.ssh
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]

FROM base AS laptop
ARG TARGETARCH
# HashiCorp's install page for Ubuntu (developer.hashicorp.com/terraform/install) and Docker's (docs.docker.com/engine/install/ubuntu)
RUN apt-get install -y --no-install-recommends wget lsb-release openssh-client jq pipx git \
 && wget -qO - https://apt.releases.hashicorp.com/gpg | gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg \
 && echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" > /etc/apt/sources.list.d/hashicorp.list \
 && install -m 0755 -d /etc/apt/keyrings \
 && curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc \
 && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" > /etc/apt/sources.list.d/docker.list \
 && apt-get update && apt-get install -y --no-install-recommends terraform docker-ce-cli \
 && usermod -aG root dev
USER dev
# cryptography 51 (2026-12) makes every Ansible command print a DSA deprecation warning from ansible-core's ssh-agent
# code; the release before it, 50.0.2, keeps the screens to Ansible's own output.
RUN pipx install --include-deps ansible && pipx inject ansible cryptography==50.0.2 && pipx ensurepath
USER root
CMD ["sleep", "infinity"]
