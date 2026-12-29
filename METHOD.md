# How it works, and how well

The aim is to make the text inside Khmer palm-leaf manuscripts searchable, whoever wrote them. This page says what we did, what worked, what did not, and how sure we are.

## What we count

Khmer is not written letter by letter in a row. ស្លើ is one **cluster**: a main letter with its feet and vowels around it. We count a cluster as wrong if any part of it is wrong. Letter counts look better and mean less, so they are always given second.

"Wrong" is the number of clusters to add, remove or change, divided by the clusters a person typed. The text we aim for is **what the scribe wrote**, in the scribe's spelling, not today's.

## Data

| What | How much | Used for |
|---|---|---|
| [SleukRith Set](https://github.com/donavaly/SleukRith-Set) (Valy, Verleysen, Chhun, Burie, 2017) | 657 leaves, outlined and typed by hand | 514 to train, 56 to check, 87 for the exam |
| [Khmer Manuscript Heritage Project](https://khmer-manuscripts.bdrc.io/) (BDRC, EFEO, FEMC) | 620 leaves, photos only | practice on text our own readers agreed on; checking new scribes |
| [Khmer Tipiṭaka](https://huggingface.co/datasets/siliconwat/khmer-tipitaka-transcription), Buddhist Institute edition, typed by Se Mong Ly (CC0) | 52,016 pages | finding which passage a leaf holds |
| [SuttaCentral](https://suttacentral.net) Pali | root texts | the same, earlier |

The SleukRith leaves are split by a fixed rule on the file name, so a leaf's two sides stay together. The checking leaves mostly come from bundles that are also in training. At first 422 leaves were for training and 179 for the exam. After the earlier reader had sat that exam, 92 of the 179 moved to training, whole bundles at a time, to teach more handwriting. The other 87 were kept back. 63 of them come from bundles that are not in training.

## The reader

1. **Find the letters.** A small U-Net marks every letter shape on the photo. Letters that follow each other become a line, even when the leaf is bent.
2. **Cut and straighten.** Each line becomes a flat strip, twice the size the first step works at.
3. **Read the line.** A network of 6.6 million numbers (convolutions, then four transformer layers) reads the whole strip at once, at twice the size, so that small circles and crossing lines survive. White writing on black is turned round first. It gives clusters, trained with CTC. It builds a cluster from its parts, so what it learns about a foot under one letter helps under another. A wrong main letter costs more than a wrong vowel.
4. **Word sense.** A model of which clusters follow which (up to four in a row), learned only from the training leaves, chooses between readings the picture allows. It cannot invent a letter that the reader did not see as possible, and each change it makes keeps what the picture alone said.
Every cluster comes with how sure the reader is. Below 0.85, or changed by a later step, it is **unsure** and shown in red.

The earlier reader was trained on one laptop (MacBook Air M2), the present one on rented graphics cards (Modal). Lines are bent, faded and blurred while it practises. Rare clusters are practised more, partly by pasting them into other lines, an idea from Valy, Verleysen and Chhun (2020). The reader is also marked on feet and vowels alone, beside the whole cluster.

The last round also practised on 2,106 pieces (15,691 clusters) of Heritage Project leaves that nobody has typed. A piece was used only where five of our readers agreed on at least five clusters in a row and each was at least 90% sure. On pictures a Khmer reader had corrected, three readers that had not learned from them were right in 115 of 116 such clusters. The reader used here is the average of two such rounds, with 12% and 30% of the practice from those pieces.

## Results

### The present reader

The reader was chosen on the checking lines and frozen. Then it read the 87 exam leaves (23,977 clusters), which it had not trained on. The earlier reader read the same leaves.

| Clusters wrong | Earlier reader | **Present reader** |
|---|---|---|
| **Photo only** | 12.7% | **10.7%** (likely 9.6 to 12.0%) |
| Photo only, bundles never seen in training | 13.0% | 10.7% |
| Lines given | 12.6% | 10.6% |
| Lines given, without word sense | 13.8% | 11.1% |
| Main consonants, photo only | 5.4% | 3.8% |
| Letters, photo only | 8.1% | 6.7% |
| Checking lines (277) | 7.6% | 6.8% |

- **The exam is the number to quote.** The checking lines were used to choose the reader, and most come from bundles it also trained on.
- 71% of the exam's clusters come from one bundle, `kandal_tekvil_01`. If each of the 13 bundles counts the same, the present reader gets 10.0% wrong with the lines given, the earlier one 11.4%.
- 3% of the exam leaves are under our 5% bar.
- Unsure clusters are 12.1% of the exam, and 44.3% of them are wrong. Of the sure ones, 5.4% are wrong; for the earlier reader that was 4.8%. So it marks fewer letters, and misses slightly more.
- These leaves were also part of the earlier reader's exam. They should not be used to choose between readers from now on: the next exam needs new leaves.

**Heritage Project leaves.** On 196 clusters that a Khmer reader corrected, the present reader gets 20 wrong with word sense; before the last round it was 22, and from the picture alone 21 instead of 27. That is too few to call it a gain.

**Single words.** The ICFHR 2018 contest used words cut out of SleukRith leaves. We marked 481 of its test words, all from checking leaves, with the reader from just before the last round:

| | Letters wrong | Words wrong |
|---|---|---|
| Ours, reading the whole line | 2.4% | 8.3% |
| Ours, seeing only the cut-out word | 3.3% | 11.9% |
| KH-SADA (Thuon, Du, Zhang, 2022), as published | 2.45% | 11.07% |

This is not an exact comparison: theirs is on the whole test set of about 7,800 words, letters may not be counted the same way, and our reader was chosen on these checking leaves. Their published weights lack the part that writes the text, so we could not run their reader.

### The earlier reader

Its exam was run once, on 179 leaves (48,018 clusters) that were never used for training or for choosing settings. The reader was frozen first. About half of those leaves are in training now, so this table cannot be compared with the one above.

| Wrong | Exam, lines given | **Exam, photo only** | Checking lines (277) |
|---|---|---|---|
| **Clusters** | 11.5% | **11.8%** (likely 10.2 to 12.6%) | 7.6% |
| Pairs of clusters | 20.2% | 20.6% | 14.2% |
| Main consonants | 4.9% | 5.4% | 3.3% |
| Letters | 7.3% | 7.6% | |
| Clusters, bundles never seen in training | 12.6% | 12.7% | |
| Clusters, without word sense | 12.5% | | 8.7% |

- The checking lines look better because most come from bundles the reader also trained on, and because we looked at them many times.
- "Photo only" means the reader finds the lines itself. That costs almost nothing.
- 6% of the exam leaves are under our 5% bar.
- Unsure clusters are 17.6% of the exam, and 40.1% of them are wrong. Of the sure ones, 4.5% are wrong. So the marks help, but black does not mean certain.

One correction was made after the exam. The set stores the lines of 41 leaves out of order, and our marking script first compared them unsorted, which gave 22.7% for "photo only". We sorted the typed lines from top to bottom and marked the same saved readings again. The reader was not changed.

### New scribes

This was done with the earlier reader.

A Khmer reader checked 21 short pieces from 21 manuscripts that the reader had never been taught with typed text. The pieces were chosen to hold several unsure letters, so they are harder than average.

| | Changed by the Khmer reader |
|---|---|
| All 378 clusters | 31 (8.2%) |
| Unsure, red | 30 of 104 |
| Sure, black | 1 of 274 |

About 23.5% of the clusters on new leaves are red. At those rates a whole line would be about 7% wrong. **That is probably too kind.** The checker saw our text while checking, which hides mistakes, and on the exam 4.5% of the sure clusters were wrong, not 1 in 274. We expect new scribes to be closer to the exam's 12 to 13%. Some of those manuscripts gave unlabelled practice lines to earlier rounds.

### Next to other readers

49 pieces of 20 clusters (980 in all) from the checking lines:

| Reader | Made for | Clusters wrong | Letters wrong |
|---|---|---|---|
| **Our earlier reader** | palm leaves | **7.0%** | **4.2%** |
| [Chakkhu](https://huggingface.co/muyleanging/Chakkhu-OCR-Khmer) | modern Khmer | 55.6% | 45.4% |
| [Tesseract `khm`](https://github.com/tesseract-ocr/tessdata_best) | print | 91.7% | 83.4% |
| [khmer-pali-ocr](https://huggingface.co/siliconwat/khmer-pali-ocr) | printed Pali books | 95.5% | 89.2% |

These are checking lines, so our own figure is on the kind side; on the exam it is 11.5%. The gap to the others is far larger than that.

None of the others was made for palm leaves, so this says that leaves need their own reader, not that those are bad at their own job. Each got every piece prepared in three ways, and its best way counts.

Closest earlier work: Valy, Verleysen and Chhun ([2019](https://www.scitepress.org/Papers/2019/75555/75555.pdf)) read single words, already cut out of the same leaves, with 3.80% of letters and 11.81% of words wrong. That is a different task and a different split, so the numbers cannot be compared directly. A 2026 paper by Nguyen and others ([TrOCR on Khmer palm leaves](https://doi.org/10.1007/978-981-92-7411-6_13)) is not open, and we have not read it.

## What did not help

- **More training rounds on the reader's own readings.** 8.8%, 9.2% and 9.3% in turn. Their average, 8.7%, is what we use.
- **Restarting at full learning speed.** Errors rose before they fell. A tenth of the speed kept the reader steady but taught it nothing new.
- **Averaging what several readers see.** They put the same letter at slightly different places, so the average smears. With the letters lined up first it does help the picture alone (7.4% to 6.9%), but almost nothing is left after word sense (6.86% to 6.78%), for three times the work.
- **A bigger reader.** Six layers and half as wide again: 7.4% with word sense, against 6.9% for the sharper one.
- **Adding the typed Tipiṭaka to the word sense.** 8.16% against 8.07% with the leaves alone: scribes do not spell like the printed books.
- **A close-up second look.** A small network looks again at each doubtful letter, its signs, feet and vowels. 7.89% became 7.73% on lines not used to set it, with 41 lines better and 36 worse. Too small to trust, so it is off. The code is in `reader/closeup.py` and `reader/second.py`.
- **Corrections by an AI.** Claude corrected 25 pieces without seeing the typed text. Three changes helped, five did harm, so none of its corrections are used.
- **Printed books as the answer key.** On Pali leaves the reader's sure clusters differ from the book 12% of the time, but on the exam only 4.5% of them are wrong. Much of the difference is the scribe's spelling, not the reader.

## Limits

- Settings were chosen on a third of the checking lines and marked on the rest, but the same checking lines were looked at many times.
- Worn leaves, medicine texts and rare signs are much harder. The reader does not know the quotation mark ».
- ត and គ, ឆ and ន, ិ ី ឹ, and the small stroke ់ are still mixed up most. See [reader/LETTERS.md](reader/LETTERS.md).
- Nothing here has been checked by a manuscript scholar yet. **Do not use the medicine texts as medicine.**

## Run it

```
python -m venv .venv && .venv/bin/pip install torch==2.16.0 numpy==2.5.5 scipy==1.18.1 pillow==13.0.0 rapidfuzz==4.0.1
python reader/train.py data/sleukrith_full models/eyes.pt                         # finds letters
python reader/train_lines.py data/sleukrith_full models/eyes.pt models/lines.pt   # reads lines
modal run reader/cloud.py::main --runs "name:big=1,turn=1,..."                    # the sharp reader, on Modal; every setting is in reader/train_cloud.py
python reader/bdrc_labels.py make models/bdrc2.pkl                                # practice from leaves nobody typed, after reader/bdrc_read.py and reader/edges.py
python reader/adopt.py models/cloud/a_x_b.pt models/best.pt                       # makes a trained sharp reader ready for use
python reader/leaf.py models/eyes.pt models/best.pt photo.jpg                     # reads a photo, prints JSON
python reader/final.py data/sleukrith_full models/eyes.pt models/best.pt out.pkl val   # checking leaves; 'kept' is the exam
python reader/final.py score out.pkl
```

The photos, the typed SleukRith text and the trained models are not in this repository, because the sets they come from state no licence that lets us pass them on.
