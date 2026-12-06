# Builds v2 appendices C and D verbatim from THESIS_EN_DRAFT.md sections (text unchanged, headings renumbered).
import json, re
src = open('THESIS_EN_DRAFT.md', encoding='utf-8').read().split('\n')
secs, order, cur = {}, [], None
for ln in src:
    m = re.match(r'^(#{1,2}) (.*)', ln)
    if m:
        cur = m.group(2).strip(); order.append(cur); secs[cur] = []; continue
    if cur: secs[cur].append(ln)
def body(prefix):
    ks = [k for k in order if k.startswith(prefix)]; assert len(ks) == 1, (prefix, ks)
    return ks[0], '\n'.join(secs[ks[0]]).strip()
def title(k): return re.sub(r'^(Chapter )?[\d.]+\s*', '', k)
xref = {}
C = ["# Appendix B. Development and further checks of the author's system", '',
     "This appendix reports the development of the author's system (Chapter 3) and the checks that the conclusions do not depend on. The text is that of the full report; only section numbers are changed.", '']
plan_C = [('2.4 ', None), ('Chapter 3.', '3.'), ('Chapter 4.', '4.'), ('5.4 ', None), ('5.5 ', None), ('5.2 ', None), ('5.3 ', None), ('5.6 ', None), ('5.8 ', None), ('5.9 ', None), ('5.10 ', None)]
n = 0
for pre, chap in plan_C:
    n += 1; k, b = body(pre)
    C += ['## B.%d %s' % (n, title(k)), '', b, '']
    xref[k.split()[0] if not k.startswith('Chapter') else 'Chapter ' + chap.rstrip('.')] = 'Appendix B.%d' % n
    if chap:
        m = 0
        for kk in order:
            if re.match(r'^%s\d+ ' % re.escape(chap), kk):
                m += 1; _, bb = body(kk + '\n' if False else kk)
                C += ['### B.%d.%d %s' % (n, m, title(kk)), '', bb, '']
                xref[kk.split()[0]] = 'Appendix B.%d.%d' % (n, m)
D = ['# Appendix C. Details of the reproduction study', '',
     'Sections of the full report that the conclusions do not depend on. Text unchanged; only section numbers are changed.', '']
for i, pre in enumerate(['6.11 ', '6.15 ', '7.3 ', '7.7 ', '7.9 ', '7.10 ', '8.13 '], 1):
    k, b = body(pre); D += ['## C.%d %s' % (i, title(k)), '', b, '']; xref[k.split()[0]] = 'Appendix C.%d' % i
open('v2/appendix_B_author_system.md', 'w', encoding='utf-8').write('\n'.join(C))
open('v2/appendix_C_repro_details.md', 'w', encoding='utf-8').write('\n'.join(D))
json.dump(xref, open('v2/xref_moved.json', 'w'), indent=1)
print({f: len(open('v2/' + f).read().split()) for f in ('appendix_B_author_system.md', 'appendix_C_repro_details.md')})
