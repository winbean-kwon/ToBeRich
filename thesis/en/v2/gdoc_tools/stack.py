# stack.py dir out.docx "<capA start>" "<capB start>": move box B's cell content into box A (below), delete B
import re,sys,os,zipfile,shutil,tempfile
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; NS={'w':W}
src,out,ca,cb=sys.argv[1:5]
d=tempfile.mkdtemp(); shutil.rmtree(d); shutil.copytree(src,d)
norm=lambda s: re.sub(r'\s+','',s); txt=lambda e:''.join(e.itertext())
isf=lambda k: k.tag=='{%s}tbl'%W and k.find('w:tblPr/w:tblpPr',NS) is not None
path=d+'/word/document.xml'; tree=etree.parse(path); b=tree.getroot().find('w:body',NS)
A=[k for k in b if isf(k) and norm(txt(k)).startswith(norm(ca))][0]
B=[k for k in b if isf(k) and norm(txt(k)).startswith(norm(cb))][0]
atc=A.find('w:tr/w:tc',NS); btc=B.find('w:tr/w:tc',NS)
etree.SubElement(atc,'{%s}p'%W)
for y in list(btc):
    if y.tag!='{%s}tcPr'%W: atc.append(y)
b.remove(B)
tree.write(path,xml_declaration=True,encoding='UTF-8',standalone=True)
z=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
for dp,dn,fn in os.walk(d):
    for x in fn: z.write(os.path.join(dp,x),os.path.relpath(os.path.join(dp,x),d))
z.close(); print('stacked')
