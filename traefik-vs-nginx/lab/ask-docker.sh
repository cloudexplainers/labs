#!/bin/sh
# Asks Docker to restart the app, the way any program inside the Traefik container could.
#   ./ask-docker.sh read-only       through docker.sock, mounted read-only (:ro)
#   ./ask-docker.sh socket-proxy    through the socket proxy of secure.yml
ASK="curl -si -X POST"
WHAT=/containers/shop-api-1/restart
case "$1" in
  read-only)
    docker run --rm -v /var/run/docker.sock:/var/run/docker.sock:ro curl \
      $ASK --unix-socket /var/run/docker.sock http://docker$WHAT | head -1 ;;
  socket-proxy)
    docker run --rm --network shop_default curl $ASK http://socket-proxy:2375$WHAT | head -1 ;;
esac
docker ps --filter name=shop-api-1 --format '{{.Names}}  {{.Status}}'
