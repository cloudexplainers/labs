package main

import (
	"encoding/json"
	"fmt"
	"os"
	"strconv"
)

func minutes(v any) (int, error) {
	switch m := v.(type) {
	case float64:
		return int(m), nil
	case string:
		return strconv.Atoi(m)
	default:
		return 0, fmt.Errorf("minutes is %T", m)
	}
}

func main() {
	data, err := os.ReadFile(os.Args[1])
	if err != nil {
		panic(err)
	}
	var day []map[string]any
	if err := json.Unmarshal(data, &day); err != nil {
		panic(err)
	}
	for _, b := range day {
		mins, err := minutes(b["minutes"])
		if err != nil {
			fmt.Println(b["time"], b["name"], "- check by hand:", err)
			continue
		}
		fmt.Println(b["time"], b["name"], "-", mins, "minutes")
	}
}
