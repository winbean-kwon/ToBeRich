"""Choose where each wide table or figure goes in the ACM docx (writes wide_place_<lang>.json).

A wide block is set full width between two continuous section breaks. If it sits in the middle of a page, the text
above it is split into two short columns, which reads badly. This script renders the document (LibreOffice on the
server `tb`, Linux Libertine replaced by Arial as Word does when the font is missing) and moves each block, in order,
to the start of the page on which it was first placed, so the text above it fills the previous page.

usage: python3 layout_wide.py en|ko
"""
import json, os, subprocess, sys, tempfile, time
import pypdf

LANG = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = tempfile.mkdtemp()
PLACE_FILE = os.path.join(HERE, 'wide_place_%s.json' % LANG)
COLTOP = 680.0          # top of the first text line as LibreOffice reports it (points)
MID = 306.0             # page centre: a paragraph starting left of it is in the left column
LINE = 13.0


def render(place, only):
    pf = os.path.join(TMP, 'place.json')
    json.dump(place, open(pf, 'w'), ensure_ascii=False)
    docx, pdf, meta = (os.path.join(TMP, 'in.' + e) for e in ('docx', 'pdf', 'json'))
    env = dict(os.environ, BOOKMARKS='1', PLACE=pf, META=meta)
    if only is not None:
        env['ONLY_FIRST'] = str(only)
    subprocess.run([sys.executable, os.path.join(HERE, 'build_acm_docx.py'), docx, LANG], env=env, check=True, capture_output=True)
    for attempt in range(5):
        try:
            subprocess.run(['scp', '-q', docx, 'tb:lw/in.docx'], check=True)
            subprocess.run(['ssh', 'tb', 'wsl -e bash /mnt/c/Users/ksbda/lw/render.sh'], check=True, capture_output=True)
            subprocess.run(['scp', '-q', 'tb:lw/in.pdf', pdf], check=True)
            break
        except subprocess.CalledProcessError:
            if attempt == 4:
                raise
            time.sleep(10)
    r = pypdf.PdfReader(pdf)
    pos = {}
    for name, d in r.named_destinations.items():
        name = name.lstrip('/')
        if name[:1] in 'PW' and name[1:].isdigit():
            pos[name] = (r.get_destination_page_number(d), float(d.left), float(d.top))
    return pos, json.load(open(meta)), pdf


def flow(pos, place, meta):
    """Paragraphs and placed blocks in reading order: (page, kind, index, left, top)."""
    items = []
    for name, (pg, left, top) in pos.items():
        if name[0] == 'P':
            items.append((int(name[1:]), 1, name, pg, left, top))
        else:
            key = meta['order'][int(name[1:])]
            items.append((place.get(key, meta['src'][key]), 0, name, pg, left, top))
    items.sort()
    return items


HEIGHTS = json.load(open(os.path.join(HERE, 'float_heights_%s.json' % LANG)))
BOTTOM = 80.0           # bottom of the text area in points
PAGE_H = 12740.0        # text height in twips, the unit of HEIGHTS


def choose(key, place, pos, meta):
    """Index of the paragraph the block goes before: the first clean page start at or after the page on which it
    was written, within the block's chapter. A page start is clean when a paragraph or a block opens the page, or
    when moving the block above the paragraph across the page break leaves at most five lines blank at the foot of
    each column of the previous page."""
    s = meta['src'][key]
    items = flow(pos, place, meta)
    after = [it for it in items if it[1] == 1 and it[0] >= s]
    p0 = after[0][3] if after else items[-1][3]
    heads = [h for h in meta['head1'] if h <= s]
    chap = heads[-1] if heads else -1
    k = meta['order'].index(key)
    earlier = [place[x] for x in meta['order'][:k] if x in place]
    floor = max(earlier + [chap + 1])
    nxt = [h for h in meta['head1'] if h > s]
    ceil = nxt[0] if nxt else 10 ** 9
    fallback = None
    for p in range(p0, p0 + 3):
        on_p = [it for it in items if it[3] == p]
        if not on_p:
            break
        first = on_p[0]
        t, clean = None, False
        if first[1] == 0:                                   # blocks open the page: stack under them, at most two a page
            stacked = [x for x in meta['order'][:k] if place.get(x) == first[0]]
            t = first[0]
            clean = len(stacked) < 2 and sum(HEIGHTS.get(x, PAGE_H / 2) for x in stacked + [key]) <= 0.85 * PAGE_H
        elif first[5] >= COLTOP - LINE and first[4] < MID:  # a paragraph opens the page
            t, clean = first[0], True
        else:                                               # the page opens with the tail of a paragraph
            band = (COLTOP - first[5]) / 2 if first[4] < MID else 1e9
            prev = [it for it in items if it[1] == 1 and it[0] < first[0]]
            r = prev[-1] if prev else None
            if r and r[4] >= MID and (r[5] - BOTTOM) / 2 <= 5 * LINE:
                t, clean = r[0], True
            else:
                t = r[0] if r else first[0]
        if t is None or t < floor:
            continue
        if t >= ceil:
            break
        if fallback is None:
            fallback = t
        if clean:
            return t
    return fallback if fallback is not None else max(floor, s)


def main():
    place = {}
    pos, meta, _ = render(place, 0)
    for k, key in enumerate(meta['order']):
        pos, meta, _ = render(place, k)
        place[key] = choose(key, place, pos, meta)
        print('%-45s written before %3d -> placed before %3d' % (key[:45], meta['src'][key], place[key]), flush=True)
    json.dump(place, open(PLACE_FILE, 'w'), ensure_ascii=False, indent=1)
    pos, meta, pdf = render(place, None)
    report(pos, place, meta, pdf)


def report(pos, place, meta, pdf):
    for j, key in enumerate(meta['order']):
        pg, left, top = pos.get('W%d' % j, (None, 0, 0))
        print('%-45s page %s  %s' % (key[:45], pg + 1 if pg is not None else '?', 'top' if top >= COLTOP - 2 * LINE else 'y=%.0f' % top))
    print('pdf', pdf)


if __name__ == '__main__':
    main()
