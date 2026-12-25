#!/bin/bash
# run a command inside the live Cinnamon session as "you"
exec su you -s /bin/bash -c 'cd /home/you; while IFS= read -r l; do case "$l" in DBUS_SESSION*|DISPLAY=*|XDG_*|LANG*|LIBGL*|HTTPS_PROXY*|https_proxy*|HOME=*|PATH=*|GTK_*) export "$l";; esac; done < /tmp/session.env; export GDK_SCALE_DUMMY=1; '"$*"
