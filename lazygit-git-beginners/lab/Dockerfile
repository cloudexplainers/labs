# P228's laptop: stock Ubuntu 26.04 with Git and Python. lazygit is installed on camera (apt, universe).
# whiptail and apt-utils, as on a regular Ubuntu install, keep apt's debconf quiet.
# python3-pyte is the terminal emulator tui.py uses to read lazygit's screen exactly as a terminal draws it.
FROM ubuntu:26.04
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq git python3 python3-pyte sudo whiptail apt-utils >/dev/null
RUN useradd -m -s /bin/bash dev && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev
COPY . /srv/lab
USER dev
WORKDIR /home/dev
