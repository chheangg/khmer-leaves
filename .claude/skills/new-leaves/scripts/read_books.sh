#!/bin/zsh
# Reads every page fetched by book.py with models/best.pt, into data/femc_photos/books/read.jsonl. Stop and restart freely; waits for more while book.py runs. Photos fetched first are read first.
cd "$(dirname "$0")/../../../.."; B=data/femc_photos/books; O=$B/read.jsonl; touch $O; mkdir -p data/work
while :; do
  todo=$(python3 -c "
import glob, os, re
done = set(re.findall(r'\"photo\": \"([^\"]+)\"', open('$O').read()))
print(*[p for p in sorted(glob.glob('$B/*/*.jpg'), key=lambda p: (os.path.getmtime(p) if os.path.exists(p) else 0, p)) if os.path.basename(p) not in done][:96], sep='\n')")
  if [ -z "$todo" ]; then pgrep -f "scripts/book.py" >/dev/null && { sleep 20; continue; } || break; fi
  before=$(wc -l < $O); .venv/bin/python reader/leaf.py models/eyes.pt models/best.pt $(echo $todo) >> $O 2>> data/work/read.err
  [ "$(wc -l < $O)" = "$before" ] && { echo "stuck on: $(echo "$todo" | awk 'NR==1')"; exit 1; }
done; echo "read $(wc -l < $O)"
