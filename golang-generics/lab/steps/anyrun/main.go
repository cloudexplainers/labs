package main

import "fmt"

// SumAny adds up values of any type, trusting each to be a float64.
func SumAny(nums []any) float64 {
	var total float64
	for _, n := range nums {
		total += n.(float64)
	}
	return total
}

func main() {
	// one price came from the web form, as text
	form := []any{12.50, "8.25"}

	fmt.Printf("form total: $%.2f\n", SumAny(form))
}
