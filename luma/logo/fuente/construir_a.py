"""LUMA, direccion A definitiva: la U y la M son una sola linea.
Uso: python3 construir_a.py <carpeta con Playfair.ttf e Instrument.ttf> <salida>
Base: Playfair e Instrument Sans (licencia SIL OFL), modificadas."""
import sys, os, math, logging
logging.disable(50)
from construir import (Path, PathOp, op, P, move, union, cut, rect, svg, texto,
                       TransformPen, TTFont, instantiateVariableFont)

OLIVE, OAT, CLAY = '#30372F', '#F1EADF', '#B9785D'

def inst(src, name, **ax): return instantiateVariableFont(TTFont(os.path.join(src, name)), ax)

def gl(f, ch):
    gs = f.getGlyphSet(); r = Path()
    gs[f.getBestCmap()[ord(ch)]].draw(TransformPen(r.getPen(glyphSet=gs), (1, 0, 0, -1, 0, 0))); r.simplify(); return r

def asta(p, y, lado):
    xs = sorted(c.bounds[::2] for c in op(p, rect(-500, -y-1, 3000, -y+1), PathOp.INTERSECTION).contours)
    return xs[0] if lado == 'i' else xs[-1]

def wordmark(f, gLU, gMA):
    L, U, M, A = (gl(f, c) for c in 'LUMA')
    s0, s1 = asta(U, 458, 'd'); M = move(M, s1-asta(M, 300, 'i')[1])
    U = cut(U, rect(s0-150, -760, s1+150, -500))              # arriba manda el remate de la M
    dia = op(M, P(f"M{s1+6},-600L{s1+400},-600L{s1+400},20L{s1+230},20Z"), PathOp.INTERSECTION)
    M = union(cut(M, rect(s0-140, -300, s1+125, 20)), dia)    # la pata de la M se vuelve la curva de la U
    UM = union(U, M); UM = move(UM, L.bounds[2]+gLU-UM.bounds[0])
    A = move(A, UM.bounds[2]+gMA-A.bounds[0])
    base = rect(A.bounds[0]-90, -3, A.bounds[0]+130, 10)       # M y A comparten una base sin escalon
    return union(L, cut(UM, base), cut(A, base))

def con_descriptor(p, sans, size, ancho, gap):
    x0, _, x1, _ = p.bounds; s = "BREAKFAST LAB"
    n = texto(sans, s, size, 0).bounds; tr = ((x1-x0)*ancho-(n[2]-n[0]))/(len(s)-1)
    t = texto(sans, s, size, tr); b = t.bounds
    return union(p, move(t, (x0+x1)/2-(b[0]+b[2])/2, gap-b[1]))

def sello(serif, sans):
    L = gl(serif, 'L'); b = L.bounds; k = 1.0
    out = move(L, -(b[0]+b[2])/2*k-8, -(b[1]+b[3])/2*k, k)
    gs, cm = sans.getGlyphSet(), sans.getBestCmap(); R, size = 690, 118; e = size/sans['head'].unitsPerEm
    s = "BREAKFAST LAB  ·  HECHO AL MOMENTO  ·  "
    ws = [gs[cm[ord(c)]].width*e for c in s]; tr = (2*math.pi*R-sum(ws))/len(s); x = 0
    for c, w in zip(s, ws):
        a = (x+w/2)/R - math.pi*.5 - (sum(ws[:13])+tr*12)/2/R + math.pi/2; q = Path()
        co, si = math.cos(a), math.sin(a)
        gs[cm[ord(c)]].draw(TransformPen(q.getPen(glyphSet=gs), (e*co, e*si, e*si, -e*co, R*si-w/2*co, -R*co-w/2*si)))
        out = union(out, q); x += w+tr
    return out

if __name__ == '__main__':
    src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
    fino = inst(src, 'Playfair.ttf', opsz=48, wght=380, wdth=100)
    firme = inst(src, 'Playfair.ttf', opsz=13, wght=370, wdth=100)
    sans = inst(src, 'Instrument.ttf', wght=500, wdth=100)
    w, wp = wordmark(fino, -14, -34), wordmark(firme, 0, -34)
    L = gl(firme, 'L')
    piezas = {'luma-principal': w, 'luma-principal-descriptor': con_descriptor(w, sans, 124, .66, 150),
              'luma-pequeno': wp, 'luma-pequeno-descriptor': con_descriptor(wp, sans, 190, .86, 150),
              'luma-monograma': L, 'luma-sello': sello(inst(src, 'Playfair.ttf', opsz=30, wght=380, wdth=100), sans)}
    for n, p in piezas.items():
        for tono, c in (('olive', OLIVE), ('oat', OAT), ('negro', '#000000')):
            open(os.path.join(out, f'{n}-{tono}.svg'), 'w').write(svg(p, c))
