package main

import (
	"fmt"
	"sync"
	"time"
)

// Each job waits about a second on another server.
func emailReceipt(order int) {
	time.Sleep(time.Second)
	fmt.Println("receipt emailed")
}

func updateStock(order int) {
	time.Sleep(time.Second)
	fmt.Println("stock updated")
}

func printLabel(order int) {
	time.Sleep(time.Second)
	fmt.Println("label printed")
}

func main() {
	start := time.Now()
	order := 1042

	var wg sync.WaitGroup
	wg.Go(func() { emailReceipt(order) })
	wg.Go(func() { updateStock(order) })
	wg.Go(func() { printLabel(order) })
	wg.Wait()

	fmt.Printf("done in %.2fs\n", time.Since(start).Seconds())
}
