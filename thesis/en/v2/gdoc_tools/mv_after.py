# usage: mv_after.py dir pdf out.docx "<caption start>" <page 1-based>: box goes after the first paragraph that starts and ends on/after that page
import re,subprocess,sys,os,zipfile,shutil,tempfile
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; NS={'w':W}
src,pdf,out,cap,page=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],int(sys.argv[5])-1
d=tempfile.mkdtemp(); shutil.rmtree(d); shutil.copytree(src,d)
norm=lambda s: re.sub(r'\s+','',s); txt=lambda e:''.join(e.itertext())
n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
pages=[norm(subprocess.run(['pdftotext','-f',str(i),'-l',str(i),pdf,'-'],capture_output=True,text=True).stdout) for i in range(1,n+1)]
pg=lambda s: next((i for i,p in enumerate(pages) if s in p),None)
isf=lambda k: k.tag=='{%s}tbl'%W and k.find('w:tblPr/w:tblpPr',NS) is not None
path=d+'/word/document.xml'; tree=etree.parse(path); b=tree.getroot().find('w:body',NS)
f=[k for k in b if isf(k) and norm(txt(k)).startswith(norm(cap))][0]
b.remove(f)
for k in b:
    if k.tag!='{%s}p'%W: continue
    t=norm(txt(k))
    if len(t)<15: continue
    a=pg(t[:30]); e=pg(t[-30:])
    if a is not None and e is not None and a>=page and e>=page:
        while k.getnext() is not None and isf(k.getnext()): k=k.getnext()
        k.addnext(f); print('after:',norm(txt(k))[:50],'(page',a+1,e+1,')'); break
tree.write(path,xml_declaration=True,encoding='UTF-8',standalone=True)
z=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
for dp,dn,fn in os.walk(d):
    for x in fn: z.write(os.path.join(dp,x),os.path.relpath(os.path.join(dp,x),d))
z.close()
