# Golang Type Assertions in 5 Minutes

Video: https://youtu.be/43lT-4iP4OI  
Written version: https://cloudexplainers.com/golang-type-assertions-in-5-minutes/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/bookings/booking.json`](lab/bookings/booking.json)
- [`lab/bookings/phone.json`](lab/bookings/phone.json)
- [`lab/bookings/saturday.json`](lab/bookings/saturday.json)
- [`lab/steps/commaok/main.go`](lab/steps/commaok/main.go)
- [`lab/steps/crash/main.go`](lab/steps/crash/main.go)
- [`lab/steps/fixed/main.go`](lab/steps/fixed/main.go)
- [`lab/steps/label/main.go`](lab/steps/label/main.go)
- [`lab/steps/switch/main.go`](lab/steps/switch/main.go)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### The panic

```sh
# chris@laptop:~/shop$
cat booking.json
sed -n '14p;19,20p' main.go
go run . booking.json
```

### What any holds

```sh
# chris@laptop:~/shop$
sed -n '19,20p' main.go
go run . booking.json
```

### Asking first

```sh
# chris@laptop:~/shop$
cat phone.json
go run . phone.json
sed -n '19,24p' main.go
go run . phone.json
```

### A type switch

```sh
# chris@laptop:~/shop$
sed -n '10,19p' main.go
cat saturday.json
go run . saturday.json
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
