import numpy as np, cv2, os, shutil, sys, warnings, logging
warnings.filterwarnings('ignore'); logging.disable(50)
from PIL import Image
S='ph/c/'; O='fotos/'; os.makedirs(O,exist_ok=True)
for n in 'torre chorizo espinaca verdes rojos poblana chipotle'.split():
    im=np.array(Image.open(S+n+'.png').convert('RGBA')); a=im[...,3]
    if n=='verdes':
        h=cv2.cvtColor(im[...,:3],cv2.COLOR_RGB2HSV).astype(float); g=(h[...,0]>32)&(h[...,0]<80)
        h[...,0]=np.where(g,h[...,0]*.55+16.5,h[...,0]); h[...,1]=np.where(g,h[...,1]*.8,h[...,1]); im[...,:3]=cv2.cvtColor(h.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2RGB)
    ys,xs=np.where(a>128); im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]
    Image.fromarray(im).save(O+n+'.png')
def duo(src,dst,dark,light,c=1.15):
    im=np.array(Image.open(src).convert('RGBA')).astype(float); l=(im[...,:3]@[.3,.59,.11])/255; l=((l-.5)*c+.5).clip(0,1)[...,None]
    d,k=[np.array([int(h[i:i+2],16) for i in (1,3,5)]) for h in (dark,light)]
    im[...,:3]=d*(1-l)+k*l; Image.fromarray(im.round().astype(np.uint8)).save(dst)
duo(O+'torre.png',O+'torre-verde.png','#2B3A22','#D3D8B0'); duo(O+'espinaca.png',O+'espinaca-trigo.png','#2A2417','#D2C8A2'); duo(O+'chipotle.png',O+'chipotle-verde.png','#2B3A22','#DDE1BE')
for n in 'totopos bolsa vasos kiosko rejilla'.split(): Image.open(f'ph/{n}.png').convert('RGB').save(O+n+'.jpg',quality=93)
# --- logos
from luma2 import *
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
f=instantiateVariableFont(TTFont('f2/Instrument.ttf'),{'wght':500,'wdth':100}); gs,cm=f.getGlyphSet(),f.getBestCmap(); um=f['head'].unitsPerEm
def txt(s,size,tr):
    r,x,k=Path(),0,size/um
    for ch in s:
        q=Path(); gs[cm[ord(ch)]].draw(TransformPen(q.getPen(glyphSet=gs),(k,0,0,-k,x,0))); r=union(r,q); x+=gs[cm[ord(ch)]].width*k+tr
    return r
def desc(p,size,w,y):
    b=p.bounds; s='BREAKFAST LAB'; n=txt(s,size,0).bounds; W=1863*w; t=txt(s,size,(W-(n[2]-n[0]))/12); c=t.bounds
    return union(p,move(t,984-(c[0]+c[2])/2,y-c[1]))
L=P("M53,138L212,138L212,146C180,149 161,168 161,215L161,633L275,633C342,633 385,592 408,516L416,516L399,643L53,643L53,636C85,633 102,614 102,570L102,215C102,168 85,149 53,146Z")
m=union(L,estrella(330,262,112))
piezas={'luma-principal':logo(),'luma-principal-descriptor':desc(logo(),118,.67,800),'luma-pequeno':logo(19,122),'luma-pequeno-descriptor':desc(logo(19,122),178,.86,790),'luma-monograma':m,'luma-estrella':estrella(0,0,100)}
O=sys.argv[1]; shutil.rmtree(O,ignore_errors=True); os.makedirs(O)
for n,p in piezas.items():
    x0,y0,x1,y1=p.bounds; v=f"{x0-10:.0f} {y0-10:.0f} {x1-x0+20:.0f} {y1-y0+20:.0f}"
    for t,c in (('olivo','#373E2F'),('crema','#F0E6D2'),('negro','#000000'),('blanco','#FFFFFF')):
        open(f'{O}/{n}-{t}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{v}" role="img" aria-label="LUMA"><path fill="{c}" d="{d(p)}"/></svg>\n')
