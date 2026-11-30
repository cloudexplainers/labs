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

	fmt.Printf("minutes holds a %T: %v\n", booking["minutes"], booking["minutes"])
}
