# Khmer leaves

Search inside Khmer palm-leaf manuscripts (សាស្ត្រាស្លឹករឹត), even when some letters were read wrong.

The [Buddhist Digital Resource Center](https://khmer-manuscripts.bdrc.io/) has put 11,596 of these manuscripts online as photos. You can search their titles. The records we opened say "Etext: Not available", so the text inside can't be searched.

**Status: a first test with two leaves.** Open `docs/index.html`.

## The idea

1. Read the leaf from the photo.
2. Search it with the engine from [abugida-search-benchmark](https://github.com/chheangg/abugida-search-benchmark), which was made for misspelled Khmer.

## Does search survive reading mistakes?

1,000 passages of modern Khmer web text, 300 letters each, and 300 words that occur in only one passage. Found in the first 10 / found first, out of 100:

| Letters wrong | Exact match | Word splitter | 2-letter pieces | This engine |
|---|---|---|---|---|
| 0% | 100 | 100 / 100 | 100 / 88 | 100 / 98 |
| 4% | 82 | 77 / 77 | 95 / 85 | 94 / 89 |
| 10% | 53 | 48 / 48 | 88 / 71 | 87 / 74 |
| 20% | 28 | 21 / 21 | 78 / 55 | 75 / 54 |
| 30% | 13 | 9 / 9 | 65 / 43 | 59 / 35 |

- Cutting text into small pieces is what helps. Plain 2-letter pieces do as well as this engine, and better at 30%.
- The mistakes are random letters in modern Khmer. Real reading mistakes and old spelling will be different.
- Exact match is only counted as found or not.

Run it: `node test/noise.mjs docs.tsv`. The text was [KSE-Web3K](https://huggingface.co/datasets/Backkh/KSE-Web3K) (CC BY-NC-ND 4.0) and is not stored here.

## The leaves

Medicine manual, [MW1FEMC010076](https://library.bdrc.io/show/bdr:MW1FEMC010076), images 9 and 10. The AI (Claude) read the repeated words, such as ថ្នាំ, ឱ្យយក and ហាលថ្ងៃ, but not most ingredients or illnesses. A Khmer speaker has confirmed ឬសដូង (hemorrhoids) in lines 1 and 5, and ស្លើកក្រូចឆ្មា (lime leaf) in line 5. The word before ឬសដូង in line 5 is បំពូក, written បំពុក on the next leaf (image 10, line 1). A Khmer speaker agrees the first letter looks like ប. We first read it as ចំពូក (type) and changed it after seeing the clearer copy. Its meaning is uncertain: it seems to be a way of treating, because the next remedy is ថ្នាំលាប (medicine to apply). The rest is not checked. **Do not use it as medicine.**

## Earlier work

- [SleukRith Set](https://github.com/donavaly/SleukRith-Set): 657 annotated pages, by Dona Valy and others.
- [Valy, Verleysen and Chhun (2019)](https://www.scitepress.org/Papers/2019/75555/75555.pdf) read single cut-out words from it with 3.8% of letters wrong. Whole pages are harder.

We found no full-text search for these manuscripts, but may have missed one.

## Rights

The photos are loaded from BDRC and not copied here. Their reuse terms still need checking. No code licence chosen yet. Written with Claude Code.
