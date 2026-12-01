package main

import "fmt"

// Cents is an amount of money in whole cents.
type Cents int

// Sum adds up a list of ints or float64s.
func Sum[T int | float64](nums []T) T {
	var total T
	for _, n := range nums {
		total += n
	}
	return total
}

func main() {
	discounts := []Cents{100, 50}

	fmt.Println("discounts:", Sum(discounts), "cents")
}
