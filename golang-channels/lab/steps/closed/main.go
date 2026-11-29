package main

import "fmt"

func main() {
	orders := make(chan string)
	go func() {
		for _, o := range todaysOrders {
			orders <- o
		}
		close(orders)
	}()
	for o := range orders {
		fmt.Println("delivered:", o)
	}
	fmt.Println("all orders delivered")
	o, ok := <-orders
	fmt.Printf("after close: %q, ok = %v\n", o, ok)
}

var todaysOrders = []string{
	"20 bales for Rich",
	"12 bales for Oak Stables",
	"8 bales for the riding school",
	"30 bales for Maple Farm",
}
