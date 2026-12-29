# Proofreading a machine's reading of old Khmer palm-leaf handwriting
Script: Aksar Chrieng / Mul; language Khmer, and Pali in Khmer script.

Sheets: data/work/proof/<leaf>_p1.png, _p2.png ... Open every sheet of your leaves with the Read tool and look closely. Each row is a strip of the photo; under each letter stands what the machine read. Red = the machine was unsure, the blue text below is its second guess, the small number is the letter's index in its line; the line number (from 1) is at the right.
As text: data/femc_photos/site_read.jsonl (per photo: lines > letters with t, sure, or, box). Titles: site/leaves.js. When a letter is unclear, enlarge it from the sheet or the photo (data/femc_photos/new, many or more, <leaf>-....jpg) with Pillow.

Correct real mistakes only:
- Read each line as text first: what story, law or chant is it? Then look at red letters, then at any black letter that makes no word where it stands.
- Change a letter when BOTH hold: the ink allows it, and the words around it clearly ask for it (a real Khmer, Pali or Sanskrit word, a known phrase, the metre). Good example: អាអាក់បែលី > អាអាក់ម្ហែសី (chief queen), where the second guesses fitted ink and sense.
- KEEP the scribe's spelling. Old and phonetic spellings are not mistakes: ហ្យើ, ព្យី, ដល without ់, ដ for ត, ក្ឌី, doubled letters. Never modernise.
- Easily confused in these hands: ត/គ/ភ/ក, ឆ/ន, ស/ល/ឃ, ម/ប/ច/ធ, វ/ភ, ិ/ី/ឹ/ឺ, ់/៌/៍/៏ or none, ថ/ផ, ដ/ឌ/ជ, ញ/ព.
- NEVER add letters the machine skipped into a neighbour (in a trial those were the ones that went wrong). A missing foot, vowel or sign of the SAME letter may be added when the ink shows it.
- A letter where there is no writing (hole, crack, stain, the leaf's page number) may be deleted: new text "". Check on the photo first.
- Not at least about 80% sure: leave it. A wrong 'correction' is worse than an unsure letter. Many leaves will have only 2 to 8 changes; none is fine too.
- Do not look for other copies or typed answers. Change no file except your own output.
Output: {"<leaf>": [[line counted from 0, letter index, "read as", "should be", "short reason: the word"], ...]}, every leaf of yours present even when empty. Check with Python that each "read as" equals the letter at that place.

# Second job: letters the machine skipped
Sheets: data/work/gaps/gNN.png, 27 pictures each (#n = sheet*27 + place). The red box is a gap between two letters that has some ink in it. What was read around it is in data/work/gaps/context.txt, where [?] is the gap; "line" and "place" there are what you write in the output.
In most gaps NOTHING is missing: a string hole, a stain, a crack, or the tail / vowel / ះ of the neighbour that is already in its text. About 1 in 10 is a real skipped letter. Real example: ព្រះ [?] តិទេស្សរាជ was ប្ទា (ព្រះបាទ, with ទ as a foot).
Add one only when you can read the whole letter in the ink AND it fits the words around it. Enlarge the photo first with Pillow (photo path, x0,x1,y0,y1 are in list.json, same order as #). If a letter is clearly there but you cannot read it, list it under "seen" instead.
A gap where the neighbour's own mark was dropped (its text lacks a ះ or ា that the ink shows) is a normal correction of that neighbour.
Output of this job: {"add": {"<leaf>": [[line, place, "", "letter", "reason"], ...]}, "fix": {"<leaf>": [[line, letter index, "read as", "should be", "reason"], ...]}, "seen": [n, ...]}

# When several helpers share the work
Give each its own leaves and its own output file. Letter numbers count in site_read.jsonl as it stands before any change, so do not replace that file until all are done.
