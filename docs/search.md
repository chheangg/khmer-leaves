# Search

The search engine comes from [abugida-search-benchmark](https://github.com/chheangg/abugida-search-benchmark), made for misspelled Khmer. It has to cope with reading mistakes, so we tested it on 1,000 modern Khmer passages with letters broken at random. Found in the first 10, out of 100 searches:

| Letters wrong | Exact match | Word splitter | 2-letter pieces | This engine |
|---|---|---|---|---|
| 0% | 100 | 100 | 100 | 100 |
| 4% | 82 | 77 | 95 | 94 |
| 10% | 53 | 48 | 88 | 87 |
| 20% | 28 | 21 | 78 | 75 |
| 30% | 13 | 9 | 65 | 59 |

Cutting text into small pieces is what helps; plain 2-letter pieces do as well. Real reading mistakes are not random, so this is only a guide. Run it with `node test/noise.mjs docs.tsv` on text from [KSE-Web3K](https://huggingface.co/datasets/Backkh/KSE-Web3K) (CC BY-NC-ND 4.0, not stored here).
