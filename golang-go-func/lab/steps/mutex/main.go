package main

import (
	"fmt"
	"sync"
)

func main() {
	sent := 0
	var mu sync.Mutex

	var wg sync.WaitGroup
	for range 1000 {
		wg.Add(1)
		go func() { defer wg.Done(); mu.Lock(); sent++; mu.Unlock() }()
	}
	wg.Wait()

	fmt.Println("receipts sent:", sent)
}
