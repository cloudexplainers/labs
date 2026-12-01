package main

import "fmt"

// Sum adds up a list of whole numbers.
func Sum(nums []int) int {
	var total int
	for _, n := range nums {
		total += n
	}
	return total
}

func main() {
	counts := []int{2, 1, 3}
	prices := []float64{12.50, 8.25, 4.75}

	fmt.Println("items:", Sum(counts))
	fmt.Printf("total: $%.2f\n", Sum(prices))
}
