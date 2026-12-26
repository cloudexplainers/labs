# Thunderbird on the laptop's screen with one made-up account, already pointed at the lab's mail server
export DISPLAY=:9; pkill wireshark; pkill chromium; pkill thunderbird; sleep .5
D=/home/you/tb-$(date +%s%N); mkdir -p $D
certutil -d sql:$D -N --empty-password; certutil -d sql:$D -A -t C,, -n lab -i /usr/local/share/ca-certificates/lab.crt
cat > $D/user.js <<P
user_pref("layout.css.devPixelsPerPx","2.0");
user_pref("app.donation.eoy.version.viewed",999);
user_pref("datareporting.policy.dataSubmissionPolicyBypassNotification",true);
user_pref("mailnews.start_page.enabled",false);
user_pref("mail.provider.suppress_dialog_on_startup",true);
user_pref("mail.spotlight.firstRunDone",true);
user_pref("mail.winsearch.firstRunDone",true);
user_pref("mail.accountmanager.accounts","account1");
user_pref("mail.accountmanager.defaultaccount","account1");
user_pref("mail.account.account1.server","server1");
user_pref("mail.account.account1.identities","id1");
user_pref("mail.identity.id1.fullName","Sam");
user_pref("mail.identity.id1.useremail","sam@leafy.test");
user_pref("mail.server.server1.type","imap");
user_pref("mail.server.server1.hostname","mail.leafy.test");
user_pref("mail.server.server1.userName","sam");
user_pref("mail.server.server1.name","sam@leafy.test");
user_pref("mail.server.server1.port",143);
user_pref("mail.server.server1.socketType",0);
user_pref("mail.server.server1.login_at_startup",false);
P
chown -R you $D
su you -c "DISPLAY=:9 dbus-launch thunderbird --profile $D" >/tmp/tb.log 2>&1 &
sleep 9; W=$(xdotool search --onlyvisible --class thunderbird | tail -1); xdotool windowsize $W 2560 1440 windowmove $W 0 0; wait
