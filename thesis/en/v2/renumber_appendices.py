"""Renumber cross-references in the v2 appendices from the old chapter layout.
Run from thesis/en: python3 v2/renumber_appendices.py (idempotent only on fresh build output)."""
import re, pathlib
base = pathlib.Path(__file__).parent
maps = {
 'appendix_B_author_system.md': {
   'Chapter': {'3':'Appendix B.2','4':'Appendix B.3','5':'Chapter 3','7':'Chapter 5','6':'Chapter 4'},
   'Section': {'5.1':'3.2','5.4':'B.4','5.5':'B.5','5.7':'3.5','5.8':'B.9','5.2':'B.6','5.3':'B.7','5.6':'B.8','7.1':'5.2','7.10':'C.6','7.8':'5.8'},
   'SectionPrefix': {'3':'B.2','4':'B.3'},
   'Table': {'3.1':'B.1','3.2':'B.2','4.1':'B.3','4.2':'B.4','5.2':'B.5','5.3':'B.6'},
 },
 'appendix_C_repro_details.md': {
   'Chapter': {'6':'Chapter 4','7':'Chapter 5','8':'Chapter 6'},
   'Section': {'6.5':'5.1.2','6.6':'5.1.1','6.7':'5.1.3','7.10':'C.6','7.6':'5.7','7.8':'5.8','7.3':'C.3','7.5':'5.6','7.2':'5.3','7.1':'5.2','6.2.3':'4.2.3','6.12':'4.5','6.13':'4.5','8.4':'6.3'},
   'SectionPrefix': {},
   'Table': {'6.1':'4.2','6.2':'4.3','7.1':'5.1','7.2':'5.2','7.3':'5.3'},
 },
}
for fn, m in maps.items():
    p = base/fn; s = p.read_text(); log=[]
    title, rest = s.split('\n', 1)
    s = title + '\n' + rest.replace('Appendix B', '\x00APPA\x00')  # old benchmark appendix -> A (title kept)
    def chap(mo):
        n=mo.group(1); r=m['Chapter'].get(n); log.append(('Chapter '+n, r)); return r or mo.group(0)
    s = re.sub(r'Chapter (\d)\b', chap, s)
    def sec(mo):
        word, n = mo.group(1), mo.group(2)
        if n in m['Section']: r=m['Section'][n]
        else:
            top=n.split('.')[0]
            r = m['SectionPrefix'][top]+n[len(top):] if top in m['SectionPrefix'] else None
        log.append((word+' '+n, r)); return f'{word} {r}' if r else mo.group(0)
    s = re.sub(r'(Sections?) (\d\.\d+(?:\.\d+)?)', sec, s)
    def tab(mo):
        n=mo.group(1); r=m['Table'].get(n); log.append(('Table '+n, r)); return f'Table {r}' if r else mo.group(0)
    s = re.sub(r'Table (\d\.\d+)', tab, s)
    s = s.replace('\x00APPA\x00','Appendix A')
    p.write_text(s)
    print(fn); [print('  ',a,'->',b) for a,b in sorted(set(log), key=str)]
