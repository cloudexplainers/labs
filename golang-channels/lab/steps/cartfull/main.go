package main

import "fmt"

func main() {
	orders := make(chan string, 3)
	orders <- "20 bales for Rich"
	orders <- "12 bales for Oak Stables"
	orders <- "8 bales for the riding school"
	fmt.Println("on the cart:", len(orders), "of", cap(orders))
	orders <- "30 bales for Maple Farm"
	fmt.Println("loading:", <-orders)
}
