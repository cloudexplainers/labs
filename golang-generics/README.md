# Golang Generics ([T any]) in 5 Minutes

Video: https://youtu.be/EHMz2Jsyc_k  
Written version: https://cloudexplainers.com/golang-generics-t-any-in-5-minutes/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/steps/anyfail/main.go`](lab/steps/anyfail/main.go)
- [`lab/steps/anyrun/main.go`](lab/steps/anyrun/main.go)
- [`lab/steps/cents/main.go`](lab/steps/cents/main.go)
- [`lab/steps/copies/main.go`](lab/steps/copies/main.go)
- [`lab/steps/copies3/main.go`](lab/steps/copies3/main.go)
- [`lab/steps/form/main.go`](lab/steps/form/main.go)
- [`lab/steps/generic/main.go`](lab/steps/generic/main.go)
- [`lab/steps/ints/main.go`](lab/steps/ints/main.go)
- [`lab/steps/stdlib/main.go`](lab/steps/stdlib/main.go)
- [`lab/steps/tilde/main.go`](lab/steps/tilde/main.go)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### T and its constraint

```sh
# dev@laptop:~/cart$
sed -n '6,12p' main.go
go run .
sed -n '6p' main.go
go run .
```

### How Go fills in T

```sh
# dev@laptop:~/cart$
sed -n '15,18p' main.go
go build .
```

### Your own types

```sh
# dev@laptop:~/cart$
sed -n '5,6p;18,20p' main.go
go run .
sed -n '9p' main.go
go run .
go doc slices.Max
go run .
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
