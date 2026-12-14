"""Choose the anchor paragraph of each wide table or figure in the ACM docx (writes float_place_<lang>.json).

Wide blocks are floating boxes pinned to the top of the page their anchor falls on, with text above and below only,
so the two text columns run on uninterrupted (left column to the bottom, then the right column). Two boxes on one
page would overlap, so the blocks are placed one at a time, in order: a block that lands on a page that already has a
box is stacked into that box when the two fit (at most two, at most 85% of the text height), otherwise it is
anchored at the first paragraph of the next page. Pages are taken from a LibreOffice rendering (server `tb`).

usage: python3 float_layout.py en|ko
"""
import json, os, sys
sys.argv += [] if len(sys.argv) > 1 else ['en']
import layout_wide as lw            # render() and the paths; layout_wide reads LANG from argv

LANG = lw.LANG
HERE = lw.HERE
PLACE_FILE = os.path.join(HERE, 'float_place_%s.json' % LANG)
HEIGHTS = lw.HEIGHTS
PAGE_H = lw.PAGE_H


def pages(pos, meta):
    """page of each float key, and page of each paragraph index"""
    fp, pp = {}, {}
    for name, (pg, left, top) in pos.items():
        if name[0] == 'W':
            fp[meta['order'][int(name[1:])]] = pg
        else:
            pp[int(name[1:])] = pg
    return fp, pp


def main():
    place = json.load(open(PLACE_FILE)) if os.environ.get('REPAIR_ONLY') else {}
    groups = {}                     # page -> list of keys stacked there
    pos, meta, _ = lw.render(place, 0)
    for k, key in enumerate([] if os.environ.get('REPAIR_ONLY') else meta['order']):
        pos, meta, _ = lw.render(place, k + 1)
        fp, pp = pages(pos, meta)
        a = place.get(key, meta['src'][key])
        p0 = fp.get(key, pp.get(min((i for i in pp if i >= a), default=max(pp))))
        p = p0
        while True:
            g = groups.get(p)
            if not g:
                if p != p0:    # moved to a later page: anchor at the first paragraph starting there
                    place[key] = min(i for i, q in pp.items() if q == p and i > meta['src'][key] - 1) \
                        if any(q == p for q in pp.values()) else meta['src'][key]
                else:
                    place[key] = place.get(key, meta['src'][key])
                groups[p] = [key]
                break
            h = sum(HEIGHTS.get(x, PAGE_H / 2) for x in g + [key])
            if len(g) < 2 and h <= 0.85 * PAGE_H:
                place[key] = place[g[0]]
                g.append(key)
                break
            p += 1
        print('%-45s written before %3d -> anchored before %3d (page %d)' % (key[:45], meta['src'][key], place[key], p + 1), flush=True)
    for it in range(10):            # repair: re-render, fix the first page that holds two separate boxes
        pos, meta, pdf = lw.render(place, None)
        fp, pp = pages(pos, meta)
        for key in meta['order']:
            fp.setdefault(key, pp.get(min((i for i in pp if i >= place[key]), default=max(pp))))
        conflict = None
        for key in meta['order']:
            others = sorted({place[x] for x in meta['order'] if fp[x] == fp[key]})
            if len(others) > 1:
                conflict = fp[key]
                break
        if conflict is None:
            break
        on = [x for x in meta['order'] if fp[x] == conflict]
        first_anchor = min(place[x] for x in on)
        head = [x for x in on if place[x] == first_anchor]
        rest = [x for x in on if place[x] != first_anchor]
        h = sum(HEIGHTS.get(x, PAGE_H / 2) for x in head + rest)
        if len(head) + len(rest) <= 2 and h <= 0.85 * PAGE_H:
            for x in rest:
                place[x] = first_anchor
            print('repair: page %d stack %s' % (conflict + 1, [x[:20] for x in rest]), flush=True)
        else:
            nxt = [i for i, q in pp.items() if q == conflict + 1]
            for x in rest:
                place[x] = max(min(nxt) if nxt else 0, place[x] + 1)
            print('repair: page %d move %s -> before %s' % (conflict + 1, [x[:20] for x in rest], min(nxt) if nxt else '?'), flush=True)
    json.dump(place, open(PLACE_FILE, 'w'), ensure_ascii=False, indent=1)
    seen = {}
    for key in meta['order']:
        fp.setdefault(key, pp.get(min((i for i in pp if i >= place[key]), default=max(pp))))
        seen.setdefault(fp[key], set()).add(place[key])
    for key in meta['order']:
        bad = len(seen[fp[key]]) > 1
        print('%-45s page %d%s' % (key[:45], fp[key] + 1, '  OVERLAP RISK: two boxes on this page' if bad else ''))
    print('pdf', pdf)


if __name__ == '__main__':
    main()
