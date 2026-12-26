"""Dibuja los wordmarks de LUMA y exporta SVG de un solo trazo.
Uso: python3 construir.py <carpeta con Manrope.ttf> <carpeta de salida>
Requiere: fonttools, skia-pathops. Altura de mayuscula = 700 unidades."""
import sys, os, re
from pathops import Path, PathOp, op, LineCap, LineJoin
from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

H = 700

def P(d):
    p = Path(); parse_path(d, p.getPen(glyphSet=None)); return p

def move(p, dx, dy=0, s=1):
    q = Path(); p.draw(TransformPen(q.getPen(glyphSet=None), (s, 0, 0, s, dx, dy))); return q

def union(*ps):
    r = Path()
    for p in ps: r = op(r, p, PathOp.UNION)
    return r

def cut(a, b): return op(a, b, PathOp.DIFFERENCE)

def rect(x0, y0, x1, y1): return P(f"M{x0},{y0}L{x1},{y0}L{x1},{y1}L{x0},{y1}Z")

# ---------- A · Continua: serif editorial, U y M comparten un asta ----------
def serif(x0, x1, y, l, r, up, t=15, b=46):
    """Remate con curva. up=True: remate en la base."""
    s = -1 if up else 1
    return P(f"M{x0-l},{y}L{x1+r},{y}L{x1+r},{y+s*t}"
             f"C{x1+r*.45},{y+s*t} {x1},{y+s*(t+b*.35)} {x1},{y+s*(t+b)}"
             f"L{x0},{y+s*(t+b)}C{x0},{y+s*(t+b*.35)} {x0-l*.45},{y+s*t} {x0-l},{y+s*t}Z")

def continua():
    T, t = 90, 27
    L = union(rect(60, 0, 60+T, H), serif(60, 60+T, 0, 58, 58, False), serif(60, 60+T, H, 58, 0, True),
              P(f"M100,{H}L452,{H}L474,520L460,520C446,618 408,{H-24} 300,{H-24}L100,{H-24}Z"))
    x = 560                      # asta gruesa de la U
    s = x+430                    # asta compartida U/M
    U = union(rect(x, 0, x+T, 450), serif(x, x+T, 0, 58, 58, False),
              P(f"M{x},440C{x},620 {x+90},714 {x+225},714C{x+345},714 {s+4},620 {s+4},440"
                f"L{s+4},370C{s+4},570 {x+350},680 {x+248},680C{x+140},680 {x+T},600 {x+T},440Z"))
    e = s+560                    # asta derecha de la M
    v = s+278
    M = union(rect(s, 0, s+t, H), serif(s+t-8, s+t, H, 0, 56, True),
              P(f"M{s-60},0L{s+88},0L{v+32},560L{e+12},0L{e+T},0L{e+T},20L{e+18},50L{v+6},{H}L{v-8},{H}L{s+t-6},70C{s+6},28 {s-14},15 {s-60},15Z"),
              rect(e, 0, e+T, H), serif(e, e+T, H, 56, 56, True), serif(e+T-20, e+T, 0, 0, 56, False))
    a = e+T+92
    A = union(P(f"M{a+282},-14L{a+300},-14L{a+590},{H}L{a+488},{H}L{a+263},142L{a+70},{H}L{a+40},{H}Z"),
              rect(a+130, 468, a+440, 491),
              rect(a-18, H-15, a+138, H), rect(a+430, H-15, a+650, H))
    return union(L, U, M, A)

# ---------- B · Ritual: contraste suave, un mismo cuenco en U, M y A ----------
def asta(x, w, f=13, y0=0, y1=H):
    """Asta que se abre suavemente en los extremos, sin remates."""
    m = (y0+y1)/2
    return P(f"M{x-f},{y0}C{x},{y0+90} {x},{y0+170} {x},{m}C{x},{y1-170} {x},{y1-90} {x-f},{y1}"
             f"L{x+w+f},{y1}C{x+w},{y1-90} {x+w},{y1-170} {x+w},{m}C{x+w},{y0+170} {x+w},{y0+90} {x+w+f},{y0}Z")

def ritual():
    T, t = 92, 46
    L = union(asta(20, T), P(f"M40,{H}L418,{H}L430,{H-92}C400,{H-52} 350,{H-46} 270,{H-46}L40,{H-46}Z"))
    x = 515; r = x+500
    U = P(f"M{x-13},0C{x},90 {x},170 {x},300L{x},430C{x},610 {x+100},714 {x+252},714C{x+402},714 {r},610 {r},430"
          f"L{r},300C{r},170 {r},90 {r+11},0L{r-t-11},0C{r-t},90 {r-t},170 {r-t},300L{r-t},440"
          f"C{r-t},590 {x+375},664 {x+268},664C{x+155},664 {x+T},580 {x+T},430L{x+T},300C{x+T},170 {x+T},90 {x+T+13},0Z")
    m = r+140; e = m+600; c = (m+t+e)/2
    M = union(asta(m, t, 11), asta(e, T),
              P(f"M{m-11},0L{m+t+42},0C{m+t+70},250 {c-90},432 {c+6},432C{c+110},432 {e-22},270 {e-13},0L{e+40},0"
                f"L{e+30},120C{e-8},340 {c+125},482 {c-4},482C{c-140},482 {m+t+10},330 {m+t-6},110Z"))
    a = e+T+70
    A = P(f"M{a+246},0L{a+338},0C{a+400},230 {a+480},470 {a+584},{H}L{a+470},{H}C{a+400},520 {a+330},300 {a+276},112"
          f"C{a+228},310 {a+150},530 {a+66},{H}L{a},{H}C{a+100},480 {a+190},230 {a+246},0Z")
    bar = P(f"M{a+112},452C{a+180},540 {a+350},540 {a+420},452L{a+440},496C{a+350},588 {a+190},588 {a+118},492Z")
    return union(L, U, M, A, bar)

# ---------- C · Módulo: geométrica, todo nace del mismo arco ----------
def modulo():
    w = 84; W = 470; R = W/2; ri = R-w
    k = .5523
    def arco(x, W=W):
        R = W/2; ri = R-w
        o = P(f"M{x},{H}L{x},{R}C{x},{R-k*R} {x+R-k*R},0 {x+R},0C{x+R+k*R},0 {x+W},{R-k*R} {x+W},{R}L{x+W},{H}Z")
        i = P(f"M{x+w},{H+1}L{x+w},{R}C{x+w},{R-k*ri} {x+R-k*ri},{w} {x+R},{w}C{x+R+k*ri},{w} {x+W-w},{R-k*ri} {x+W-w},{R}L{x+W-w},{H+1}Z")
        return cut(o, i)
    def flip(p):
        q = Path(); p.draw(TransformPen(q.getPen(glyphSet=None), (1, 0, 0, -1, 0, H))); return q
    L = union(rect(0, 0, w, H), rect(0, H-w, 350, H))
    u = 450; U = flip(arco(u))
    m = u+W+110; W2 = 392
    M = union(arco(m, W2), arco(m+W2-w, W2))
    a = m+2*W2-w+110
    A = union(arco(a), rect(a+10, 430, a+W-10, 430+w-8))
    return union(L, U, M, A)

# ---------- salida ----------
def texto(font, s, size, track):
    gs, cm = font.getGlyphSet(), font.getBestCmap(); k = size/font['head'].unitsPerEm
    out, x = Path(), 0
    for ch in s:
        g = gs[cm[ord(ch)]]; q = Path()
        g.draw(TransformPen(q.getPen(glyphSet=gs), (k, 0, 0, -k, x, 0)))
        out = union(out, q); x += g.width*k + track
    return out

def d(p):
    s = SVGPathPen(None, ntos=lambda v: f"{v:.1f}".rstrip('0').rstrip('.')); p.draw(s); return s.getCommands()

def svg(p, color, pad=20):
    x0, y0, x1, y1 = p.bounds
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0-pad:.0f} {y0-pad:.0f} {x1-x0+2*pad:.0f} {y1-y0+2*pad:.0f}" '
            f'role="img" aria-label="LUMA"><path fill="{color}" d="{d(p)}"/></svg>\n')

def con_descriptor(p, font):
    x0, y0, x1, y1 = p.bounds; W = x1-x0
    size = 150; s = "BREAKFAST LAB"
    n = texto(font, s, size, 0).bounds; target = W*.72
    tr = (target-(n[2]-n[0]))/(len(s)-1)
    t = texto(font, s, size, tr); b = t.bounds
    return union(p, move(t, x0+(W-(b[2]-b[0]))/2-b[0], y1+130-b[1]))

if __name__ == '__main__':
    src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
    f = instantiateVariableFont(TTFont(os.path.join(src, 'Manrope.ttf')), {'wght': 500})
    for n, fn in (('a-continua', continua), ('b-ritual', ritual), ('c-modulo', modulo)):
        p = fn()
        for suf, q in (('', p), ('-descriptor', con_descriptor(p, f))):
            for tono, col in (('olive', '#30372F'), ('oat', '#F1EADF')):
                open(os.path.join(out, f'luma-{n}{suf}-{tono}.svg'), 'w').write(svg(q, col))
