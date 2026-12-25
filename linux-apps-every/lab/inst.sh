export HTTPS_PROXY=http://127.0.0.1:38375 https_proxy=http://127.0.0.1:38375
for a in org.gimp.GIMP org.gnome.gitlab.YaLTeR.VideoTrimmer com.github.xournalpp.xournalpp org.keepassxc.KeePassXC org.localsend.localsend_app org.flameshot.Flameshot com.usebottles.bottles org.gnome.World.PikaBackup; do
b=$(du -sm /var/lib/flatpak | cut -f1); s=$(date +%s); echo "== $a"; flatpak --system install -y --noninteractive flathub $a 2>&1 | tail -3; echo "took $(( $(date +%s)-s ))s disk +$(( $(du -sm /var/lib/flatpak | cut -f1)-b )) MB"; done; echo ALLDONE
