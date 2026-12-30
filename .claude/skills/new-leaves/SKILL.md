---
name: new-leaves
description: Add new Khmer palm-leaf manuscripts to the site from start to finish - find ones that are open, fetch photos, read them, cut them out, correct skipped and misread letters, translate, check and publish. Use when asked for more leaves or data, or to clean, patch, proofread, translate or re-cut leaves.
---

# New leaves, from finding them to publishing them

Run everything from the repo root. Scripts are in `.claude/skills/new-leaves/scripts/`; their working files go to `data/work/` (not in git). Below, `PY` is `.venv/bin/python` and `$K` is that scripts folder.

## Rules that do not bend
- **Only what BDRC marks `AccessOpen` and `StatusReleased`.** Not open, withdrawn or unclear: leave it out. `fetch.py` checks each record.
- **Never publish** SleukRith photos, its typed text, or models trained on it: no licence.
- **Leave nothing out for its subject.** Cures, spells, fortune-telling and ritual manuals belong in the library like any other book (the owner's decision). Pages of cures say they are not medical advice.
- A leaf that only the photo shows to be unfit (a rite, too faded, notes between the lines) goes in `OUT` in `library/make_leaves.py`, with the reason.
- **Never ask the owner to label or correct leaves.**
- **Before writing any Khmer, read [writing-khmer.md](writing-khmer.md).** Look up every phrase you are not sure of in Khmer Wikipedia with `$K/khwiki.py "..."`; no hits means say it another way.
- Every machine reading, AI correction and AI translation is called that on the page. Nobody has checked them.
- Fetch slowly (`fetch.py` waits between requests, and stops after three "busy" answers). Do not remove that.

## 1. Find and fetch
```
curl -s 'https://archive.org/advancedsearch.php?q=collection:bdrc-khmermanuscripts&fl[]=identifier,title,subject&rows=6000&output=json' -o data/work/ia_list.json
PY $K/pick.py            # groups titles by work, so the choice is varied; writes data/work/groups.json
PY $K/fetch.py 100       # one photo per manuscript, into data/femc_photos/more; stop and restart freely
PY $K/check_photos.py    # black and white, cut off, little text
```
Needs about 0.7 MB per photo and stops when the disk is under 2.8 GB free. Look at a few photos yourself: titles are sometimes wrong.

## 2. Read
**Always read leaves with our own reader (`models/best.pt`)**, never with another OCR or by having an AI type out the leaf. AI only checks and corrects what our reader wrote.

`zsh $K/read.sh 24` reads every photo not read yet into `data/femc_photos/best_read.jsonl`. Then, **only when no proofreading is under way** (corrections count letters in this file):
`cp data/femc_photos/best_read.jsonl data/femc_photos/site_read.jsonl`

## 3. Cut out and build
```
PY library/make_leaves.py data/femc_photos/site_read.jsonl data/bdmeta site data/femc_photos/new data/femc_photos/many data/femc_photos/more
```
It cuts the leaf from its black background, marks torn, blank and poorly read leaves with a warning (they are shown, never dropped in silence), applies `library/corrections.json`, and writes `site/leaves.js` and `site/text/`. (`data/bdmeta` holds BDRC's records, `W….ttl` and `MW….ttl`.)

**Cutting correctly.** Look at each new leaf on the page, wide and at phone size:
- The whole outline is there, no black corners, no second leaf, no letters lost at the edge.
- A strip in the text list must not slice a letter. `near()` in `site/read.js` widens a strip over the gap beside it. If a letter is still cut in half, **the reader has probably skipped it**: the text is missing it too. Fix the text (step 4), not only the picture.

Then `python3 library/make_kinds.py` and then `library/make_works.py`, always last: it puts every leaf on its shelf. New titles need a subject in `library/kinds.json`; without one they stand under "Not sorted yet".

## 4. Patch the reading
```
PY $K/sheets.py; node $K/shoot.mjs   # repeat shoot until it says 0 of 0
PY $K/gaps.py                        # gaps between letters that have ink in them
```
Read `proofreading.md`, then go through both sets of sheets. About 1 gap in 10 is a real skipped letter. Then:
`python3 $K/apply.py <files>` to see what would be refused, and again with `--write`. Rebuild (step 3).

Corrections improve the text on the site. Teaching only the word sense with them did nothing for the reader (6.72% before, 6.73% after). Practice lines made from them, in two averaged training runs, came with a small gain (6.73% to 6.51%), so never promise more.

## 5. Translate
Read `translating.md`. Translate **after** patching, from the rebuilt text in `site/text/<no>.json`, into `site/text/en/<no>.json`, then build again so the leaf is marked as translated.

## Whole books
A leaf on the site is one page of a book. To give the other pages text too:
```
PY $K/book.py 1FEMC034320      # every photo of that book, slowly, one book at a time
zsh $K/read_books.sh           # our reader; can run while book.py fetches
zsh $K/queue_books.sh 60       # or both, for every book of up to 60 pages, shortest first
PY library/make_pages.py data/femc_photos/books/read.jsonl data/femc_photos/books site
```
then build again (step 3) so `leaves.js` knows which pages have text. Only books read to the end are used. Photos are not copied: the page shows them from BDRC. These pages have the machine's reading alone, and the page says so.

## 6. Check and publish
- `for t in titles rule old_spelling closest; do node test/$t.mjs & done; wait`
- Every `{…}` in the English must be on its leaf; as many English lines as Khmer lines.
- Look at several new leaves in Khmer and English, 1300 and 390 px wide: no sideways scrolling, pointing at a line marks the right place on the photo.
- Update the counts in `README.md` and `docs/`.
- Merging to `main` publishes. The publish step sometimes fails at GitHub: check that the run passed, else `gh workflow run "Publish the site" --ref main`. Do that only when the owner has asked for it, then check the live site.
- Tell the owner how many leaves were added, how many left out and why, and what is still unchecked.

**Speed.** With `coremltools` in `.venv`, the reader runs on the Mac's Neural Engine (`reader/neural.py`): 2.7 s a page instead of 8.2 s on the graphics chip, with the same score on 18 checking leaves (267 and 270 wrong of 3,930 clusters). `NO_NEURAL=1` switches it off. When it is still slow, the Mac is short of memory.
