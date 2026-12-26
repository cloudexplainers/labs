# Dovecot answers for one made-up mailbox (sam), inside TLS on port 993, with the shop's own certificate
useradd -m -s /bin/bash sam 2>/dev/null; echo 'sam:monstera-42' | chpasswd
mkdir -p /home/sam/Maildir/new /home/sam/Maildir/cur /home/sam/Maildir/tmp
printf 'From: Leafy <hello@leafy.test>\nTo: sam@leafy.test\nSubject: Your monstera is on its way\nDate: Fri, 25 Dec 2026 10:00:00 +0000\n\nHi Sam, your monstera is on its way.\n' > /home/sam/Maildir/new/1.leafy
chown -R sam:sam /home/sam/Maildir
doveconf -n | head -3
cat > /etc/dovecot/local.conf <<P
listen = *
ssl = required
ssl_server_cert_file = /etc/ssl/leafy.crt
ssl_server_key_file = /etc/ssl/leafy.key
mail_driver = maildir
mail_path = ~/Maildir
mail_inbox_path = ~/Maildir
log_path = /tmp/dovecot.log
login_log_format_elements = user=<%{user}> method=%{mechanism} %{secured} proto=%{ssl_security}
P
dovecot
