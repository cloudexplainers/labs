b=$(df -B1M --output=used / | tail -1); t=$(date +%s)
sudo DEBIAN_FRONTEND=noninteractive apt install -y gimp xournalpp keepassxc flameshot deja-dup wine-installer fonts-crosextra-carlito fonts-crosextra-caladea > /tmp/all-apt.log 2>&1; echo "apt exit $? $(( $(date +%s)-t ))s"
m=$(df -B1M --output=used / | tail -1); echo "apt disk +$((m-b)) MB"
