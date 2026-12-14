# usage: move_to_page.py dir pdf out.docx "<float caption start>" <page 1-based>
import re, subprocess, sys, os, zipfile
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; NS={'w':W}
d,pdf,out,cap,page=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],int(sys.argv[5])-1
norm=lambda s: re.sub(r'\s+','',s)
n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
pages=[norm(subprocess.run(['pdftotext','-f',str(i),'-l',str(i),pdf,'-'],capture_output=True,text=True).stdout) for i in range(1,n+1)]
def pg(s):
    for i,p in enumerate(pages):
        if s in p: return i
path=os.path.join(d,'word/document.xml'); tree=etree.parse(path); b=tree.getroot().find('w:body',NS)
kids=list(b); txt=lambda e: ''.join(e.itertext())
f=[k for k in kids if k.tag=='{%s}tbl'%W and k.find('w:tblPr/w:tblpPr',NS) is not None and norm(txt(k)).startswith(norm(cap))][0]
b.remove(f); kids=list(b)
for k in kids:
    if k.tag!='{%s}p'%W: continue
    t=norm(txt(k))
    if len(t)<15: continue
    q=pg(t[:30])
    if q is not None and q>=page and (SKIP:=globals().get("SKIP",int(os.environ.get("SKIPN","0"))))>=0:
        if SKIP>0:
            globals()["SKIP"]=SKIP-1; continue
        k.addprevious(f); print('before:',t[:50],'(page',q+1,')'); break
tree.write(path,xml_declaration=True,encoding='UTF-8',standalone=True)
if os.path.exists(out): os.remove(out)
z=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
for dp,dn,fn in os.walk(d):
    for x in fn: z.write(os.path.join(dp,x),os.path.relpath(os.path.join(dp,x),d))
z.close()
