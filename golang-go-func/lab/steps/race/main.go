package main

import (
	"fmt"
	"sync"
)

func main() {
	sent := 0

	var wg sync.WaitGroup
	for range 1000 {
		wg.Add(1)
		go func() { defer wg.Done(); sent++ }()
	}
	wg.Wait()

	fmt.Println("receipts sent:", sent)
}
