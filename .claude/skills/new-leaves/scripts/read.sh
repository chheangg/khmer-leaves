#!/bin/zsh
# Reads every new photo once with models/best.pt; can be stopped and started again.   zsh read.sh [photos at a time]
cd "$(dirname "$0")/../../../.."; O=data/femc_photos/best_read.jsonl; touch $O; mkdir -p data/work
while :; do
  todo=$(ls data/femc_photos/more/*.jpg | grep -vFf <(grep -oE '"photo": "[^"]+"' $O | cut -d'"' -f4; echo __none__) | head -${1:-24})
  [ -z "$todo" ] && break
  before=$(wc -l < $O); .venv/bin/python reader/leaf.py models/eyes.pt models/best.pt $(echo $todo) >> $O 2>> data/work/read.err
  [ "$(wc -l < $O)" = "$before" ] && { echo "stuck on: $(echo "$todo" | head -1)"; exit 1; }
done; echo "read $(wc -l < $O)"
