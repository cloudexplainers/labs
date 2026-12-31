#!/bin/bash
# Run once inside the new Linux Mint VM, off camera: the look of "your desktop" before we break it.
# Wallpaper: "Red Panda (24986761703)" by Mathias Appel, CC0, Wikimedia Commons.
mkdir -p ~/Pictures ~/Desktop/holiday-photos ~/.linuxmint/mintwelcome ~/.config/autostart
cp red-panda.jpg ~/Pictures/; cp red-panda.jpg ~/Desktop/holiday-photos/zoo-trip.jpg
printf 'Chapter 1\n\nIt was a dark and stormy night, and the server was fine.\n' > ~/Desktop/my-novel.txt
printf 'Flour, water, salt, yeast. Wait. Bake.\n' > ~/Desktop/bread-recipe.txt
printf 'month,rent,food\nJan,900,310\nFeb,900,295\n' > ~/Desktop/budget.csv
touch ~/.linuxmint/mintwelcome/norun.flag
C=org.cinnamon.desktop
gsettings set $C.background picture-uri "file://$HOME/Pictures/red-panda.jpg"
gsettings set $C.background picture-options zoom
gsettings set $C.interface text-scaling-factor 1.5
gsettings set $C.interface clock-use-24h false
gsettings set $C.session idle-delay 0
gsettings set $C.screensaver lock-enabled false
gsettings set $C.screensaver idle-activation-enabled false 2>/dev/null
gsettings set org.cinnamon.settings-daemon.plugins.power sleep-display-ac 0
gsettings set org.nemo.icon-view default-zoom-level large
gsettings set org.nemo.desktop trash-icon-visible true
gsettings set org.nemo.desktop home-icon-visible true
gsettings set org.nemo.desktop computer-icon-visible false
gsettings set com.linuxmint.updates hide-systray true 2>/dev/null
for a in mintupdate mintreport-tray mintwelcome; do printf '[Desktop Entry]\nType=Application\nName=%s\nHidden=true\nX-GNOME-Autostart-enabled=false\n' $a > ~/.config/autostart/$a.desktop; done
printf '[Desktop Entry]\nType=Application\nName=Screen size\nExec=xrandr -s 1920x1080\nX-GNOME-Autostart-enabled=true\n' > ~/.config/autostart/screen.desktop
xrandr -s 1920x1080
echo done
gsettings set org.gnome.desktop.interface monospace-font-name "Monospace 15"; gsettings set org.cinnamon.desktop.interface monospace-font-name "Monospace 15" 2>/dev/null
