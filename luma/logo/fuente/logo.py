"""LUMA: redibujo vectorial del logotipo aprobado (trazos con ancho variable).
Coordenadas: altura de mayuscula de y=138 a y=642."""
import numpy as np, sys
from scipy.interpolate import CubicSpline, PchipInterpolator
from pathops import Path, PathOp, op
from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

def P(d): p=Path(); parse_path(d,p.getPen(glyphSet=None)); return p
def move(p,dx=0,dy=0,s=1): q=Path(); p.draw(TransformPen(q.getPen(glyphSet=None),(s,0,0,s,dx,dy))); return q
def union(*ps):
    r=Path()
    for p in ps: r=op(r,p,PathOp.UNION)
    return r
def cut(a,b): return op(a,b,PathOp.DIFFERENCE)
def d(p): s=SVGPathPen(None,ntos=lambda v:f"{v:.1f}".rstrip('0').rstrip('.')); p.draw(s); return s.getCommands()

def trazo(b, ws, n=5, grow=0, minw=0, dy=0):
    """b: [p0, (c1,c2,p), ...] cadena de Bezier suave. ws: {parametro: ancho}."""
    segs=[]; p=np.array(b[0],float)
    for c1,c2,q in b[1:]: segs.append(np.array([p,c1,c2,q],float)); p=np.array(q,float)
    N=len(segs)
    T=np.linspace(0,N,N*200+1); pt=lambda t:(lambda i,u:(1-u)**3*segs[i][0]+3*(1-u)**2*u*segs[i][1]+3*(1-u)*u*u*segs[i][2]+u**3*segs[i][3])(min(int(t),N-1),t-min(int(t),N-1))
    Q=np.array([pt(t) for t in T]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; arc=lambda t:np.interp(t,T,L)
    WW=PchipInterpolator([arc(t) for t in ws],[max(w,minw)+grow for w in ws.values()]); W=lambda t:WW(arc(t))
    def ev(t):
        i=min(int(t),N-1); u=t-i; a=segs[i]
        c=(1-u)**3*a[0]+3*(1-u)**2*u*a[1]+3*(1-u)*u*u*a[2]+u**3*a[3]
        v=3*(1-u)**2*(a[1]-a[0])+6*(1-u)*u*(a[2]-a[1])+3*u*u*(a[3]-a[2]); return c,v/np.hypot(*v)
    def borde(t,s): c,v=ev(t); return c+s*W(t)/2*np.array([-v[1],v[0]])+[0,dy]
    e=1e-4
    def lado(s,ts):
        o=[]
        for a,z in zip(ts,ts[1:]):
            h=(z-a); g=1 if h>0 else -1
            A,Z=borde(a,s),borde(z,s); da=(borde(a+g*2*e,s)-borde(a+g*e,s))/(g*e); dz=(borde(z-g*e,s)-borde(z-g*2*e,s))/(g*e)
            c1,c2=A+da*h/3,Z-dz*h/3; o.append(f"C{c1[0]:.3f},{c1[1]:.3f} {c2[0]:.3f},{c2[1]:.3f} {Z[0]:.3f},{Z[1]:.3f}")
        return ''.join(o)
    t=np.linspace(0,N,N*n+1); a=borde(0,1); z=borde(N,-1)
    return P(f"M{a[0]:.3f},{a[1]:.3f}"+lado(1,t)+f"L{z[0]:.3f},{z[1]:.3f}"+lado(-1,t[::-1])+"Z")

def logo(minw=0, r=93, est=True):
    L=P("M53,138L212,138L212,146C180,149 161,168 161,215L161,633L275,633C342,633 385,592 408,516L416,516L399,643L53,643L53,636C85,633 102,614 102,570L102,215C102,168 85,149 53,146Z")
    Us=P("M426,138L583,138L583,146C551,149 533,168 533,215L533,331L474,331L474,215C474,168 457,149 426,146Z")
    S1=trazo([(503.5,330),((503.5,520),(578,629),(684,629)),((800,629),(870,530),(930,400)),((991,268),(1055,139),(1140,139)),((1207,139),(1235,250),(1235,372)),
              ((1235,540),(1198,638),(1150,638)),((1122,638),(1109,610),(1109,574)),((1109,440),(1345,139),(1466,139)),((1497,139),(1513,155),(1513,180)),
              ((1513,222),(1478,264),(1440,320)),((1398,382),(1358,440),(1358,508)),((1358,590),(1400,637),(1462,637)),((1475,637),(1488,637),(1500,637))],
             {0:59,1:42,2:60,3:17,4:10,5:11,6:35,6.5:58,7:16,8:12,9:42,10:55,11:12,12:12},minw=minw)
    sw=[(1455,637),((1425,637),(1403,608),(1403,570)),((1403,490),(1455,454),(1535,452)),((1620,450),(1705,440),(1785,415)),((1856,393),(1887,345),(1885,279))]
    sa={0:9,1:9,2:10,3:38,3.35:42,4:6}
    S2=trazo(sw,sa,minw=minw); h=max(9.5,minw)*1.06; x=lambda y:1677-(y-132)*.3636
    AL=P(f"M1677,132L{1677+h},132L{x(480)+h},480C{x(525)+h},525 1529,566 1529,592C1529,618 1545,633 1577,636L1577,643L1462,643L1462,632C1492,632 1508,597 {x(552)},552Z")
    AR=P(f"M1677,132L1690,132L1850,560C1866,603 1884,632 1916,636L1916,643L1757,643L1757,636C1798,633 1801,596 1790,566L{x(208)+h},208Z")
    halo=op(trazo(sw,sa,minw=minw,grow=5,dy=-11),P("M1690,300L1900,300L1900,500L1690,500Z"),PathOp.INTERSECTION)
    p=union(L,Us,S1,AL,cut(AR,halo),S2)
    if est: p=union(p,estrella(812,131,r))
    return p
def estrella(x,y,r):
    a,b=.045*r,.27*r
    return P(f"M{x},{y-r}C{x+a},{y-b} {x+b},{y-a} {x+r},{y}C{x+b},{y+a} {x+a},{y+b} {x},{y+r}C{x-a},{y+b} {x-b},{y+a} {x-r},{y}C{x-b},{y-a} {x-a},{y-b} {x},{y-r}Z")
if __name__=='__main__':
    p=logo(); open('l2.html','w').write(f'<body style="margin:0;background:#F0E6D2"><svg width=1980 height=690 viewBox="0 0 1980 690"><path d="{d(p)}" fill="#373E2F"/></svg><svg width=1980 height=690 viewBox="0 0 1980 690"><image href="lg.png" width=1980 height=690 opacity=.6 /><path d="{d(p)}" fill="none" stroke="red" stroke-width=2 /></svg><div style="display:flex;gap:60px;align-items:center;padding:20px">'+''.join(f'<svg width={w} viewBox="40 25 1890 640"><path d="{d(q)}" fill="#373E2F"/></svg>' for w,q in ((300,p),(120,p),(120,logo(18,115)),(64,logo(24,130)),(600,p)))+'</div>')
