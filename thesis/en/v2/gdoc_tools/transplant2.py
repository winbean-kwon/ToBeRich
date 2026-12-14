"""transplant2.py src_dir dst_docx out_docx: like transplant.py, keyed by first caption; fuzzy anchor fallback; boxes unknown to src stay put; drops tblHeader"""
import sys,re,os,zipfile,shutil,tempfile,difflib
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; NS={'w':W}
src,dst,out=sys.argv[1:4]
norm=lambda s: re.sub(r'\s+','',s); txt=lambda e:''.join(e.itertext())
isf=lambda k: k.tag=='{%s}tbl'%W and k.find('w:tblPr/w:tblpPr',NS) is not None
def capkey(f):
    c=[norm(txt(p))[:14] for p in f.iter('{%s}p'%W) if re.match(r'(Table|Figure|표|그림)[A-C0-9]+\.\d+',norm(txt(p)))]
    return c[0] if c else '?'+norm(txt(f))[:5]
def anc(k):
    a=k.getprevious()
    while a is not None and (isf(a) or len(norm(txt(a)))<1): a=a.getprevious()
    return norm(txt(a))
sb=etree.parse(src+'/word/document.xml').getroot().find('w:body',NS)
plan=[(capkey(k),anc(k)) for k in sb if isf(k)]
d=tempfile.mkdtemp(); shutil.rmtree(d); os.makedirs(d); zipfile.ZipFile(dst).extractall(d)
t=etree.parse(d+'/word/document.xml'); b=t.getroot().find('w:body',NS)
for h in list(b.iter('{%s}tblHeader'%W)): h.getparent().remove(h)
boxes={capkey(k):k for k in b if isf(k)}
paras=[p for p in b if p.tag=='{%s}p'%W]; pt=[norm(txt(p)) for p in paras]
for key,a in plan:
    if key not in boxes: print('src-only',key); continue
    f=boxes.pop(key)
    hits=[p for p,x in zip(paras,pt) if x==a]
    if len(hits)!=1:
        r=[(difflib.SequenceMatcher(None,a[:200],x[:200]).ratio(),i) for i,x in enumerate(pt) if x]
        s,i=max(r); print('fuzzy %.2f'%s,key,a[:30],'->',pt[i][:30])
        if s<0.6: print('  keep default'); continue
        hits=[paras[i]]
    b.remove(f); p=hits[0]
    while p.getnext() is not None and isf(p.getnext()): p=p.getnext()
    p.addnext(f)
print('left in place',list(boxes))
t.write(d+'/word/document.xml',xml_declaration=True,encoding='UTF-8',standalone=True)
z=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
for dp,dn,fn in os.walk(d):
    for q in fn: z.write(os.path.join(dp,q),os.path.relpath(os.path.join(dp,q),d))
z.close(); print('ok')
