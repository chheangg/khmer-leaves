# What did not help

Kept so that nobody has to try it twice, us included.

- **More training rounds on the reader's own readings.** 8.8%, 9.2% and 9.3% in turn. Their average, 8.7%, became the earlier reader.
- **Restarting at full learning speed.** Errors rose before they fell. A tenth of the speed kept the reader steady but taught it nothing new.
- **Averaging what several readers see.** They put the same letter at slightly different places, so the average smears. With the letters lined up first it does help the picture alone (7.4% to 6.9%), but almost nothing is left after word sense (6.86% to 6.78%), for three times the work.
- **A bigger reader.** Six layers and half as wide again: 7.4% with word sense, against 6.9% for the sharper one.
- **Letting the reader write any cluster it has the parts for.** 20,128 more clusters became possible. Used carefully, 6.85% became 6.80%; used freely, 7.27%.
- **Practice for clusters never seen.** The rare-cluster round helped a little with rare ones (212 missed became 207, of 520), but all 112 never-seen ones are still wrong.
- **Adding the typed Tipiṭaka to the word sense.** 8.16% against 8.07% with the leaves alone: scribes do not spell like the printed books.
- **A close-up second look.** A small network looks again at each doubtful letter, its signs, feet and vowels. 7.89% became 7.73% on lines not used to set it, with 41 lines better and 36 worse. Too small to trust, so it is off. The code is in `reader/closeup.py` and `reader/second.py`.
- **Corrections by an AI, on short pieces.** Claude corrected 25 pieces without seeing the typed text. Three changes helped, five did harm. With whole leaves and stricter rules it did help: see [results.md](results.md).
- **Teaching the word sense with the corrected leaves.** 6.73% against 6.72% on the 56 checking leaves; with catalogue titles 6.76%, with both 6.75%. The reader is unchanged.
- **Printed books as the answer key.** On Pali leaves the reader's sure clusters differ from the book 12% of the time, but on the exam only 4.5% of them are wrong. Much of the difference is the scribe's spelling, not the reader.
- **A second look at gaps.** The reader sometimes skips a letter that is plainly there (ប្ទា in ព្រះបាទ). Making it look harder wherever a gap holds ink gave 6.74% against 6.73% on the checking leaves: it invented as many letters as it found.
- **Letting the reader vote with itself.** Each line read again a little wider, narrower, bigger or smaller: 6.94% to 7.08%, against 6.73%. Moved by half a step instead: 6.67%, with 22 lines better and 17 worse. That may be chance, and reading takes three times as long.
- **One more training run, on a Mac.** 7,000 more steps from the present reader, about four and a half hours. Alone it gets 871 wrong instead of 856 on the checking leaves; averaged with the present reader, 848 (6.45% against 6.51%). That may be chance, so the reader is unchanged.
