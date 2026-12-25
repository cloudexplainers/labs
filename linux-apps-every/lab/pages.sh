#!/bin/bash
# opens every Word file with Mint's own LibreOffice, twice: as shipped, and with the two free fonts added. Page counts to /files/docx/<name>.txt
cd /tmp; mkdir -p extra && (cd extra; [ -d usr ] || { apt-get -qq update; apt-get download fonts-crosextra-carlito fonts-crosextra-caladea; for d in *.deb; do dpkg -x $d .; done; })
printf '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><include>/etc/fonts/fonts.conf</include><dir>/tmp/extra/usr/share/fonts</dir><cachedir>/tmp/fcx</cachedir></fontconfig>' > fcx.conf
run(){ local name=$1 i=$2; mkdir -p out-$name; ls /files/docx/*.docx | awk "NR%4==$i" > l-$name-$i; xargs -n 12 timeout 100 soffice -env:UserInstallation=file:///tmp/prof-$name-$i --headless --convert-to pdf --outdir out-$name < l-$name-$i >/dev/null 2>&1; }
for name in fresh fonts; do [ $name = fonts ] && export FONTCONFIG_FILE=/tmp/fcx.conf; for i in 0 1 2 3; do run $name $i & done; wait; for f in out-$name/*.pdf; do echo "$(basename $f .pdf) $(pdfinfo $f 2>/dev/null | awk '/^Pages/{print $2}')"; done > /files/docx/$name.txt; done; echo done > /files/docx/DONE
