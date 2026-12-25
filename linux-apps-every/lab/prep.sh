set -e
apt-get remove -y -qq casper ubiquity 2>/dev/null || true
useradd -m -s /bin/bash -G sudo,audio,video,plugdev,lpadmin -c "You" you || true
echo 'you:mint' | chpasswd
echo 'you ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/lab
cp /lab/agent-proxy-ca.crt /usr/local/share/ca-certificates/lab-proxy.crt; update-ca-certificates >/dev/null
echo mint > /etc/hostname
printf 'Acquire::https::Proxy "%s";\nAcquire::http::Proxy "%s";\n' "$P" "$P" > /etc/apt/apt.conf.d/99lab
