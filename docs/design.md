# Design

The site is a small museum: a dark room, real leaves, short labels.

| Part | Why |
|---|---|
| **The fan** | Real leaves turning around the cord hole, the way a bundle opens in the hand. It opens when you arrive, follows the pointer a little, and closes as you scroll away |
| **The wall** | Eleven whole leaves, each with its title. No torn ones, and no empty places for photos we do not have |
| **The shelf** | Four stacks, each as thick as the number of manuscripts in it |
| **Results** | A plain list, like a search engine. Copies of one title stand together. A word found inside a leaf shows the piece of the photo it is on |
| **One leaf** | The photo and the same leaf in clear letters stay on screen together. In the text below, each piece turns over to show its own photo |
| **Annotate** | Every letter stands under its own place on the photo, with the unsure ones in red and the reader's second guess one press away. Corrections stay in the visitor's browser until they send them as a public GitHub issue |
| **The reader** | What the model saw and wrote, how good it is, and where it fails. Its numbers come from [results.md](results.md) |
| **Khmer first** | One button changes the language |

People who ask their device for less motion get none.

## Colours

| Name | Colour | Used for |
|---|---|---|
| Night | `#101511` | The room the leaves are shown in |
| Wall | `#ffffff` | The page |
| Soot | `#161a17` | Text. Soot is what fills the scratches on a leaf |
| Living palm | `#1e3a2b` | Book covers and the search button |
| Dried leaf | `#dfc58d` | Only leaves and bundles |
| Red lacquer | `#ae1f1b` | Only what you searched for or pointed at |

## The photos

The eleven photos come from the [Buddhist Digital Resource Center](https://library.bdrc.io) (BDRC), made with FEMC, Digital Divide Data and Brechin Imaging Services, under Cambodia's Ministry of Culture and Fine Arts, with support from A Khmer Buddhist Foundation. We cut off the black background and made them smaller. Nothing on the leaves was changed.

- **Why we may show them:** [BDRC's access policy](https://www.bdrc.io/access-policies/) lists scanned manuscripts as public domain and open access, and says of public domain works: "Users are free to share and adapt them for any purpose. We ask users to credit BDRC where possible." All eleven records are marked open access.
- **What does not fit:** BDRC's image files also carry an automatic "In Copyright" tag. The same tag is on W1CZ1988, a work the policy itself calls public domain, so we take it for a default and follow the policy. Checked on 28 December 2026. If BDRC says otherwise, the photos come down.

[`library/make_leaves.py`](../library/make_leaves.py) makes them.

## Letters

Moulpali for titles and for the drawn leaf, Kantumruy Pro for the rest, Noto Serif Khmer for text read from leaves (it keeps the old spellings), Gentium Plus for Latin letters with marks.

We put ten Khmer fonts under real handwriting from four manuscripts. Metal was closest to the scribes: thin, slanted, with the hook on ង. Moulpali has the same hook, and a Khmer reader chose it because it is the clearest. Moulpali follows *aksar mul*, the round hand of old books; the font called Moul is closer to *aksar khom* ([khmerfonts.info](https://khmerfonts.info/styles.php)).

## The Khmer

The site's Khmer follows Khmer Wikipedia, after reading the openings of about 60 of its articles.

- A thing is named first, then defined: name, then គឺជា, then what it is.
- Examples come as មានដូចជា … ជាដើម, with និង before the last one.
- Buttons are short words with no ។.
- There is a space before ។, as in the article [សាស្ត្រាស្លឹករឹត](https://km.wikipedia.org/wiki/សាស្ត្រាស្លឹករឹត). Wikipedia itself is split on this.

The sentence under the title is word for word from that article. Many buttons are word for word from MediaWiki. The rest was written in the same pattern by an AI.

## English names

The names in [`library/english.txt`](../library/english.txt) are our own translation, made by an AI and not checked by a scholar. Heroes keep their names. Where the meaning was not clear, there is no English name. 508 of the 591 records have one.

## English text of the leaves

[`site/text/en/`](../site/text/en) holds 493 first leaves in English, and every page with text of the books in its folders, one string for each line on the leaf. An AI translated the machine's reading, so mistakes of both are in it, and nobody has checked it. `{…}` holds Khmer that could not be followed, as it stands on the leaf: about 6% of the text on a typical leaf, and up to a third on the hardest. 21 leaves are not translated because too little of them could be understood.

Browser translation is switched off on the site: it guesses word by word and invents sentences.

## Where the ideas came from

- How leaves are cut, scratched and blackened: the [Phnom Penh Post](https://www.phnompenhpost.com) on the maker Phoeun Phavy.
- Text must never cover the photo: the Johns Hopkins review of its own manuscript viewer. Line and text point at each other: Heidelberg's digital editions.
- Avoiding a generic look: [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky (CC BY 4.0).
