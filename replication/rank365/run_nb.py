# -*- coding: utf-8 -*-
"""Rank 365: run the code cells of QFPIS-1.ipynb in order in one process (train then test), seed 0, CPU.
Repo files are not modified; `.cuda()` calls are removed in memory (prereg R1).

    cd <repo root> && python <this file> [QFPIS-1.ipynb] [--pilot-episodes N]
"""
import json
import os
import random
import re
import sys

sys.path.insert(0, os.getcwd())          # a notebook kernel has the working directory on sys.path

import numpy as np
import torch

nb = 'QFPIS-1.ipynb'
pilot = None
args = sys.argv[1:]
if '--pilot-episodes' in args:
    i = args.index('--pilot-episodes'); pilot = int(args[i + 1]); del args[i:i + 2]
if args:
    nb = args[0]

random.seed(0); np.random.seed(0); torch.manual_seed(0)
cells = [''.join(c['source']) for c in json.load(open(nb))['cells'] if c['cell_type'] == 'code']
src = '\n\n'.join(cells)
src = src.replace('.cuda()', '')
if pilot is not None:                                     # timing pilot only (throwaway run)
    assert src.count('for i in range(100):') == 1
    src = src.replace('for i in range(100):', 'for i in range(%d):' % pilot)
    src = src[:src.index('# Testing')]                     # stop before the test cell
src = re.sub(r'(?m)^%.*$', '', src)                         # drop notebook magics if any
exec(compile(src, nb, 'exec'), {'__name__': '__main__'})
