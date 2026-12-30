"""yd0..2=駅前の歩道橋(湯悠デッキ)と階段・エレベーター塔。data/yudeck.json の平面から造形 (x=デッキの向き y=左 z=標高)。ガラス板は build_geometry 側"""
from parts_lib import *
from parts_bridge import beam
import json, pathlib
Y = json.load(open(pathlib.Path(__file__).resolve().parent.parent/"data/yudeck.json"))
BRN, LOUV, WOOD, TILE, ROOF, STEEL = "#3a2a22", "#4d3325", "#6b4630", "#8f8a80", "#dfe6e4", "#a9adaf"
def flight(p, f, hi, roofz=2.62):
    a, b, w, z0, z1, rf = f; a, b = Vector(a), Vector(b); L = (b-a).length; d = (b-a)/L; n = Vector((-d.y, d.x)); N = max(4, round((z1-z0)/.165)); r, t = (z1-z0)/N, L/N; V = lambda s, o, z: (a.x+d.x*s+n.x*o, a.y+d.y*s+n.y*o, z); h = w/2; Z = lambda s: z0+(z1-z0)*s/L
    for i in range(N):
        s, z = i*t, z0+(i+1)*r; p.quad([V(s, h, z-r), V(s, -h, z-r), V(s, -h, z), V(s, h, z)], "#77726a", 10); p.quad([V(s, h, z), V(s, -h, z), V(s+t, -h, z), V(s+t, h, z)], TILE, 10)
        if hi: p.quad([V(s-.003, h-.05, z-.035), V(s-.003, -h+.05, z-.035), V(s-.003, -h+.05, z+.003), V(s-.003, h-.05, z+.003)], "#4a463f", 3); p.quad([V(s-.003, h-.05, z+.003), V(s-.003, -h+.05, z+.003), V(s+.045, -h+.05, z+.003), V(s+.045, h-.05, z+.003)], "#b99a45", 3)
    p.quad([V(0, -h, z0-.02), V(0, h, z0-.02), V(L, h, z1-.24), V(L, -h, z1-.24)], LOUV)
    for k in range(9 if hi else 0): o = -h+.1+(w-.2)*k/8; beam(p, V(.4, o, Z(.4)-.25), V(L, o, z1-.28), .09, .05, WOOD, 16)
    for s in (1, -1):
        o = s*(h+.03); beam(p, V(-.1, o, z0-.03), V(L, o, z1-.03), .06, .34, BRN)
        for k in range(3 if hi else 0): beam(p, V(.1, o+s*.06, Z(.1)+.09-.15*k), V(L, o+s*.06, z1+.09-.15*k), .03, .1, WOOD, 16)
        beam(p, V(-.25, s*h, z0+1.05), V(L, s*h, z1+1.07), .07, .055, BRN, 0, .012 if hi else 0); p.cyl(V(-.15, s*(h-.09), z0+.84), V(L, s*(h-.09), z1+.86), .02, "#b9bcbc", 14, 8 if hi else 4)
        m = max(1, round(L/1.4))
        for k in range(m+1): q = L*k/m; tall = rf and k % 2 == 0; beam(p, V(q, s*h, Z(q)-.1), V(q, s*h, Z(q)+(roofz if tall else 1.05)), *((.09, .09) if tall else (.035, .035)), BRN)
    if rf:
        o = h+.22; q = [V(-.5, o, Z(-.5)+roofz+.1), V(-.5, -o, Z(-.5)+roofz+.1), V(L+.1, -o, Z(L+.1)+roofz+.1), V(L+.1, o, Z(L+.1)+roofz+.1)]; p.quad(q, ROOF, 31)
        for s in (1, -1): beam(p, V(-.5, s*o, Z(-.5)+roofz+.06), V(L+.1, s*o, Z(L+.1)+roofz+.06), .08, .16, BRN); beam(p, V(-.5, s*h, Z(-.5)+roofz), V(L, s*h, Z(L)+roofz), .08, .12, BRN)
        for q in np.linspace(-.46, L, max(2, round(L/.75))): beam(p, V(q, -o, Z(q)+roofz+.05), V(q, o, Z(q)+roofz+.05), .05, .09, BRN)
        for q in np.arange(1, L, 2.2) if hi else (): beam(p, V(q, -.45, Z(q)+roofz-.02), V(q, .45, Z(q)+roofz-.02), .1, .04, "#fff1d6", 9)
def poly(p, P, z, col, e): p.quad([(*q, z) for q in P], col, e)
def west(p, W, hi):
    """道路側の階段の足もと: エレベーター塔・階段の下の壁・敷石"""
    o, (cx, cy), zg, zl = W; T = lambda x, y, z: (o[0]+cx*x-cy*y, o[1]+cy*x+cx*y, z); R = Matrix.Rotation(math.atan2(cy, cx), 4, "Z"); B = lambda c, d, col, e=0, b=0: p.box(T(*c), d, col, e, b if hi else 0, 2, R)
    p.quad([T(-1.3, -4.7, zg), T(8.4, -4.7, zg), T(8.4, 1.3, zg), T(-1.3, 1.3, zg)], TILE, 24)
    x0, x1, y0, y1, zt = -.2, 2.1, -4.2, -1.3, 10.35; X, Yc = (x0+x1)/2, (y0+y1)/2; w, dp = x1-x0, y1-y0
    B((X, Yc, zg+.35), (w+.04, dp+.04, .7), "#6f6a62", 27); BAND = ((3.9, 5.0), (7.05, 8.1), (9.35, 10.1))
    B((X, Yc, (zg+zt)/2), (w-.1, dp-.1, zt-zg-.02), "#1c2124")
    for a, b in BAND:
        B((X, Yc, (a+b)/2), (w-.02, dp-.02, b-a), "#232c31", 4)
        for i in range(4): [B((x0+w*(i+.0)/3, y, (a+b)/2), (.04, .03, b-a), "#0f1112") for y in (y0, y1)]; [B((x, y0+dp*i/3, (a+b)/2), (.03, .04, b-a), "#0f1112") for x in (x0, x1)]
    zs = [zg+.7, *[q for b in BAND for q in b], zt]
    for a, b in zip(zs[::2], zs[1::2]):
        n = max(1, round((b-a)/.19)) if hi else 1; h = (b-a)/n
        for i in range(n):
            c = ("#b99a78", "#ae8d6b", "#c4a785", "#b49472")[(i*7+i//3) % 4]; B((X, Yc, a+h*(i+.5)), (w+.02, dp+.02, h-(.018 if hi else 0)), c, 16)
    B((X, Yc, zt+.09), (w+.3, dp+.3, .18), "#2c2623"); B((X, Yc, zt+.3), (w-.7, dp-.9, .26), "#8d9092", 13)
    for i in range(6 if hi else 0): B((X, y1+.02, zg+.2+.055*i), (.7, .02, .03), "#3b3d3e")
    for s, z, x in ((-1, zg, x0), (1, 6.21, x1)):      # 扉 (1階は道路側、2階はデッキ側)
        yc = -2.65; B((x+s*.03, yc, z+1.12), (.1, 1.34, 2.24), "#b7babc", 14); [B((x+s*.075, yc+o, z+1.04), (.03, .52, 2.02), "#3a4548", 4) for o in (-.275, .275)]; [B((x+s*.092, yc+o, z+1.04), (.02, .05, 2.02), "#c9cccd", 14) for o in (-.53, .53, -.03, .03)]
        B((x+s*.09, yc+.86, z+1.1), (.03, .13, .3), "#d6d8d8", 14); B((x+s*.108, yc+.86, z+1.14), (.01, .035, .035), "#ffb45a", 9); B((x+s*.03, yc, z+2.42), (.05, 1.3, .3), "#2b2320")
    B((-.235, -1.62, zg+1.6), (.04, .34, 1.45), "#2b2320", 16)
    #  1本目の階段の下のベージュの壁
    q = [(.75, zg), (5.2, zg), (5.2, zl-.2), (.75, zg+.02)]
    for y in (-.93, 1.03): p.quad([T(x, y, z) for x, z in q], "#c9b896", 17)
    p.quad([T(5.2, -.93, zg), T(5.2, 1.03, zg), T(5.2, 1.03, zl-.2), T(5.2, -.93, zl-.2)], "#c9b896", 17)
    for x, y in ((6.7, -1.95), (6.7, .85), (5.4, .85)): p.cyl(T(x, y, zg), T(x, y, zl-.2), .11, BRN, 0, 14 if hi else 6)
    #  上り口の案内板
    B((.27, .05, zg+2.98), (.06, 2.0, .4), "#2b2320", 16); [B((.27, y, zg+3.3), (.04, .04, .3), BRN) for y in (-.7, .8)]
def deck(k, hi):
    D = Y[k]; p = Part()
    for t in D["floor"]: p.quad(t, TILE, 24); p.quad([(x, y, z-.36) for x, y, z in t][::-1], "#2e211b")
    for a, b in D["board"][::1 if hi else 3]: beam(p, (*a[:2], a[2]-.41), (*b[:2], b[2]-.41), .115 if hi else .3, .06, WOOD, 16)
    for t in D["roof"]: p.quad([(x, y, z+2.86) for x, y, z in t], ROOF, 31)
    for e in D["edge"]:
        for a, b in zip(e, e[1:]): beam(p, (*a[:2], a[2]+2.82), (*b[:2], b[2]+2.82), .09, .17, BRN)
    for a, b in D["rib"]: beam(p, (*a[:2], a[2]+2.78), (*b[:2], b[2]+2.78), .06, .12, BRN)
    for i, (a, b) in enumerate(D["rib"]):
        if hi and i % 2: m = (Vector(a)+Vector(b))/2; u = (Vector(b)-Vector(a)).normalized(); beam(p, m-u*.42+Vector((.75, 0, 2.76)), m+u*.42+Vector((.75, 0, 2.76)), .1, .04, "#fff1d6", 9)
    for r in D["rail"]:
        c = np.array(r)[:, :2]; ctr = c.mean(0)
        for a, b in zip(r, r[1:]):
            A, B = Vector(a), Vector(b); d = (B-A).normalized(); n = Vector((d.y, -d.x, 0)); up = lambda v, z, o=0: v+Vector((0, 0, z))+n*o
            beam(p, up(A, 1.06), up(B, 1.06), .075, .05, BRN, 0, .012 if hi else 0); beam(p, up(A, -.17), up(B, -.17), .06, .5, BRN); beam(p, up(A, .1), up(B, .1), .05, .05, BRN)
            for i in range(4 if hi else 0): beam(p, up(A, .03-.125*i, .05), up(B, .03-.125*i, .05), .03, .085, WOOD, 16)
            m = max(1, round((B-A).length/1.5))
            if hi: [beam(p, A+(B-A)*(j/m)+Vector((0, 0, .1)), A+(B-A)*(j/m)+Vector((0, 0, 1.04)), .03, .03, BRN) for j in range(m)]
    for x, y, z in D["post"]: p.box((x, y, z+1.27), (.1, .1, 3.0), BRN, 0, .012 if hi else 0, 1)
    for x, y, z0, z1, r in D["col"]: p.cyl((x, y, z0), (x, y, z1), r, STEEL if r > .3 else BRN, 14 if r > .3 else 0, 28 if hi else 10); p.box((x, y, z1-.05), (r*3.4, r*3.4, .16), BRN); hi and p.cyl((x, y, z0), (x, y, z0+.32), r+.05, "#8b8a86", 10, 28)
    for P, z in D["land"]:
        poly(p, P, z, TILE, 24); poly(p, P[::-1], z-.26, LOUV, 0); n = len(P)
        for i in range(n): a, b = P[i], P[(i+1) % n]; beam(p, (*a, z-.14), (*b, z-.14), .07, .26, BRN)
    for f in D["flight"]: flight(p, f, hi)
    if k == "yd0": west(p, D["west"], hi)
    return p
JOBS = {k: (lambda hi, k=k: deck(k, hi)) for k in Y}
