#!/bin/bash
# Films the five sessions and joins them. The folder must have been trusted once, by a person.
cd "$(dirname "$0")"; T=/Users/Shared/door-lab/screens/parts; mkdir -p $T
export COLS=${COLS:-88} ROWS=${ROWS:-30}
f() { for s in "$@"; do python3 screens.py sessions/$s.json > $T/$s.json 2> $T/$s.log || { echo "$s failed"; tail -3 $T/$s.log; }; done; }
f menu_all & f menu_default & f ask answer & f refund & wait          # ask and answer share the shop's port, so they take turns
python3 screens.py merge $T/{menu_all,menu_default,ask,answer,refund}.json > ../tui.json
