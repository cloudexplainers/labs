package main

import (
	"fmt"
	"sync"
	"time"
)

// Each job waits about a second on another server.
func emailReceipt(order int) {
	time.Sleep(time.Second)
}

func main() {
	start := time.Now()

	var wg sync.WaitGroup
	for order := range 100000 {
		wg.Add(1)
		go func() { defer wg.Done(); emailReceipt(order) }()
	}
	wg.Wait()

	fmt.Println("receipts emailed: 100000")
	fmt.Printf("done in %.2fs\n", time.Since(start).Seconds())
}
