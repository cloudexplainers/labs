#!/bin/bash
# starts the system bus and one Cinnamon session for user "you" on display :9 (no systemd in a container)
mkdir -p /run/dbus /run/user/1000 /var/lib/dbus; dbus-uuidgen --ensure; chown you:you /run/user/1000; chmod 700 /run/user/1000
rm -f /run/dbus/pid; dbus-daemon --system --fork
(/usr/lib/polkit-1/polkitd --no-debug >/var/log/polkitd.log 2>&1 &)
(/usr/libexec/accounts-daemon >/dev/null 2>&1 &)
su - you -c "$(cat <<'U'
export DISPLAY=:9 XDG_RUNTIME_DIR=/run/user/1000 XDG_SESSION_TYPE=x11 XDG_CURRENT_DESKTOP=X-Cinnamon XDG_SESSION_DESKTOP=cinnamon DESKTOP_SESSION=cinnamon LANG=en_US.UTF-8 LIBGL_ALWAYS_SOFTWARE=1 GTK_OVERLAY_SCROLLING=0
export https_proxy=http://127.0.0.1:38375 HTTPS_PROXY=http://127.0.0.1:38375 XDG_DATA_DIRS=/usr/share/cinnamon:/usr/share/gnome:/home/you/.local/share/flatpak/exports/share:/var/lib/flatpak/exports/share:/usr/local/share:/usr/share
nohup dbus-run-session -- bash -c 'env > /tmp/session.env; exec cinnamon-session-cinnamon' > /tmp/session.log 2>&1 &
U
)"
