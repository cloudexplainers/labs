#!/bin/sh
# fcgiwrap runs git-http-backend for nginx; nginx in the foreground.
spawn-fcgi -s /run/fcgiwrap.socket -M 766 -u www-data -g www-data /usr/sbin/fcgiwrap
exec nginx -g 'daemon off;'
