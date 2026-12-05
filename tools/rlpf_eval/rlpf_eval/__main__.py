"""Command line.

    python3 -m rlpf_eval score MANIFEST.json [--out REPORT.json]
    python3 -m rlpf_eval alignment DIR [--date-col N]      # date-alignment check of raw CSV files, in name order
    python3 -m rlpf_eval selftest

Manifest (paths relative to the manifest):
    {"prices": "prices.csv",            # date column + one close column per asset
     "cost": 0.001, "label": "decision",
     "windows": [{"name": "W1", "start": "2018-07-02", "end": "2019-06-28",
                  "runs": ["w1_seed0.csv", "..."]}]}   # date column + one weight column per asset
"""
import argparse
import json
import os
import sys

import pandas as pd

from . import PROTOCOL, __version__
from .checks import check_alignment
from .score import score


def _read(p):
    f = pd.read_csv(p)
    f = f.set_index(f.columns[0])
    f.index = [str(i)[:10] for i in f.index]
    return f


def main(argv=None):
    ap = argparse.ArgumentParser(prog="rlpf_eval")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score"); s.add_argument("manifest"); s.add_argument("--out")
    a = sub.add_parser("alignment"); a.add_argument("dir"); a.add_argument("--date-col", type=int, default=0)
    sub.add_parser("selftest")
    args = ap.parse_args(argv)
    if args.cmd == "selftest":
        from .selftest import run
        run(); return
    if args.cmd == "alignment":
        files = {}
        for n in sorted(os.listdir(args.dir)):
            if n.endswith(".csv"):
                f = pd.read_csv(os.path.join(args.dir, n))
                files[n] = f.rename(columns={f.columns[args.date_col]: "date"})
        bad = check_alignment(files)
        print(json.dumps({"n_files": len(files), "flagged": bad, "passed": not bad}, indent=1))
        sys.exit(0 if not bad else 1)
    m = json.load(open(args.manifest)); base = os.path.dirname(os.path.abspath(args.manifest))
    prices = _read(os.path.join(base, m["prices"])).sort_index()
    wins = [dict(w, runs=[_read(os.path.join(base, r)) for r in w["runs"]]) for w in m["windows"]]
    rep = score(prices, wins, c=m.get("cost", 0.001), label=m.get("label", "decision"))
    rep.update(version=__version__, protocol=PROTOCOL,
               validity_checks=m.get("validity_checks", {"date_alignment": "not tested",
                                                         "future_information": "not tested",
                                                         "scorer_cost": "not tested"}))
    txt = json.dumps(rep, indent=1)
    if args.out:
        open(args.out, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
