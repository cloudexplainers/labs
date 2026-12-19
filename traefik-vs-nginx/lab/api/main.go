// A tiny API that answers with the name of the container that handled the request.
//
//	GET /api          answers at once
//	GET /api/orders   waits 20 ms first, like an app that asks a database
package main

import (
	"fmt"
	"net"
	"net/http"
	"os"
	"time"
)

// whoami finds this container's name: the one whose address in Docker's DNS is our own (172.18.0.4 -> shop-api-1).
func whoami() (name, ip string) {
	host, _ := os.Hostname()
	if addrs, _ := net.LookupHost(host); len(addrs) > 0 {
		ip = addrs[0]
	}
	for try := 0; try < 50; try++ {
		for n := 1; n <= 20; n++ {
			name = fmt.Sprintf("api-%d", n)
			if addrs, err := net.LookupHost("shop-" + name); err == nil && addrs[0] == ip {
				return name, ip
			}
		}
		time.Sleep(20 * time.Millisecond)
	}
	return host, ip
}

func main() {
	name, ip := whoami()
	hello := []byte(fmt.Sprintf("hello from %s (%s)\n", name, ip))

	http.HandleFunc("/api", func(w http.ResponseWriter, r *http.Request) { w.Write(hello) })
	http.HandleFunc("/api/orders", func(w http.ResponseWriter, r *http.Request) {
		time.Sleep(20 * time.Millisecond) // a stand-in for a database query
		w.Write(hello)
	})

	fmt.Println(name, "listening on :3000")
	if err := http.ListenAndServe(":3000", nil); err != nil {
		panic(err)
	}
}
