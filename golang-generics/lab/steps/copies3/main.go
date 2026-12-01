package main

import "fmt"

// SumInts adds up a list of whole numbers.
func SumInts(nums []int) int {
	var total int
	for _, n := range nums {
		total += n
	}
	return total
}

// SumFloats adds up a list of prices.
func SumFloats(nums []float64) float64 {
	var total float64
	for _, n := range nums {
		total += n
	}
	return total
}

// SumInt64s adds up a list of big whole numbers.
func SumInt64s(nums []int64) int64 {
	var total int64
	for _, n := range nums {
		total += n
	}
	return total
}

func main() {
	counts := []int{2, 1, 3}
	prices := []float64{12.50, 8.25, 4.75}

	fmt.Println("items:", SumInts(counts))
	fmt.Printf("total: $%.2f\n", SumFloats(prices))
	fmt.Println("views:", SumInt64s([]int64{9000000000, 1}))
}
