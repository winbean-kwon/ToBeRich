# narrow_move.py dir out.docx "<caption start>" : move caption+table(+note) of a narrow (non-floating) table after the next text paragraph; drop repeat-header rows everywhere
import re,sys,os,zipfile,shutil,tempfile
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; NS={'w':W}
src,out=sys.argv[1:3]; caps=sys.argv[3:]
d=tempfile.mkdtemp(); shutil.rmtree(d); shutil.copytree(src,d)
txt=lambda e:''.join(e.itertext())
path=d+'/word/document.xml'; tree=etree.parse(path); b=tree.getroot().find('w:body',NS)
for h in b.iter('{%s}tblHeader'%W): h.getparent().remove(h)
for cap in caps:
    ks=list(b); i=[j for j,k in enumerate(ks) if k.tag=='{%s}p'%W and txt(k).startswith(cap)][0]
    blk=[ks[i],ks[i+1]]
    if ks[i+2].tag=='{%s}p'%W and txt(ks[i+2]).strip()[:1] in 'ᵃ*†': blk.append(ks[i+2])
    j=i+len(blk)
    while not txt(ks[j]).strip(): j+=1
    tgt=ks[j]
    for e in blk: b.remove(e)
    for e in reversed(blk): tgt.addnext(e)
    print(cap,'-> after',txt(tgt)[:50])
tree.write(path,xml_declaration=True,encoding='UTF-8',standalone=True)
z=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
for dp,dn,fn in os.walk(d):
    for x in fn: z.write(os.path.join(dp,x),os.path.relpath(os.path.join(dp,x),d))
z.close()
