#!/bin/sh
# reader/keep_going.sh log command...   macOS sometimes stops long GPU work; start again from the last save, at most 8 times
log=$1; shift
for i in 1 2 3 4 5 6 7 8; do "$@" >> "$log" 2>&1 && exit 0; echo "stopped, starting again ($i)" >> "$log"; sleep 10; done; exit 1
