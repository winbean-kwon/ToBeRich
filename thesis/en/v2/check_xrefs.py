"""List section, table and figure references in v2/THESIS_V2.md that have no target."""
import pathlib
import re

s = (pathlib.Path(__file__).parent / 'THESIS_V2.md').read_text()
heads = set()
for m in re.finditer(r'^#+ (?:Chapter |Appendix )?([A-C]?\.?\d*(?:\.\d+)*)[. ]', s, re.M):
    heads.add(m.group(1).rstrip('.'))
tables = set(re.findall(r'\*\*Table ([A-C0-9]+\.\d+)\.\*\*', s))
figs = set(re.findall(r'\*\*Figure ([A-C0-9]+\.\d+)\.\*\*', s))
bad = []
for kind, num in re.findall(r'(Sections?|Table|Figure|Appendix) ([A-C]?\.?\d+(?:\.\d+)*)', s):
    num = num.rstrip('.')
    if kind.startswith('Section') or kind == 'Appendix':
        ok = num in heads
    elif kind == 'Table':
        ok = num in tables
    else:
        ok = num in figs
    if not ok:
        bad.append(f'{kind} {num}')
for b in sorted(set(bad)):
    print('no target:', b, bad.count(b))
print('chapter refs:', sorted(set(re.findall(r'Chapters? \d', s))))
