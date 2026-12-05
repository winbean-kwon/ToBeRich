# -*- coding: utf-8 -*-
"""Technical check after the WaveCorr arm (not part of the verdict; added after an independent review noted that
checkpoint restoration was not logged). One unperturbed run per model, keeping stdout: was "Model restored."
printed, and how far are the weights from the weightsMatrix saved by the original run? No returns are read.
    ~/f4work/wavecorr/p37/bin/python replication/future_info_check_restore.py OUT_JSON"""
import csv, json, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import future_info_check as F

order = json.load(open(F.WC_ORDER))['listdir_order_all']
keep = shutil.rmtree
res = {}
for arm in ('wavecorr_orig', 'wavecorr_aligned'):
    for s in F.WC_SEEDS:
        F.shutil.rmtree = lambda *a, **k: None          # keep the run folder to read its stdout
        r = F.wc_run(arm, s, 'R0', None, order)
        F.shutil.rmtree = keep
        d = os.path.join(F.WC_TMP, '%s_%d_R0' % (arm, s))
        out = open(os.path.join(d, 'stdout.log')).read()
        rd = 'can_waveCorr_50stocks_seed%d_permutation1' % s
        saved = [x for x in csv.reader(open(os.path.join(F.WC_SRC[arm], 'results', rd, 'weightsMatrix_.csv'))) if x]
        sw = np.array([[float(v) for v in x[1:]] for x in saved])
        rec = {'rc': r['rc'], 'model_restored_printed': 'Model restored' in out,
               'model_missing_printed': 'does not exist' in out}
        if r['rc'] == 0 and sw.shape == r['w'].shape:
            dd = np.abs(sw - r['w']).max(axis=1)
            rec.update(max_abs_diff_vs_saved=float(dd.max()), mean_rowmax_diff_vs_saved=float(dd.mean()))
        res['%s_%d' % (arm, s)] = rec
        keep(d, ignore_errors=True)
        print(arm, s, rec, flush=True)
json.dump(res, open(sys.argv[1], 'w'), indent=1)
