# How it works

The aim is to make the text inside Khmer palm-leaf manuscripts searchable, whoever wrote them.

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

The last rounds also practised on 2,106 pieces (15,691 clusters) of Heritage Project leaves that nobody has typed. A piece was used only where five of our readers agreed on at least five clusters in a row and each was at least 90% sure. On pictures a Khmer reader had corrected, three readers that had not learned from them were right in 115 of 116 such clusters. Two such rounds, with 12% and 30% of the practice from those pieces, were averaged.

In one more round, a quarter of the practice was real lines in which a letter, foot or sign had been swapped for another real one, so that rare clusters came up more often (`reader/glyphs.py`, `reader/rare.py`). 376 clusters from the typed Tipiṭaka were added to what the reader can write. The reader used here is the average of that round and the one before.
