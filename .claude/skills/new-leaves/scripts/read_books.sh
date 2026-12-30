#!/bin/zsh
# Reads every page fetched by book.py with models/best.pt, into data/femc_photos/books/read.jsonl. Stop and restart freely; waits for more while book.py runs.
cd "$(dirname "$0")/../../../.."; B=data/femc_photos/books; O=$B/read.jsonl; touch $O; mkdir -p data/work
while :; do
  todo=$(ls $B/*/*.jpg | grep -vFf <(grep -oE '"photo": "[^"]+"' $O | cut -d'"' -f4; echo __none__) | awk 'NR<=96')
  if [ -z "$todo" ]; then pgrep -f "scripts/book.py" >/dev/null && { sleep 20; continue; } || break; fi
  before=$(wc -l < $O); .venv/bin/python reader/leaf.py models/eyes.pt models/best.pt $(echo $todo) >> $O 2>> data/work/read.err
  [ "$(wc -l < $O)" = "$before" ] && { echo "stuck on: $(echo "$todo" | awk 'NR==1')"; exit 1; }
done; echo "read $(wc -l < $O)"
