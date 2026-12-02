package main

import (
	"fmt"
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

	go emailReceipt(order)
	go updateStock(order)
	go printLabel(order)

	fmt.Printf("done in %.2fs\n", time.Since(start).Seconds())
}
