# What the laptop's own network card sees: one sign-in over HTTP, the same one over HTTPS, one hello in each version, one mailbox opened. Keys for the laptop's own visits go to visit.keys, so Wireshark can open them.
cd /tmp; tcpdump -i eth0 -Z root -U -w visit.pcap >/tmp/td.log 2>&1 & until grep -q listening /tmp/td.log; do sleep .1; done
export SSLKEYLOGFILE=/tmp/visit.keys
FORM="user=sam&password=monstera-42"
curl -s -o /dev/null -d "$FORM" http://leafy.test/login
curl -s -o /dev/null -d "$FORM" https://leafy.test/login
curl -s -o /dev/null https://leafy.test/
unset SSLKEYLOGFILE
O=/opt/ssl3/bin/openssl
echo | $O s_client -connect old.leafy.test:443 -ssl3 -cipher ALL:@SECLEVEL=0 >/dev/null 2>&1
for v in 1 1_1 1_2 1_3; do echo | $O s_client -connect leafy.test:443 -servername leafy.test -tls$v -cipher ALL:@SECLEVEL=0 >/dev/null 2>&1; done
curl -s -u sam:monstera-42 "imaps://mail.leafy.test/INBOX;MAILINDEX=1" -o /tmp/mail.txt
sleep 1; pkill tcpdump; sleep .5; chmod 644 /tmp/visit.*
