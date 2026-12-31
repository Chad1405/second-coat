"""Custom lettering: starts from a real font's letters, then bends, stacks or shapes them into a wordmark. Writes outlined SVG.

usage: uv run --with fonttools --with shapely python lettering.py <style> <font.ttf> "<words>" <out.svg>
           [--fill "#111111"] [--edge "#000000"] [--weight 700] [--amount 1.0] [--indent 0]

styles   slope   the word starts tall and drops away to the right (--amount: how steep; negative rises instead)
         stack   one row per word, letters jostling and overlapping (--edge adds a thick outline and drop; --indent shifts row 2 on,
                 in thousandths of the letter size, when a tall letter covers the row above)
         round   one row per word, letters stretched to fill a circle

For any other idea, import this file and write your own warp: warp(shape, lambda x, y: (new_x, new_y)). One idea from the product
beats a style from this list. place() nests a finished SVG inside another, for a lockup of lettering and character.
"""
import argparse, math, re
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from shapely import affinity as af
from shapely.geometry import Polygon
from shapely.ops import unary_union

def load(path, **axes):
    f = TTFont(path)
    if "fvar" in f:
        loc = {a.axisTag: a.defaultValue for a in f["fvar"].axes}; loc.update({k: v for k, v in axes.items() if k in loc})
        f = instantiateVariableFont(f, loc)
    return f

def glyph(f, ch, n=14):
    """One letter as a shapely shape, y down, 1000 units per em, baseline at 0."""
    gs = f.getGlyphSet(); name = f.getBestCmap()[ord(ch)]
    pen = DecomposingRecordingPen(gs); gs[name].draw(pen)
    k = 1000 / f["head"].unitsPerEm; rings, cur = [], []
    def seg(a, b, m=10): return [(a[0]+(b[0]-a[0])*i/m, a[1]+(b[1]-a[1])*i/m) for i in range(1, m+1)]
    for op, a in pen.value:
        if op == "moveTo": cur = [a[0]]
        elif op == "lineTo": cur += seg(cur[-1], a[0])
        elif op == "curveTo":
            p0, (p1, p2, p3) = cur[-1], a
            cur += [tuple((1-t)**3*p0[i]+3*(1-t)**2*t*p1[i]+3*(1-t)*t*t*p2[i]+t**3*p3[i] for i in (0, 1)) for t in (j/n for j in range(1, n+1))]
        elif op == "qCurveTo":
            pts = list(a)
            if pts[-1] is None:
                pts = pts[:-1]; s = ((pts[-1][0]+pts[0][0])/2, (pts[-1][1]+pts[0][1])/2); cur = [s]; pts.append(s)
            off, end = pts[:-1], pts[-1]
            for i, c in enumerate(off):
                e = end if i == len(off)-1 else ((c[0]+off[i+1][0])/2, (c[1]+off[i+1][1])/2)
                p0 = cur[-1]
                cur += [tuple((1-t)**2*p0[j]+2*(1-t)*t*c[j]+t*t*e[j] for j in (0, 1)) for t in (q/n for q in range(1, n+1))]
        elif op in ("closePath", "endPath"):
            if len(cur) > 2:
                cur += seg(cur[-1], cur[0]); rings.append(cur)
    if not rings: return Polygon(), f["hmtx"][name][0]*k
    # even-odd is wrong for overlapping parts, so add outer rings and cut the opposite winding
    area = lambda r: sum(r[i-1][0]*r[i][1]-r[i][0]*r[i-1][1] for i in range(len(r)))/2
    big = max(rings, key=lambda r: abs(area(r))); sign = area(big) > 0
    solid = unary_union([Polygon(r).buffer(0) for r in rings if (area(r) > 0) == sign])
    holes = [Polygon(r).buffer(0) for r in rings if (area(r) > 0) != sign]
    shape = solid.difference(unary_union(holes)) if holes else solid
    return af.scale(shape, k, -k, origin=(0, 0)), f["hmtx"][name][0]*k

def polys(g): return [g] if g.geom_type == "Polygon" else list(g.geoms)
def warp(g, fn):
    def ring(r): return [fn(x, y) for x, y in r.coords]
    return unary_union([Polygon(ring(p.exterior), [ring(i) for i in p.interiors]).buffer(0) for p in polys(g.segmentize(12))])
def soft(g, r): return g.buffer(-r).buffer(2*r).buffer(-r)      # round the corners a little
def path(g, tol=.35):
    g = g.simplify(tol); f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
    ring = lambda r: "M" + "L".join(f"{f(x)} {f(y)}" for x, y in list(r.coords)[:-1]) + "Z"
    return "".join(ring(p.exterior) + "".join(ring(i) for i in p.interiors) for p in polys(g))

def fit(gs, w):
    b = unary_union(gs).bounds; k = w/(b[2]-b[0])
    return [af.affine_transform(g, [k, 0, 0, k, -b[0]*k, -b[1]*k]) for g in gs]

def svg(file, layers, label):
    """layers: (shape, colour) pairs, back to front."""
    b = unary_union([g for g, _ in layers]).bounds
    body = "".join(f'<path fill="{c}" fill-rule="evenodd" d="{path(g)}"/>' for g, c in layers)
    with open(file, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{b[0]:.1f} {b[1]:.1f} {b[2]-b[0]:.1f} {b[3]-b[1]:.1f}" role="img" aria-label="{label}">{body}</svg>')
    print(f"{file}: {b[2]-b[0]:.0f} by {b[3]-b[1]:.0f}")

def place(file, x, y, h):
    """A finished SVG as a <g>, its top left at x, y and h tall, to nest in another SVG."""
    s = open(file, encoding="utf-8").read(); vx, vy, _, vh = map(float, re.search(r'viewBox="([^"]+)"', s)[1].split()); k = h/vh
    return f'<g transform="translate({x-vx*k:.1f} {y-vy*k:.1f}) scale({k:.4f})">{s[s.index(">")+1:s.rindex("</svg>")]}</g>'

def slope(f, words, amount=1.0):
    x, out = 0, []
    for ch in words:
        g, adv = glyph(f, ch); out.append(af.translate(g, x)); x += adv - 26
    W = x
    def tall(px): return max(.35, 1.42 + amount*.68*(2/(1+math.exp((min(max(px/W, 0), 1)-.44)*10.5)) - 1))      # tall, a smooth drop, then low
    xs = [0]                                                    # low letters get narrower too, so they keep their shape
    for i in range(int(W)+200): xs.append(xs[-1] + .66 + .24*tall(i))
    def fn(px, py):
        i = min(max(px, 0), W+150); a = int(i); return xs[a] + (i-a)*(xs[a+1]-xs[a]) + min(px, 0), py*tall(px)
    return fit([soft(unary_union([warp(g, fn) for g in out if not g.is_empty]), 5)], 1000)[0]

def stack(f, words, indent=0):
    """Returns the letters, each cut back from the one in front of it, and their joint silhouette."""
    rows, y = [], 0
    for r, word in enumerate(words.split()):
        x, k = (indent if r % 2 else 0), 1 + .14*(r % 2)
        for i, ch in enumerate(word):
            g, adv = glyph(f, ch); g = af.scale(g.buffer(9), k, k*1.08, origin=(0, 0))
            g = af.rotate(g, (-7, 4, -5, 6, -4, 5)[(i + 3*r) % 6], origin="centroid"); rows.append(af.translate(g, x, y + (0, -18, 12, -22, 4)[(i + 2*r) % 5])); x += adv*k - 6
        y += 765 if r == 0 else 820
    rows = fit(rows, 1000); cut = []
    for i, g in enumerate(rows):
        for h in rows[i+1:]: g = g.difference(h.buffer(9))
        cut.append(g)
    return unary_union(cut), unary_union(rows)

def rounded(f, words):
    rows = words.split(); n, R, half, gap = len(rows), 500, 474, 16; out = []
    if n < 2: raise SystemExit("round needs two or three words, one per row.")
    rim = lambda X: math.sqrt(max(R*R - .965*X*X, 0))
    line = lambda j, X: -R + 2*R*j/n + 34*math.sin(X/R*2.2)     # a lazy wave between rows
    for r, word in enumerate(rows):
        gs = [glyph(f, ch)[0] for ch in word]; ws = [(g.bounds[2]-g.bounds[0])**.5 for g in gs]
        ws[0] *= 1.1; ws[-1] *= 1.12                            # the rim squeezes the end letters, so give them more width
        # ponytail: with three rows the outer ones are short at the ends; pick short words there, or write a warp for it
        x, span = -half, 2*half - gap*(len(word)-1)
        for g, wt in zip(gs, ws):
            b = g.bounds; cw = span*wt/sum(ws)
            def fn(px, py, x=x, cw=cw, b=b):
                X = x + (px-b[0])/(b[2]-b[0])*cw
                top = -rim(X) if r == 0 else max(line(r, X)+9, -rim(X)); bot = rim(X) if r == n-1 else min(line(r+1, X)-9, rim(X))
                return X, top + (bot-top)*(py-b[1])/(b[3]-b[1])
            out.append(soft(warp(g, fn), 4)); x += cw + gap
    return unary_union(out)

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("style", choices=["slope", "stack", "round"]); p.add_argument("font"); p.add_argument("words"); p.add_argument("out")
    p.add_argument("--fill", default="#111111"); p.add_argument("--edge"); p.add_argument("--weight", type=float, default=700)
    p.add_argument("--amount", type=float, default=1.0); p.add_argument("--indent", type=float, default=0)
    a = p.parse_args(); f = load(a.font, wght=a.weight)
    missing = {c for c in a.words if c != " " and ord(c) not in f.getBestCmap()}
    if missing: raise SystemExit(f"The font has no letter for {' '.join(sorted(missing))}.")
    if a.style == "slope": layers = [(slope(f, a.words, a.amount), a.fill)]
    elif a.style == "round": layers = [(rounded(f, a.words), a.fill)]
    else:
        letters, whole = stack(f, a.words, a.indent); layers = [(letters, a.fill)]
        if a.edge:
            edge = unary_union([Polygon(q.exterior) for q in polys(whole.buffer(24))])
            layers.insert(0, (unary_union([af.translate(edge, i*1.5, i*2) for i in range(13)]), a.edge))
    svg(a.out, layers, a.words)

if __name__ == "__main__": main()
