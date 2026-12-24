# Firefox on the laptop's own small screen (:9), with the lab's certificate authority trusted, on the clinic's page.
export DISPLAY=:9
pkill -f firefox-esr; pkill openbox; sleep 0.5
rm -rf /home/you/ff; mkdir -p /home/you/ff /root/.config/openbox
cat > /root/.config/openbox/rc.xml <<P
<?xml version="1.0"?><openbox_config xmlns="http://openbox.org/3.4/rc"><applications><application class="*"><decor>no</decor></application></applications></openbox_config>
P
openbox --config-file /root/.config/openbox/rc.xml >/dev/null 2>&1 &
cat > /home/you/ff/user.js <<P
user_pref("layout.css.devPixelsPerPx","2.0");
user_pref("browser.aboutwelcome.enabled",false);
user_pref("datareporting.policy.dataSubmissionPolicyBypassNotification",true);
user_pref("network.connectivity-service.enabled",false);
user_pref("network.captive-portal-service.enabled",false);
user_pref("browser.startup.page",0);
user_pref("browser.preonboarding.enabled",false);
user_pref("browser.shell.checkDefaultBrowser",false);
user_pref("identity.fxaccounts.enabled",false);
P
certutil -d sql:/home/you/ff -N --empty-password; certutil -d sql:/home/you/ff -A -t C,, -n lab -i /etc/lab/ca.crt
chown -R you /home/you
sudo -u you env HOME=/home/you DISPLAY=:9 firefox-esr --profile /home/you/ff https://clinic.test/ >/tmp/ff.log 2>&1 &
sleep 7; W=$(xdotool search --onlyvisible --class firefox | tail -1); xdotool windowsize $W 2560 1440 windowmove $W 0 0
