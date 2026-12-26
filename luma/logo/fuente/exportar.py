import sys,os,shutil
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
from mono import eme,lazo,sello
piezas={'luma-principal':logo(),'luma-principal-descriptor':desc(logo(),118,.67,800),'luma-pequeno':logo(19,122),'luma-pequeno-descriptor':desc(logo(19,122),178,.86,790),'luma-monograma':eme(),'luma-monograma-pequeno':eme(20,74,915,190),'luma-trazo':lazo(),'luma-sello':sello(),'luma-estrella':estrella(0,0,100)}
O=sys.argv[1]; shutil.rmtree(O,ignore_errors=True); os.makedirs(O)
for n,p in piezas.items():
    x0,y0,x1,y1=p.bounds; v=f"{x0-10:.0f} {y0-10:.0f} {x1-x0+20:.0f} {y1-y0+20:.0f}"
    for t,c in (('olivo','#373E2F'),('crema','#F0E6D2'),('negro','#000000'),('blanco','#FFFFFF')):
        open(f'{O}/{n}-{t}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{v}" role="img" aria-label="LUMA"><path fill="{c}" d="{d(p)}"/></svg>\n')
