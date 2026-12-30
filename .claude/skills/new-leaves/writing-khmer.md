# Writing Khmer for the site

**The rule: before you write a Khmer phrase that is not in this file and not already on the site, look up how Khmer Wikipedia writes it.**
`python3 .claude/skills/new-leaves/scripts/khwiki.py "ពាក្យ" "ពាក្យ"` (instant, many at once; it searches a copy of the whole Khmer Wikipedia) gives the number of articles that use exactly those words, and shows up to three sentences.

- **5 or more articles, used in your sense:** write it.
- **2 to 4:** read the sentences. Write it only if they mean what you mean.
- **0 or 1:** people do not write it that way. Say it another way and look that up. Keep a rare word only when it is the leaf's own word or a name, and then quote it: «...».
- Read the sentences, not only the number. «គួរអាន» has 40 articles, but the first is about the Quran. «ដាក់លើក្បូន» has 0; «បណ្ដែតក្បូន» is what people write.
- Look up the joints of a sentence too (who does what to whom, which small word goes with a verb), not only nouns.
- Some articles are machine translations about foreign films and games. Trust articles about Cambodia, Buddhism and Khmer tales.

## Every description starts from Khmer Wikipedia (the owner's rule)
A description must not be bare. Before writing one, find what Khmer Wikipedia says about its subject: `khwiki.py --find "ពាក្យ"`, then `khwiki.py --read "title"`. The spelling in the title may differ, so try several.
- **There is an article on the work or festival:** explain the subject the way it does (what it is, when and why people do it, what they believe, what the hard words mean), paraphrased in the article's own natural manner.
- **There is none:** use articles on what the book is about: the people in it (ព្រះឥន្ទ, យក្ស, ប្រេត), the kind of book (ជាតក, ព្រះវិន័យ, អភិធម្ម), the ceremony, the place. Then tell the book from its own pages.
- **Paraphrase:** take the facts, the order and the turns of phrase people use. Never copy a whole sentence; more than about eight words in a row the same is copying.
- **Judge the article:** some are machine translations, jokes or badly spelled (the one on នាងកាកី opens with nonsense). Take a fact only if it is sensible and fits the leaf; where the two differ, the leaf decides what this copy says. Keep usual modern spelling.
- Model: `site/about/1FEMC037360.json`.

## How to write
1. **Compose in Khmer.** Close the English, think what a Khmer reader wants to know, and write that. The two languages need not match line by line.
2. Flowing sentences, not a string of short ones (the owner's rule). Join related ideas with ដែល, ដើម្បី, ដោយ, ហើយ, ព្រោះ, ប៉ុន្តែ, លុះដល់, ប្រសិនបើ, as Khmer Wikipedia does; a short sentence only now and then, and never four ideas in one. End with « ។» after a space, as the site does.
3. Open the way Khmer Wikipedia opens an article: `X គឺជា + kind of work`, then what it tells.
4. Royal and sacred words for kings, the Buddha and monks (ព្រះអង្គ, សោយរាជ្យ, យាងទៅ, សម្ដែង, គង់). Plain words for everyone else.
5. Explain a term the first time. Quote letters and unusual words «ត».
6. No sales talk (អស្ចារ្យ, ដ៏ល្បីល្បាញបំផុត), no English idioms, no «វា» for a person or a book.
7. Read it aloud. If a sentence would sound odd from a monk or a teacher, change it.

## Patterns from Khmer Wikipedia
| For | Written like this | From the article |
|---|---|---|
| a tale | X គឺជារឿងព្រេងនិទានបុរាណមួយ | មរណមាតា |
| a verse tale on leaves | X គឺជារឿងសាស្ត្រាល្បែង ដែលចារលើសាស្ត្រាស្លឹករឹត | ពិកុលកុមារ |
| taken from the jatakas | ដកស្រង់ចេញពីបញ្ញាសជាតក | សព្វសិទ្ធិ |
| what it tells | រឿងនេះនិយាយអំពី ... | ក្រៃថោងក្រពើឆារ៉ាវ៉ាន់ |
| what it means | រឿងនេះឆ្លុះបញ្ចាំងពី ... | ចៅស្រទបចេក |
| once upon a time | កាលពីព្រេងនាយ មាន ... | រឿងមនុស្សពីរនាក់នៅផ្ទះជិតគ្នា |
| time passing | ថ្ងៃមួយ ... / លុះដល់ ... / ក្រោយមក ... | the same |
| a king | សោយរាជ្យនៅនគរ ... | តេមិយជាតក |
| a book of scripture | X គឺជាគម្ពីរ ... ស្ដីពី ... | ធម្មបទ |
| a festival | X គឺជាបុណ្យដ៏ធំមួយរបស់ខ្មែរ | បុណ្យភ្ជុំបិណ្ឌ |
| disguise | ក្លែងខ្លួនជា ... | ទេពធីតាយួរព្រះក្លិន |
| someone called X | ឈ្មោះ X; for royalty ព្រះនាម X | តេមិយជាតក |
