export HTTPS_PROXY=http://127.0.0.1:38375 https_proxy=http://127.0.0.1:38375
b=$(df -B1M --output=used / | tail -1); t=$(date +%s)
flatpak install -y --noninteractive flathub org.localsend.localsend_app org.gnome.gitlab.YaLTeR.VideoTrimmer; echo "flatpak exit $? $(( $(date +%s)-t ))s disk +$(( $(df -B1M --output=used / | tail -1)-b )) MB"
