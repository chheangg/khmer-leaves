[![សាស្ត្រាស្លឹករឹត: palm leaves fanned out beside the title](docs/banner.jpg)](https://chheangg.github.io/khmer-leaves/)

# Khmer leaves

**សាស្ត្រាស្លឹករឹត.** A computer reader and a search page for Khmer palm-leaf manuscripts.

Thousands of these manuscripts are online as photos. You can search their titles, but not the words written on them. This project reads the handwriting, so that you can.

**[Open the search page](https://chheangg.github.io/khmer-leaves/)** · **[What we found](docs/README.md)**

## Where it stands

- **What each manuscript is**, in a sentence or two under its title ([`library/make_works.py`](library/make_works.py)): 89 works have their own words, the rest the words about their subject. Written by an AI; nobody has checked them.
- **Books are on shelves by subject**, from suttas to fortune-telling. BDRC names a subject for only a few, so an AI sorted them by title ([`library/kinds.json`](library/kinds.json)); nobody has checked it.
- **Title search works**, over 5,372 manuscripts at the Buddhist Digital Resource Center whose records we checked to be open and scanned.
- **The reader gets about 9 in 10 clusters right** on leaves it never trained on. A cluster is a letter with its feet and vowels, such as ស្លើ.
- **693 leaves are on the site, next to their photos.** 519 are whole and read well. The rest are torn, blank or poorly read, and each says so. A machine read them and nobody has checked the text yet; the site says so on every one. An AI compared 514 of them with the photo and changed [about 6,500 letters](library/corrections.json). An AI translated 653 of the leaves into English. 617 books, among them all those on the front page, have been read from cover to cover, and 573 are in English on every page with text; words the AI could not follow stay in Khmer. One book, 1FEMC035693, was read badly, so an AI corrected its Khmer from the photos; every page says how many letters it changed. An AI also writes a short overview of each book from its English, in both languages, and looks up how Khmer Wikipedia writes a phrase before using it ([the rule](.claude/skills/new-leaves/writing-khmer.md)). Most other manuscripts have one page read so far. Short books are now being read to the end, in Khmer first; every book's page says how many of its pages are read and how many are in English. Sexual passages about a character the leaf gives as under 18 are not translated: a note there says what happens in the story and why, and the Khmer and the photo stay. The modern stickers on the cover boards were read by an AI, not by our reader, and say so. Outside the first leaf the text has not been compared with the photo.
- **Anyone can correct the text** on the [annotate page](https://chheangg.github.io/khmer-leaves/annotate.html), where the reader has already filled everything in. [About the reader](https://chheangg.github.io/khmer-leaves/model.html), and a [short paper](https://chheangg.github.io/khmer-leaves/paper.html) on all of it.

| Clusters wrong | |
|---|---|
| **Exam:** 87 leaves it never trained on, from the photo alone | **10.5%** |
| Our earlier reader on the same leaves | 12.7% |
| Leaves we check with while building | 6.7% |
| The same leaves, with mistakes in the typed text allowed for | 4.2% |

The exam is the number to quote. The 4.2% was judged by AI, not by a scholar, and only on the leaves we also used to choose the reader. [All results and their limits](docs/results.md).

## What is where

| | |
|---|---|
| [`docs/`](docs/README.md) | what we found, page by page |
| `site/` | the search page. Run `python3 -m http.server -d site` and open http://localhost:8000 |
| `reader/` | the handwriting reader |
| `library/` | makes the list of titles |
| `test/` | `node test/titles.mjs`, `rule.mjs`, `old_spelling.mjs` |

## Credits

- **[SleukRith Set](https://github.com/donavaly/SleukRith-Set)**, by Dona Valy, Michel Verleysen, Sophea Chhun and Jean-Christophe Burie (2017): 657 leaves outlined and typed by hand. Without this work there would be no reader.
- **EFEO** and the **FEMC** teams, who saved, catalogued and photographed the manuscripts. The catalogue on the search page is theirs, [on NAKALA](https://nakala.fr).
- **[Buddhist Digital Resource Center](https://khmer-manuscripts.bdrc.io/)** (BDRC), with FEMC, Digital Divide Data, Brechin Imaging Services and A Khmer Buddhist Foundation, under Cambodia's Ministry of Culture and Fine Arts: the photos of the eleven leaves.
- **[Khmer Wikipedia](https://km.wikipedia.org/wiki/សាស្ត្រាស្លឹករឹត)**, whose wording the site's Khmer follows.
- **Se Mong Ly** and the **Buddhist Institute**, for the [typed Khmer Tipiṭaka](https://huggingface.co/datasets/siliconwat/khmer-tipitaka-transcription), and **[SuttaCentral](https://suttacentral.net)** for the Pali texts.
- The Khmer reader who checked the reader's work, letter by letter.

## Rights

| What | Whose | Terms |
|---|---|---|
| Code | this project | [MIT](LICENSE) |
| Leaf photos, `site/leaves/` | BDRC and its partners above | Public domain, by [BDRC's access policy](https://www.bdrc.io/access-policies/). [Details](docs/design.md#the-photos) |
| Titles, not on the site while EFEO’s photos cannot be opened, `library/efeo_titles.js` | EFEO | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Khmer wording taken from Wikipedia, in `site/words.js` | Khmer Wikipedia's authors | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

The SleukRith photos, its typed text and our trained models are **not** here: SleukRith Set states no licence, and we will ask its authors first.

Some manuscripts are about medicine. **Do not use them as medicine.** Written with Claude Code.
