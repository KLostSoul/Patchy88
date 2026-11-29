package main

import (
	"fmt"
	"os"
	"path/filepath"
)

func runCLI(args []string) int {
	if len(args) != 2 || (args[0] != "scan" && args[0] != "apply") {
		fmt.Fprintf(os.Stderr, "usage: %s scan|apply FOLDER\n", filepath.Base(os.Args[0]))
		return 2
	}
	executable, err := os.Executable()
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 1
	}
	engine, err := NewEngine(filepath.Join(filepath.Dir(executable), "assets"))
	if err == nil {
		var result *ScanResult
		result, err = engine.Scan(args[1])
		if err == nil {
			for _, line := range result.Notes {
				fmt.Println(line)
			}
			if args[0] == "apply" {
				err = engine.Apply(result, func(line string) { fmt.Println(line) })
			}
		}
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 1
	}
	return 0
}
