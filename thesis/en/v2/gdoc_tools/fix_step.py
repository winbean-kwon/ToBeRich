"""One step: fix the earliest layout problem in a Google Docs PDF export. usage: fix_step.py dir pdf out.docx"""
import re,sys,os,zipfile,json,subprocess,math
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; NS={'w':W}
d,pdf,out=sys.argv[1:4]
import shutil,tempfile; _src=d; d=tempfile.mkdtemp(); shutil.rmtree(d); shutil.copytree(_src,d)
LANG_=os.environ.get('DOCLANG','en')
HEIGHTS=json.load(open('/Users/seungbin/school/4-1/졸업프로젝트/thesis/en/v2/float_heights_%s.json'%LANG_))
CPL=28 if LANG_=='ko' else 45
PAGE_H=12740.0
SPILL=os.environ.get('SPILL')=='1'
norm=lambda s: re.sub(r'\s+','',s)
p=d+'/word/document.xml'; t=etree.parse(p); b=t.getroot().find('w:body',NS)
txt=lambda e: ''.join(e.itertext())
n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
pages=[norm(subprocess.run(['pdftotext','-f',str(i),'-l',str(i),pdf,'-'],capture_output=True,text=True).stdout) for i in range(1,n+1)]
# column gaps
x=subprocess.run(['pdftotext','-bbox',pdf,'-'],capture_output=True,text=True).stdout
gaps=[]
for pg in x.split('<page ')[1:]:
    Wd=float(re.search(r'width="([\d.]+)"',pg).group(1)); H=float(re.search(r'height="([\d.]+)"',pg).group(1))
    L=[];R=[]
    for m in re.finditer(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">',pg):
        x0,y0,x1,y1=map(float,m.groups())
        if y1>H-60 or y0<60: continue
        (L if x1<Wd/2+5 else R if x0>Wd/2-5 else []).append(y1)
    gaps.append((H-max(L) if L else 999, H-max(R) if R else 999))

ovl=[]
for pi,pgx in enumerate(x.split('<page ')[1:]):
    ws=[(float(a),float(b_),float(c),float(d_)) for a,b_,c,d_ in re.findall(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">',pgx)]
    bad=0
    for i in range(len(ws)):
        a=ws[i]
        for j in range(i+1,min(len(ws),i+400)):
            c=ws[j]
            if min(a[2],c[2])-max(a[0],c[0])>2 and min(a[3],c[3])-max(a[1],c[1])>3 and abs(a[1]-c[1])>1.5: bad+=1
    ovl.append(bad)
def near_page(f):
    """page of the box: where the paragraph before it ends (the box sits at the top of that page)"""
    k=f.getprevious()
    while k is not None and (k.tag!='{%s}p'%W or len(norm(txt(k)))<15): k=k.getprevious()
    if k is not None:
        s_=norm(txt(k))[-30:]
        hits=[i for i,pg_ in enumerate(pages) if s_ in pg_]
        if hits: return hits[0]
    return None

def isf(k): return k.tag=='{%s}tbl'%W and k.find('w:tblPr/w:tblpPr',NS) is not None
def caps(f):
    out=[]
    for para in f.iter('{%s}p'%W):
        s=norm(txt(para))
        if re.match(r'(Table|Figure|표|그림)[A-C0-9]+\.\d+\.',s): out.append(s)
    return out or [norm(txt(f))[:25]]
def key(c):
    m=re.match(r'(Table|Figure|표|그림)([A-C0-9]+)\.(\d+)\.',c)
    for k in HEIGHTS:
        if norm(k)[:14]==c[:14]: return k
    return None
def height(f):
    h=0
    for c in caps(f):
        if c.startswith('Figure') or c.startswith('그림'): h+=PAGE_H*0.5; continue
        k=key(c); h+=HEIGHTS.get(k,PAGE_H*0.4) if k else PAGE_H*0.4
    return h
def fpage(f):
    for c in caps(f):
        s=c[:14]
        for i,pg in enumerate(pages):
            if s in pg: return i
    return None
def ppage(k):
    s=norm(txt(k))[:30]
    if len(s)<12: return None
    for i,pg in enumerate(pages):
        if s in pg: return i
def endpage(k):
    s=norm(txt(k))[-30:]
    if len(s)<12: return None
    for i,pg in enumerate(pages):
        if s in pg: return i
def est(k):
    s=txt(k)
    if len(s)<90 and re.match(r'\s*(\d+(\.\d+)*|[A-C](\.\d+)+|Appendix [A-C]\.)\s*\S', s) and not s.rstrip().endswith('.'): return 30
    return math.ceil(max(len(s),1)/CPL)*11.3+5
def save():
    t.write(p,xml_declaration=True,encoding='UTF-8',standalone=True)
    if os.path.exists(out): os.remove(out)
    z=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
    for dp,dn,fn in os.walk(d):
        for q in fn: z.write(os.path.join(dp,q),os.path.relpath(os.path.join(dp,q),d))
    z.close()
floats=[k for k in b if isf(k)]
fp={}
for f in floats:
    n_=fpage(f)
    fp[f]=n_ if n_ is not None else near_page(f)
bypage={}
for f in floats:
    if fp[f] is not None: bypage.setdefault(fp[f],[]).append(f)
problems=[]
for pg,fs in bypage.items():
    if len(fs)>1: problems.append((pg,'overlap',fs))
for q in range(n-1):
    if gaps[q][1]>175 and gaps[q][0]<140 and q+1 in bypage:
        problems.append((q,'gap',bypage[q+1][0]))
problems.sort(key=lambda z:(z[0],z[1]!='overlap'))
if not problems:
    print('NO PROBLEMS'); sys.exit(0)
print('problems:',[(a+1,b_) for a,b_,c in problems])
done=False
for pg,kind,obj in problems:
    if kind=='overlap':
        a,c=obj[0],obj[1]
        print('  boxes:',caps(a)[0][:22],'|',caps(c)[0][:22])
        if height(a)+height(c)<=0.8*PAGE_H and len(caps(a))+len(caps(c))<=2:
            atc=a.find('w:tr/w:tc',NS); ctc=c.find('w:tr/w:tc',NS)
            etree.SubElement(atc,'{%s}p'%W)
            for y in list(ctc):
                if y.tag!='{%s}tcPr'%W: atc.append(y)
            b.remove(c); print('page %d: stacked two boxes'%(pg+1))
        else:
            kids=list(b); i=kids.index(c); tgt=None
            boxpages=set(bypage)
            for k in kids[i+1:]:
                if k.tag!='{%s}p'%W: continue
                q=ppage(k); e=endpage(k)
                if q is not None and q>pg and e is not None and e>pg: tgt=k; break
            while tgt.getnext() is not None and isf(tgt.getnext()): tgt=tgt.getnext()
            b.remove(c); tgt.addnext(c); print('page %d: moved %s after %s'%(pg+1,caps(c)[0][:20],norm(txt(tgt))[:30]))
        done=True; break
    f=obj; gap=gaps[pg][1]-95
    kids=list(b); i=kids.index(f); acc=0; last=None
    for k in kids[i+1:]:
        if isf(k) or k.tag!='{%s}p'%W: break
        h=est(k)
        if acc+h>gap:
            if SPILL and est(k)!=30 and txt(k).strip(): acc+=h; last=k   # let this paragraph run over the page break
            break
        acc+=h; last=k
    if last is not None and est(last)==30:
        prev=last.getprevious()
        last=prev if prev is not None and prev is not f else None
    while last is not None and last is not f and not txt(last).strip():
        last=last.getprevious()
    if last is None or last is f:
        print('page %d: gap %.0f cannot be filled (next paragraph longer)'%(pg+1,gap)); continue
    b.remove(f); last.addnext(f); print('page %d: gap %.0f, moved %s after %s (est %.0f)'%(pg+1,gap,caps(f)[0][:20],norm(txt(last))[:30],acc))
    done=True; break
if not done:
    print('NOTHING FIXABLE'); sys.exit(0)
save()
