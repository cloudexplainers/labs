export DISPLAY=:9
pkill wireshark; sleep .3; pkill openbox; mkdir -p /root/.config/openbox /root/.config/wireshark
cat > /root/.config/openbox/rc.xml <<P
<?xml version="1.0"?><openbox_config xmlns="http://openbox.org/3.4/rc"><applications><application class="*"><decor>no</decor></application></applications></openbox_config>
P
openbox --config-file /root/.config/openbox/rc.xml >/dev/null 2>&1 &
cat > /root/.config/wireshark/preferences <<P
gui.column.format: "Source","%s","Destination","%d","Protocol","%p","Info","%i"
column.number: 4
privs.warn_if_elevated: FALSE
gui.qt.font_name: DejaVu Sans Mono,14,-1,5,50,0,0,0,0,0
gui.update.enabled: FALSE
gui.show_welcome: FALSE
gui.layout_type: 5
gui.layout_content_1: PLIST
gui.layout_content_2: NONE
gui.layout_content_3: NONE
nameres.mac_name: FALSE
P
cat > /root/.config/wireshark/recent <<P
gui.toolbar_main_show: FALSE
gui.filter_toolbar_show: TRUE
gui.statusbar_show: FALSE
gui.packet_details_show: FALSE
gui.packet_bytes_show: FALSE
gui.packet_diagram_show: FALSE
gui.geometry_main_maximized: TRUE
gui.geometry_main_width: 1280
gui.geometry_main_height: 720
column.width: Source, 200, Destination, 200, Protocol, 140, Info, 700
P
QT_SCALE_FACTOR=2 wireshark -i $1 -k ${2:+-Y "$2"} >/tmp/ws.log 2>&1 &
