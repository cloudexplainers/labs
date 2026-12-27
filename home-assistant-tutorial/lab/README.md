# The practice house

Learn Home Assistant before you buy anything. This starts the real Home Assistant, a small message broker, and a pretend house with
eight devices that announce themselves the way real ones do (MQTT discovery).

```sh
docker compose up -d
```

- Home Assistant: http://localhost:8123 (make any practice login)
- The house: http://localhost:8080 (walk to the bathroom, wave, start a wash, switch night and day; press `t` for name tags)

In Home Assistant: Settings, Devices & services, Add integration, MQTT. The broker's name is `broker`, with no user or password.

The house keeps short times so you don't have to wait: the motion sensor reports "clear" ten seconds after the last movement, and a
whole wash takes 80 seconds. The broker takes no password because nothing outside this folder can reach it. Give a real one a password.

Stop it with `docker compose down`. Delete the `config` folder as well to start again from nothing
(on Linux, `sudo rm -rf config`: the container made it as root).
