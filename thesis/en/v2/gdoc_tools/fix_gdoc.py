"""Fix overlapping top-of-page floating tables in a Google-Docs-exported docx.

usage: python3 fix_gdoc.py in_dir(unzipped docx) render.pdf out.docx
For every page of the Google Docs rendering that holds two floats, the later float is moved to just before the
first body paragraph that starts on the next page (so it becomes the top box of that page).
"""
import re, subprocess, sys, zipfile, os
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
src, pdf, out = sys.argv[1:4]
doc_path = os.path.join(src, 'word/document.xml')
tree = etree.parse(doc_path)
body = tree.getroot().find('w:body', NS)


def text(el):
    return ''.join(el.itertext())


def norm(s):
    return re.sub(r'\s+', '', s)


pages = []
n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
for i in range(1, n + 1):
    pages.append(norm(subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), pdf, '-'], capture_output=True, text=True).stdout))


def is_float(el):
    return el.tag == '{%s}tbl' % W and el.find('w:tblPr/w:tblpPr', NS) is not None


def caption(el):
    for para in el.iter('{%s}p' % W):
        t = norm(text(para))
        if re.match(r'(Table|Figure|표|그림)[A-C0-9]+\.\d+\.', t):
            return t[:14]
    return norm(text(el))[:25]


def page_of(snippet, start=0):
    s = norm(snippet)
    for i in range(start, len(pages)):
        if s and s in pages[i]:
            return i
    return None


kids = list(body)
floats = [k for k in kids if is_float(k)]
fpage = {}
for f in floats:
    fpage[f] = page_of(caption(f))
by_page = {}
for f in floats:
    by_page.setdefault(fpage[f], []).append(f)
moved = 0
for p, fs in sorted((k, v) for k, v in by_page.items() if k is not None):
    if len(fs) < 2:
        continue
    for f in fs[1:]:
        # first body paragraph after f whose opening text is on a page > p
        kids = list(body)
        i = kids.index(f)
        target = None
        for k in kids[i + 1:]:
            if k.tag != '{%s}p' % W:
                continue
            t = norm(text(k))
            if len(t) < 12:
                continue
            q = page_of(t[:30], p)
            if q is not None and q > p:
                target = k
                break
        if target is None:
            print('no target for', caption(f))
            continue
        body.remove(f)
        target.addprevious(f)
        moved += 1
        print('page %d: moved %s before "%s"' % (p + 1, caption(f), norm(text(target))[:40]))
tree.write(doc_path, xml_declaration=True, encoding='UTF-8', standalone=True)
if os.path.exists(out):
    os.remove(out)
z = zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED)
for dp, dn, fn in os.walk(src):
    for f in fn:
        full = os.path.join(dp, f)
        z.write(full, os.path.relpath(full, src))
z.close()
print('moved', moved)
