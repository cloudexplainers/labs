# Golang Channels (chan) in 5 Minutes

Video: https://youtu.be/iisg4M-Evsk  
Written version: https://cloudexplainers.com/golang-channels-chan-in-5-minutes/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/steps/cart/main.go`](lab/steps/cart/main.go)
- [`lab/steps/cartfull/main.go`](lab/steps/cartfull/main.go)
- [`lab/steps/closed/main.go`](lab/steps/closed/main.go)
- [`lab/steps/deadlock/main.go`](lab/steps/deadlock/main.go)
- [`lab/steps/handoff/main.go`](lab/steps/handoff/main.go)
- [`lab/steps/noclose/main.go`](lab/steps/noclose/main.go)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Not a mailbox

```sh
# sue@laptop:~/hay$
sed -n '6,8p' main.go
go run .
```

### A hand-off

```sh
# sue@laptop:~/hay$
sed -n '6,10p' main.go
go run .
```

### A cart with slots

```sh
# sue@laptop:~/hay$
sed -n '6,11p' main.go
go run .
sed -n '10,11p' main.go
go run .
```

### Saying you're done

```sh
# sue@laptop:~/hay$
sed -n '6,15p' main.go
go run .
sed -n '7,12p' main.go
go run .
sed -n '17,18p' main.go
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
