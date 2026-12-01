package main

import (
	"fmt"
	"slices"
)

func main() {
	counts := []int{2, 1, 3}
	prices := []float64{12.50, 8.25, 4.75}

	fmt.Println("most of one item:", slices.Max(counts))
	fmt.Printf("priciest: $%.2f\n", slices.Max(prices))
}
