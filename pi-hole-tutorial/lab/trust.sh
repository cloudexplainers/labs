#!/bin/bash
# Lab only: the lab's exit re-signs HTTPS, so every new container on the server gets its certificate authority as it is created.
docker events --filter event=create --format '{{.ID}} {{.Actor.Attributes.name}}' | while read id name; do for i in 1 2 3; do docker cp -L /etc/ssl/certs/ca-certificates.crt $id:/etc/ssl/certs/ca-certificates.crt && break; done; done
