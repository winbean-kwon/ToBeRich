"""transplant.py src_dir dst_docx out_docx: put each floating box of dst after the same paragraph it follows in src"""
import sys,re,os,zipfile,shutil,tempfile
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; NS={'w':W}
src,dst,out=sys.argv[1:4]
norm=lambda s: re.sub(r'\s+','',s); txt=lambda e:''.join(e.itertext())
isf=lambda k: k.tag=='{%s}tbl'%W and k.find('w:tblPr/w:tblpPr',NS) is not None
def capkey(f):
    c=[norm(txt(p))[:14] for p in f.iter('{%s}p'%W) if re.match(r'(Table|Figure)[A-C0-9]+\.\d+\.',norm(txt(p)))]
    return '|'.join(c) or norm(txt(f))[:25]
sb=etree.parse(src+'/word/document.xml').getroot().find('w:body',NS)
plan=[]  # (box key, anchor paragraph text)
for k in sb:
    if isf(k):
        a=k.getprevious()
        while a is not None and (isf(a) or len(norm(txt(a)))<1): a=a.getprevious()
        plan.append((capkey(k),norm(txt(a))))
d=tempfile.mkdtemp(); shutil.rmtree(d); os.makedirs(d); zipfile.ZipFile(dst).extractall(d)
t=etree.parse(d+'/word/document.xml'); b=t.getroot().find('w:body',NS)
boxes={capkey(k):k for k in b if isf(k)}
print('src boxes',len(plan),'dst boxes',len(boxes))
miss=[k for k,_ in plan if k not in boxes]; extra=[k for k in boxes if k not in dict(plan)]
print('missing',miss,'extra',extra)
for k in boxes.values(): b.remove(k)
paras=[p for p in b if p.tag=='{%s}p'%W]
last={}
for key,anc in plan:
    f=boxes.pop(key)
    hits=[p for p in paras if norm(txt(p))==anc]
    if len(hits)!=1: print('anchor hits',len(hits),key,anc[:40])
    p=hits[0]
    while p.getnext() is not None and isf(p.getnext()): p=p.getnext()
    p.addnext(f)
t.write(d+'/word/document.xml',xml_declaration=True,encoding='UTF-8',standalone=True)
z=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
for dp,dn,fn in os.walk(d):
    for q in fn: z.write(os.path.join(dp,q),os.path.relpath(os.path.join(dp,q),d))
z.close(); print('ok')
