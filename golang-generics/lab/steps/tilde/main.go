package main

import "fmt"

// Cents is an amount of money in whole cents.
type Cents int

// Sum adds up a list of anything built on int or float64.
func Sum[T ~int | ~float64](nums []T) T {
	var total T
	for _, n := range nums {
		total += n
	}
	return total
}

func main() {
	counts := []int{2, 1, 3}
	prices := []float64{12.50, 8.25, 4.75}
	discounts := []Cents{100, 50}

	fmt.Println("items:", Sum(counts))
	fmt.Printf("total: $%.2f\n", Sum(prices))
	fmt.Println("discounts:", Sum(discounts), "cents")
}
