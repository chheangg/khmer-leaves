# Khmer leaves

An open reader and search for Khmer palm-leaf manuscripts (សាស្ត្រាស្លឹករឹត).

Thousands of these manuscripts are online as photos. You can search their titles, but not the words written on them. This project reads the handwriting, so that you can.

**Status: work in progress.** The search page finds 591 manuscripts by title. The reader gets about 89 of 100 clusters right, and no manuscript has passed our bar yet, so no leaf text is published.

## Credits first

- **[SleukRith Set](https://github.com/donavaly/SleukRith-Set)**, by Dona Valy, Michel Verleysen, Sophea Chhun and Jean-Christophe Burie (2017): 657 leaves outlined and typed by hand. The reader learned from them. Without this work there would be no reader.
- **EFEO** and the **FEMC** teams, who saved, catalogued and photographed the manuscripts. The catalogue on the search page is [theirs, on NAKALA](https://nakala.fr) (the record we checked is CC BY 4.0).
- **[Buddhist Digital Resource Center](https://khmer-manuscripts.bdrc.io/)**, for the Khmer Manuscript Heritage Project photos.
- **Se Mong Ly** and the **Buddhist Institute**, for the [typed Khmer Tipiṭaka](https://huggingface.co/datasets/siliconwat/khmer-tipitaka-transcription) (CC0), and **[SuttaCentral](https://suttacentral.net)** for the Pali texts.
- The Khmer reader who checked the reader's work, letter by letter.

## How good is it?

Khmer clusters wrong, on leaves the reader was not trained on. Lower is better.

| | Clusters wrong |
|---|---|
| **Exam: 87 leaves, photo only** | **10.5%** |
| Only bundles it never saw in training | 10.5% |
| The earlier reader on the same 87 leaves | 12.7% |

The earlier reader's first exam gave 11.8%, on 179 leaves. About half of those are training leaves now, and the 87 left are harder, so 11.8% and 10.5% cannot be compared. 71% of the exam's clusters come from one bundle; if every bundle counts the same, the reader gets 9.9% wrong with the lines given.

**The score is strict.** One wrong vowel makes the whole cluster wrong. Counting only letters and feet, 5.2% of the exam is wrong (lines given; feet that are drawn the same, ្ត and ្ដ, count as one).

**The typed text has mistakes too,** and they count against the reader. On the 56 leaves we check with, the reader differs from the typed text in 6.7% of clusters. With mistakes in the typing allowed for, we measure **4.2%** (likely 3.8 to 4.5%). AI judges decided who was right, not a scholar, and places where the reader and the typists make the same mistake are not counted ([how](METHOD.md#mistakes-in-the-typed-text)). Nobody has judged the exam leaves this way.

On 49 short pieces we also tried our earlier reader next to other open Khmer OCR. None of the others was made for palm leaves:

| Our earlier reader | Chakkhu | Tesseract Khmer | khmer-pali-ocr |
|---|---|---|---|
| **7.0%** | 55.6% | 91.7% | 95.5% |

(Those pieces are easier than the exam. [Why](METHOD.md#results).)

- A **cluster** is a letter with its feet and vowels, such as ស្លើ. If any part is wrong, it all counts as wrong.
- Our bar for publishing a manuscript's text is **5%**. We are not there yet. Until a person has checked that, only its title can be searched.
- Letters the reader is unsure of are marked. On the exam that was about one in eight, and 44% of those were wrong. Of the letters it was sure of, 5.3% were wrong.

The full method, the comparison with other OCR, and what did not work: **[METHOD.md](METHOD.md)**.

## Try it

Open `docs/index.html`. It needs no server.

To read a photo you need the trained models, which are not here yet: SleukRith Set states no licence, and we will ask its authors first. You can train your own with the steps in [METHOD.md](METHOD.md#run-it).

## Search

The search engine comes from [abugida-search-benchmark](https://github.com/chheangg/abugida-search-benchmark), made for misspelled Khmer. It has to cope with reading mistakes, so we tested it on 1,000 modern Khmer passages with letters broken at random. Found in the first 10, out of 100 searches:

| Letters wrong | Exact match | Word splitter | 2-letter pieces | This engine |
|---|---|---|---|---|
| 0% | 100 | 100 | 100 | 100 |
| 4% | 82 | 77 | 95 | 94 |
| 10% | 53 | 48 | 88 | 87 |
| 20% | 28 | 21 | 78 | 75 |
| 30% | 13 | 9 | 65 | 59 |

Cutting text into small pieces is what helps; plain 2-letter pieces do as well. Real reading mistakes are not random, so this is only a guide. Run it with `node test/noise.mjs docs.tsv` on text from [KSE-Web3K](https://huggingface.co/datasets/Backkh/KSE-Web3K) (CC BY-NC-ND 4.0, not stored here).

## What is where

| | |
|---|---|
| `docs/` | the search page |
| `reader/` | the handwriting reader; [LETTERS.md](reader/LETTERS.md) says which letters look alike |
| `library/` | makes the list of titles from the EFEO records |
| `test/` | tests: `node test/titles.mjs`, `rule.mjs`, `old_spelling.mjs` |

## Rights

Photos, typed SleukRith text and models are not stored here. The page loads two leaf photos from BDRC, whose manifest says "In Copyright"; they will be removed before this goes public unless BDRC agrees. No code licence chosen yet. Written with Claude Code.

**Do not use the medicine leaves as medicine.**
