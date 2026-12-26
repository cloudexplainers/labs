set -x
dpkg -i /mnt/*.deb
grub-mkfont -s 30 -o /boot/grub/fonts/big.pf2 /mnt/jb.ttf
printf 'GRUB_DEFAULT=0\nGRUB_TIMEOUT_STYLE=menu\nGRUB_TIMEOUT=8\nGRUB_DISTRIBUTOR=Ubuntu\nGRUB_CMDLINE_LINUX_DEFAULT="quiet"\nGRUB_CMDLINE_LINUX="fbcon=font:TER16x32"\nGRUB_GFXMODE=1280x720\nGRUB_FONT=/boot/grub/fonts/big.pf2\nGRUB_TERMINAL_OUTPUT=gfxterm\n' > /etc/default/grub
sed -i 's/^FONTFACE.*/FONTFACE="Terminus"/; s/^FONTSIZE.*/FONTSIZE="16x32"/' /etc/default/console-setup 2>/dev/null
update-grub; chmod -x /etc/update-motd.d/*; touch /home/you/.hushlogin; rm -f /etc/profile.d/80-systemd-osc-context.sh
systemctl disable unattended-upgrades apport snapd.seeded snapd.socket snapd lxd-installer.socket 2>/dev/null
sync; echo ALLDONE; sleep 1; poweroff
