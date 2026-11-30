package main

import (
	"encoding/json"
	"fmt"
	"os"
)

func main() {
	data, err := os.ReadFile(os.Args[1])
	if err != nil {
		panic(err)
	}
	var booking map[string]any
	if err := json.Unmarshal(data, &booking); err != nil {
		panic(err)
	}

	mins := booking["minutes"].(float64)
	fmt.Println("booked:", booking["name"], "for", mins, "minutes")
}
