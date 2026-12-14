import sys,glob,subprocess,os
from PIL import Image
pdf,tag=sys.argv[1:3]
for f in glob.glob(tag+'-*.png'): os.remove(f)
subprocess.run(['pdftoppm','-r','45','-png',pdf,tag])
fs=sorted(glob.glob(tag+'-*.png'))
for s in range(0,len(fs),8):
    ims=[Image.open(f) for f in fs[s:s+8]]
    w=ims[0].width;h=ims[0].height
    o=Image.new('RGB',(w*4,h*2),'white')
    for i,im in enumerate(ims): o.paste(im,((i%4)*w,(i//4)*h))
    o.save('%s_sheet%d.png'%(tag,s//8+1))
    print('%s_sheet%d.png pages %d-%d'%(tag,s//8+1,s+1,s+len(ims)))
