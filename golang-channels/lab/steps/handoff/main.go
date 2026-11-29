package main

import "fmt"

func main() {
	orders := make(chan string)
	go func() {
		orders <- "20 bales for Rich"
	}()
	fmt.Println("loading:", <-orders)
}
