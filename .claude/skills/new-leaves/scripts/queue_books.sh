#!/bin/zsh
# Whole books, shortest first: fetches every page and reads it with our own reader. Can be stopped and started again.
# zsh queue_books.sh <longest book, in pages> [books to do first ...]
cd "$(dirname "$0")/../../../.."; K=.claude/skills/new-leaves/scripts; most=$1; shift
fetch() {
  for no in "$@" $(.venv/bin/python -c "
import json, sys
L = json.loads(open('site/leaves.js').read().split('globalThis.LEAVES=')[1].rstrip().rstrip(';'))
print(*[l['no'] for l in sorted(L, key=lambda l: l.get('of', 0)) if 0 < l.get('of', 0) <= int(sys.argv[1]) and 'r' not in l])" $most); do
    while [ "$(df -g . | awk 'NR==2{print $4}')" -lt 5 ]; do echo "$(date +%H:%M) disk under 5 GB, waiting"; sleep 600; done
    said=$(.venv/bin/python $K/book.py $no 2>&1); ok=$?; echo "$no ${said//$'\n'/ }"; [ $ok -ne 0 ] && return
  done; echo "all fetched"; }
fetch "$@" & job=$!
while kill -0 $job 2>/dev/null; do zsh $K/read_books.sh || exit 1; sleep 10; done
zsh $K/read_books.sh
