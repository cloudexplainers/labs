# Wireshark on the laptop's virtual screen (:9). $1 = file or interface, $2 = filter, $3 = "tree" to show the layers of the chosen packet, $4 = key log
export DISPLAY=:9
pkill wireshark; sleep .3; pkill openbox; mkdir -p /root/.config/openbox /root/.config/wireshark
cat > /root/.config/openbox/rc.xml <<P
<?xml version="1.0"?><openbox_config xmlns="http://openbox.org/3.4/rc"><applications><application class="*"><decor>no</decor></application></applications></openbox_config>
P
openbox --config-file /root/.config/openbox/rc.xml >/dev/null 2>&1 &
[ "$3" = tree ] && L2=PDETAILS || L2=NONE
cat > /root/.config/wireshark/preferences <<P
gui.column.format: "Source","%s","Destination","%d","Protocol","%p","Info","%i"
column.number: 4
privs.warn_if_elevated: FALSE
gui.qt.font_name: DejaVu Sans Mono,14,-1,5,50,0,0,0,0,0
gui.update.enabled: FALSE
gui.show_welcome: FALSE
gui.layout_type: 1
gui.layout_content_1: PLIST
gui.layout_content_2: $L2
gui.layout_content_3: NONE
nameres.mac_name: FALSE
nameres.hosts_file_handling: TRUE
nameres.network_name: TRUE
nameres.dns_pkt_addr_resolution: FALSE
nameres.use_external_name_resolver: FALSE
tls.keylog_file: $4
P
printf '203.0.113.20 laptop\n203.0.113.80 leafy.test\n203.0.113.81 old.leafy.test\n203.0.113.82 mail.leafy.test\n' > /root/.config/wireshark/hosts
cat > /root/.config/wireshark/recent <<P
gui.toolbar_main_show: FALSE
gui.filter_toolbar_show: TRUE
gui.statusbar_show: FALSE
gui.packet_details_show: TRUE
gui.packet_bytes_show: FALSE
gui.packet_diagram_show: FALSE
gui.geometry_main_maximized: TRUE
gui.geometry_main_width: 1280
gui.geometry_main_height: 720
column.width: Source, 200, Destination, 200, Protocol, 140, Info, 700
P
[ -f "$1" ] && A="-r $1" || A="-i $1 -k"
QT_SCALE_FACTOR=2 wireshark $A ${2:+-Y "$2"} >/tmp/ws.log 2>&1 &
