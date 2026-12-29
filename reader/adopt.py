"""python reader/adopt.py trained.pt models/best.pt   makes a trained sharp reader ready for use: the file also says that white writing is turned round, and carries the lines its word sense learns from"""
import sys
import torch
from check_sharp import lines
z = torch.load(sys.argv[1], map_location='cpu', weights_only=True); torch.save(dict(net=z['net'], vocab=z['vocab'], turn=True, text=lines()[3]), sys.argv[2]); print(sys.argv[2], len(z['vocab']), 'clusters')
