# How good is it?

Every number we have, with its limits. For how the reader works, see [how-it-works.md](how-it-works.md).

## The present reader

The reader was chosen on the checking lines. Then it read the 87 exam leaves (23,977 clusters), which it had not trained on. The earlier reader read the same leaves.

| Clusters wrong | Earlier reader | **Present reader** |
|---|---|---|
| **Photo only** | 12.7% | **10.5%** (likely 9.4 to 12.0%) |
| Photo only, bundles never seen in training | 13.0% | 10.5% |
| Lines given | 12.6% | 10.3% |
| Lines given, without word sense | 13.8% | 10.7% |
| Main consonants, photo only | 5.4% | 3.7% |
| Letters, photo only | 8.1% | 6.6% |
| Checking lines (277) | 7.6% | 6.7% |

- **The exam is the number to quote.** The checking lines were used to choose the reader, and most come from bundles it also trained on.
- 71% of the exam's clusters come from one bundle, `kandal_tekvil_01`. If each of the 13 bundles counts the same, the present reader gets 9.9% wrong with the lines given, the earlier one 11.4%.
- 3% of the exam leaves are under our 5% bar.
- **A newer reader, not in this table.** On 29 December 2026 two more training runs were averaged, partly with practice from the site’s corrected leaves. On the checking lines it gets 6.5% wrong instead of 6.7% (856 mistakes instead of 884 in 13,142 clusters). It has not sat an exam, so 10.5% stays the number to quote. It read the 66 newest leaves on the site; the other 448 were read by the one before it.
- Unsure clusters are 11.8% of the exam, and 43.9% of them are wrong. Of the sure ones, 5.3% are wrong; for the earlier reader that was 4.8%. So it marks fewer letters, and misses slightly more.
- These leaves were also part of the earlier reader's exam, and the version before the rare-cluster round read them too: 10.7%, photo only. Each reader was chosen before it saw them. They should not be used to choose between readers from now on: the next exam needs new leaves.

**Heritage Project leaves.** On 196 clusters that a Khmer reader corrected, the present reader gets 18 wrong with word sense. Before it had practised on such leaves it was 22. That is too few to call it a gain.

**Single words.** The ICFHR 2018 contest used words cut out of SleukRith leaves. We marked 481 of its test words, all from checking leaves, with the reader from two rounds before:

| | Letters wrong | Words wrong |
|---|---|---|
| Ours, reading the whole line | 2.4% | 8.3% |
| Ours, seeing only the cut-out word | 3.3% | 11.9% |
| KH-SADA (Thuon, Du, Zhang, 2022), as published | 2.45% | 11.07% |

This is not an exact comparison: theirs is on the whole test set of about 7,800 words, letters may not be counted the same way, and our reader was chosen on these checking leaves. Their published weights lack the part that writes the text, so we could not run their reader.

## Mistakes in the typed text

Everything above counts the typed text as right. It is not always. A Khmer reader looked at 67 suspicious places without knowing which answer was whose, and chose our reader 52 times and the typed text 11 times. Those places were picked because they looked wrong, so they do not give a rate.

For a rate, AI judges (Claude) looked at a random 320 of the present reader's 883 differences on the checking lines. Each case was seen by two judges, who saw the ink and other letters from the same manuscript, but not whose answer was whose. 160 hidden cases with a known answer were mixed in, made from the same mix-ups and about as doubtful to the reader. The scoring was written before the answers came in.

| Checking lines, clusters wrong | |
|---|---|
| Strict | 6.7% |
| **With mistakes in the typed text allowed for** | **4.2%** (likely 3.8 to 4.5%) |

- Single verdicts were right on 89% of the hidden cases. Corrected for that, our reader was right in 43% (37 to 50%) of the differences that could be judged: 59% where it was at least 85% sure, 21% where it was not.
- 113 differences were not judged and all count as the reader's mistakes: 74 clusters left out or added, and 39 with feet that are drawn the same (្ត and ្ដ).
- The two judges agreed on 83% of the real cases and 91% of the hidden ones, so the real ones were harder. If single verdicts were right only 75% of the time, the result would be 4.4%.
- The judges are the same AI, so they can share a mistake. No manuscript scholar has checked them.
- Only places where our reader differs were judged. Mistakes that the reader and the typists share stay hidden, so the true number is somewhat higher.
- The checking lines were used to choose the reader. The exam leaves have not been judged, and their strict 10.5% stands.
- An earlier round, on the version before the rare-cluster round, gave 5.2%. It judged only the differences where the reader was sure and counted all the others against it.
- No score in the tables above uses these corrections.

**Where the mistakes are.** Clusters typed 10 times or fewer in training are 5% of the checking lines and about a third of the mistakes; those never typed there are always wrong. 42% of the mistakes are only a vowel or sign. A space beside a cluster does no harm, but the last cluster of a line is wrong twice as often, partly because ៈ and ះ drawn far from their letter are left out.

## Proofreading by AI

Claude compared the reader's text with the photo and changed a letter only where both the ink and the words around it asked for it.

| | |
|---|---|
| Blind trial, 6 typed leaves, 1,237 clusters | 8.5% wrong became 7.1% |
| Its 22 changes | 19 right, 2 wrong, 1 made no difference |
| Then on all 514 leaves of the site, 140,721 clusters | 6,546 changed (4.7%), 4,676 of them marked unsure; 214 are letters the reader had skipped |

- Five of the 19 right changes removed marks from one line that was not writing. Six leaves are few.
- The 514 leaves have no typed text, so nobody knows how many of those changes are right. On some Pali leaves Claude also used its memory of known texts, which can hide the scribe's own spelling.
- Every change and its reason is in [corrections.json](../library/corrections.json). A Khmer reader found three of them; no person has checked the rest.

## The earlier reader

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

## New scribes

This was done with the earlier reader.

A Khmer reader checked 21 short pieces from 21 manuscripts that the reader had never been taught with typed text. The pieces were chosen to hold several unsure letters, so they are harder than average.

| | Changed by the Khmer reader |
|---|---|
| All 378 clusters | 31 (8.2%) |
| Unsure, red | 30 of 104 |
| Sure, black | 1 of 274 |

About 23.5% of the clusters on new leaves are red. At those rates a whole line would be about 7% wrong. **That is probably too kind.** The checker saw our text while checking, which hides mistakes, and on the exam 4.5% of the sure clusters were wrong, not 1 in 274. We expect new scribes to be closer to the exam's 12 to 13%. Some of those manuscripts gave unlabelled practice lines to earlier rounds.

## Next to other readers

49 pieces of 20 clusters (980 in all) from the checking lines:

| Reader | Made for | Clusters wrong | Letters wrong |
|---|---|---|---|
| **Our earlier reader** | palm leaves | **7.0%** | **4.2%** |
| [Chakkhu](https://huggingface.co/muyleanging/Chakkhu-OCR-Khmer) | modern Khmer | 55.6% | 45.4% |
| [Tesseract `khm`](https://github.com/tesseract-ocr/tessdata_best) | print | 91.7% | 83.4% |
| [khmer-pali-ocr](https://huggingface.co/siliconwat/khmer-pali-ocr) | printed Pali books | 95.5% | 89.2% |

These are checking lines, so our own figure is on the kind side; on the exam it is 11.5%. The gap to the others is far larger than that.

None of the others was made for palm leaves, so this says that leaves need their own reader, not that those are bad at their own job. Each got every piece prepared in three ways, and its best way counts.

**The closest earlier work** is Dona Valy's PhD thesis (*Document Image Analysis and Text Recognition on Khmer Historical Manuscripts*, UCLouvain, January 2020), by the maker of the SleukRith Set. Both readers learned from that set.

| Letters wrong | Valy | **Ours** |
|---|---|---|
| **From the whole photo** | 35.30% | **6.6%** |
| Lines given | 7.81% (short pieces also given) | 6.5% |
| Single words cut out by hand | 3.80% (words wrong: 11.81%) | 3.3% (words wrong: 11.9%), on 481 other words, by an older reader |

- **Not the same test.** Valy keeps about 30 to 40% of the samples for testing, and the thesis does not say whether scribes in the test also appear in training. Ours is 87 leaves, 63 of them from bundles never seen in training. We trained on 514 of the 657 leaves, more than Valy did. Letters may not be counted in quite the same way.
- **The big gap is in cutting, not in reading.** Valy cuts each line into pieces of up to four clusters at the gaps between letters, and the thesis itself puts the 35.30% down to that step. We read the whole line at once, so there is nothing to cut.
- **What we do that the thesis lists as future work:** a language model after the reader, and finding lines with a neural network.
- **What the thesis does that we do not:** the reader is also taught where each letter sits, from the hand-drawn outlines (a "glyph-class map"). In Valy's test that took letters wrong from 3.88% to 3.80%. We use the outlines to find lines and to paste rare clusters, not to teach the line reader.

A 2026 paper by Nguyen and others ([TrOCR on Khmer palm leaves](https://doi.org/10.1007/978-981-92-7411-6_13)) is not open, and we have not read it.

## Limits

- Settings were chosen on a third of the checking lines and marked on the rest, but the same checking lines were looked at many times.
- Worn leaves, medicine texts and rare signs are much harder. The reader does not know the quotation mark ».
- ត and គ, ឆ and ន, ិ ី ឹ, and the small stroke ់ are still mixed up most. See [letters.md](letters.md).
- Nothing here has been checked by a manuscript scholar yet. **Do not use the medicine texts as medicine.**
