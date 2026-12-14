import subprocess,re,sys
pdf=sys.argv[1]
x=subprocess.run(['pdftotext','-bbox',pdf,'-'],capture_output=True,text=True).stdout
pages=x.split('<page ')[1:]
for i,p in enumerate(pages):
    W=float(re.search(r'width="([\d.]+)"',p).group(1)); H=float(re.search(r'height="([\d.]+)"',p).group(1))
    L=[];R=[]
    for m in re.finditer(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<',p):
        x0,y0,x1,y1=map(float,m.groups()[:4])
        if y1>H-60 or y0<60: continue
        (L if x1<W/2+5 else R if x0>W/2-5 else []).append(y1)
    if L and R:
        gl,gr=H-max(L),H-max(R)
        if max(gl,gr)>95: print('page %d: bottom gap left %.0f right %.0f pt'%(i+1,gl,gr))
