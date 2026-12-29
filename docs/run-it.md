# Run it yourself

You need the SleukRith photos and typed text from [its authors](https://github.com/donavaly/SleukRith-Set).

```
python -m venv .venv && .venv/bin/pip install torch==2.16.0 numpy==2.5.5 scipy==1.18.1 pillow==13.0.0 rapidfuzz==4.0.1
python reader/train.py data/sleukrith_full models/eyes.pt                         # finds letters
python reader/train_lines.py data/sleukrith_full models/eyes.pt models/lines.pt   # reads lines
modal run reader/cloud.py::main --runs "name:big=1,turn=1,..."                    # the sharp reader, on Modal; every setting is in reader/train_cloud.py
python reader/bdrc_labels.py make models/bdrc2.pkl                                # practice from leaves nobody typed, after reader/bdrc_read.py and reader/edges.py
python reader/rare.py models/big reader.pt data/tipitaka_km models/mix.pkl         # rare clusters, after reader/glyphs.py
python reader/adopt.py models/cloud/a_x_b.pt models/best.pt                       # makes a trained sharp reader ready for use
python reader/leaf.py models/eyes.pt models/best.pt photo.jpg                     # reads a photo, prints JSON
python reader/final.py data/sleukrith_full models/eyes.pt models/best.pt out.pkl val   # checking leaves; 'kept' is the exam
python reader/final.py score out.pkl
```

The photos, the typed SleukRith text and the trained models are not in this repository, because the sets they come from state no licence that lets us pass them on.
