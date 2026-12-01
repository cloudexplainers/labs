package main

import "fmt"

// Sum adds up a list of ints or float64s.
func Sum[T int | float64](nums []T) T {
	var total T
	for _, n := range nums {
		total += n
	}
	return total
}

func main() {
	// prices typed into a web form arrive as text
	form := []string{"12.50", "8.25"}

	fmt.Println("form total:", Sum(form))
}
