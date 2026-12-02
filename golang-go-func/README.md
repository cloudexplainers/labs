# Golang go func(): Starting Goroutines in 5 Minutes

Video: https://youtu.be/AM6FDnGRzFo  
Written version: https://cloudexplainers.com/golang-go-func-starting-goroutines-in-5-minutes/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/steps/gofail/main.go`](lab/steps/gofail/main.go)
- [`lab/steps/many/main.go`](lab/steps/many/main.go)
- [`lab/steps/mutex/main.go`](lab/steps/mutex/main.go)
- [`lab/steps/noparens/main.go`](lab/steps/noparens/main.go)
- [`lab/steps/race/main.go`](lab/steps/race/main.go)
- [`lab/steps/slow/main.go`](lab/steps/slow/main.go)
- [`lab/steps/wg/main.go`](lab/steps/wg/main.go)
- [`lab/steps/wggo/main.go`](lab/steps/wggo/main.go)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Faster, and nothing ran

```sh
# dev@laptop:~/checkout$
go run .
```

### What go really does

```sh
# dev@laptop:~/checkout$
sed -n '28,30p' main.go
go run .
```

### Make main wait

```sh
# dev@laptop:~/checkout$
sed -n '29,34p' main.go
go run .
go run .
```

### Thousands at once

```sh
# dev@laptop:~/checkout$
sed -n '17,22p' main.go
go run .
sed -n '9,18p' main.go
go run .
go run .
go run -race .
sed -n '9,19p' main.go
go run -race .
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
