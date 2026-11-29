package main

import "fmt"

func main() {
	orders := make(chan string)
	orders <- "20 bales for Rich"
	fmt.Println("loading:", <-orders)
}
