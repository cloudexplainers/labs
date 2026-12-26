# A clean Chromium on the laptop's screen, trusting the lab's certificate authority. $1 = address, $2 = extra flags
export DISPLAY=:9; pgrep Xvfb >/dev/null || { Xvfb :9 -screen 0 2560x1440x24 >/dev/null 2>&1 & sleep 1; }
pkill wireshark; pkill thunderbird; pkill chromium; pkill openbox; sleep .5
mkdir -p /root/.config/openbox /home/you/.pki/nssdb
cat > /root/.config/openbox/rc.xml <<P
<?xml version="1.0"?><openbox_config xmlns="http://openbox.org/3.4/rc"><applications><application class="*"><decor>no</decor></application></applications></openbox_config>
P
openbox --config-file /root/.config/openbox/rc.xml >/dev/null 2>&1 &
D=/home/you/prof-$(date +%s%N); mkdir -p $D
[ -f /home/you/.pki/nssdb/cert9.db ] || { certutil -d sql:/home/you/.pki/nssdb -N --empty-password; certutil -d sql:/home/you/.pki/nssdb -A -t C,, -n lab -i /usr/local/share/ca-certificates/lab.crt; }
mkdir -p /etc/chromium/policies/managed; echo "{\"PasswordManagerEnabled\":false,\"BrowserSignin\":0}" > /etc/chromium/policies/managed/lab.json
chown -R you /home/you
su you -c "DISPLAY=:9 chromium --user-data-dir=$D --no-sandbox --test-type --no-first-run --no-default-browser-check --force-device-scale-factor=2 --window-size=1280,720 --window-position=0,0 --lang=en-US --remote-debugging-port=9333 $2 '$1'" >/tmp/chrome.log 2>&1
