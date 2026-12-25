#!/bin/bash
# LocalSend for the second device: own user, own network address, phone-shaped screen
mkdir -p /run/user/1001 && chown phone /run/user/1001 && chmod 700 /run/user/1001
exec ip netns exec phone su phone -s /bin/bash -c 'cd ~; export DISPLAY=:10 XDG_RUNTIME_DIR=/run/user/1001 HOME=/home/phone LANG=en_US.UTF-8 GDK_SCALE=2 LIBGL_ALWAYS_SOFTWARE=1; exec dbus-run-session -- flatpak run --env=GDK_SCALE=2 org.localsend.localsend_app /home/phone/Downloads/IMG_*.jpg'
