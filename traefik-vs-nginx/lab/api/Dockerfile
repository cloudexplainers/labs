FROM golang:1.25-alpine AS build
WORKDIR /src
COPY main.go .
RUN go mod init api && CGO_ENABLED=0 go build -o /api .

FROM scratch
COPY --from=build /api /api
EXPOSE 3000
ENTRYPOINT ["/api"]
