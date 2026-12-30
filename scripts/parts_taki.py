"""滝通りの入口。座標は x=宿の方へ y=山側(道は-y) z=道の高さから
tk0=道をまたぐ覆い(草の生えた床版・柱・案内図・川側の壁と歩道の柵) tk1=彌榮館(黒い板塀・黄土色の壁の木造) tk2=白い2階建て・ベージュの家・車庫・塀 (Mapillaryの写真で確認。裏側は推定)"""
from parts_lib import *
import json, pathlib, random
from mathutils import noise
D = json.load(open(pathlib.Path(__file__).resolve().parent.parent/"data/taki.json"))
CON, DK, OCH, TILE, CRM, STN = "#8d8a82", "#33241d", "#c79a55", "#4a4c50", "#d8bd86", "#77746a"
zi = lambda k, x0: (lambda x: float(np.interp(x, np.arange(len(D[k]))+x0, D[k])))
def ext(p, P, x0, x1, col, e=0):
    """yz断面の多角形をx方向へ押し出す"""
    n = len(P)
    for i in range(n): a, b = P[i], P[(i+1) % n]; p.quad([(x0, *a), (x1, *a), (x1, *b), (x0, *b)], col, e)
    p.quad([(x0, *q) for q in P], col, e); p.quad([(x1, *q) for q in P[::-1]], col, e)
def rail(p, P, h, hi, col=DK, st=.14):
    """折れ線Pに沿う縦桟の柵"""
    s = np.r_[0, np.cumsum([np.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(P, P[1:])])]; P = np.array(P); at = lambda v: [float(np.interp(v, s, P[:, k])) for k in range(3)]
    for a, b in zip(P, P[1:]):
        for z, r in ((h, .035), (.12, .02)): p.cyl((a[0], a[1], a[2]+z), (b[0], b[1], b[2]+z), r, col, 0, 6)
    for v in np.arange(0, s[-1]+.01, st if hi else .6): x, y, z = at(v); p.box((x, y, z+h/2), (.022, .022, h), col)
    for v in np.linspace(0, s[-1], max(2, int(s[-1]/1.8)+1)): x, y, z = at(v); p.box((x, y, z+h/2), (.07, .07, h+.06), col)
def hip(p, x0, x1, y0, y1, z, rise, hi, col=TILE, o=.8, gable=False, gc=OCH):
    """寄棟/切妻の瓦屋根 (棟はx方向)"""
    X0, X1, Y0, Y1 = x0-o, x1+o, y0-o, y1+o; m = (Y0+Y1)/2; k = 0 if gable else (Y1-Y0)/2*.9; R0, R1 = (X0+k, m, z+rise), (X1-k, m, z+rise); A, B, C, E = (X0, Y0, z), (X1, Y0, z), (X1, Y1, z), (X0, Y1, z)
    for q in ([A, B, R1, R0], [C, E, R0, R1]): p.quad(q, col, 18)
    for q in ([B, C, R1], [E, A, R0]): p.quad(q, gc if gable else col, 17 if gable else 18)
    p.box(((X0+X1)/2, m, z-.07), (X1-X0-.02, Y1-Y0-.02, .13), DK, 16); p.box(((R0[0]+R1[0])/2, m, z+rise+.06), (R1[0]-R0[0]+.3, .26, .2), "#3a3c40")
    for a, b in ((A, B), (B, C), (C, E), (E, A)): p.cyl(a, b, .055, "#3c3e42", 0, 6)
    if not gable: [p.cyl(a, b, .09, "#3a3c40", 0, 6) for a, b in ((A, R0), (E, R0), (B, R1), (C, R1))]
    if hi:
        L = math.hypot(m-Y0, rise)
        for x in np.arange(X0+.15, X1, .3):
            t = 1 if gable else min(1, (x-X0)/max(k, .01), (X1-x)/max(k, .01))
            for y in (Y0, Y1): p.cyl((x, y, z+.03), (x, y+(m-y)*t, z+.03+rise*t), .035, col, 0, 5)
def coping(p, x0, x1, y, zf, hi):
    """塀の上の小さな瓦屋根"""
    for a, b in zip(np.arange(x0, x1-.01, 1.), [*np.arange(x0+1, x1-.01, 1.), x1]):
        za, zb = zf(a), zf(b)
        for s in (-1, 1): p.quad([(a, y+s*.3, za), (b, y+s*.3, zb), (b, y, zb+.17), (a, y, za+.17)], TILE)
        p.quad([(a, y-.3, za), (b, y-.3, zb), (b, y+.3, zb), (a, y+.3, za)], DK, 16); p.cyl((a, y, za+.19), (b, y, zb+.19), .055, "#3c3e42", 0, 6)
        if hi: [p.cyl((x, y+s*.31, zf(x)+.015), (x, y, zf(x)+.18), .03, "#53565b", 0, 5) for x in np.arange(a+.12, b, .25) for s in (-1, 1)]
def win(p, x0, x1, y, z0, z1, n, hi, fr="#2a2a2c", cur=1):
    """道側(-y)を向く窓"""
    p.box(((x0+x1)/2, y-.015, (z0+z1)/2), (x1-x0, .05, z1-z0), "#26333a", 12)
    if cur: [p.box((x0+(x1-x0)*a, y-.043, (z0+z1)/2), ((x1-x0)*b, .006, z1-z0-.06), "#d8d2c2", cur) for a, b in ((.13, .22), (.87, .22))]
    for z in (z0, z1): p.box(((x0+x1)/2, y-.05, z), (x1-x0+.1, .1, .07), fr)
    for k in range(n+1): p.box((x0+(x1-x0)*k/n, y-.05, (z0+z1)/2), (.055, .09, z1-z0), fr)
    if hi: p.box(((x0+x1)/2, y-.05, z0+(z1-z0)*.68), (x1-x0, .05, .028), fr)
def lamp(p, q, hi, r=.13): p.lathe([(0, -r), (r*.7, -r*.7), (r, 0), (r*.7, r*.7), (0, r)], "#fff0d2", 23, 12 if hi else 6, Matrix.Translation(q)); p.cyl((q[0], q[1], q[2]+r), (q[0], q[1]+.16, q[2]+r+.12), .015, DK, 0, 5)
def cover(hi):
    p = Part(); X0, X1 = -2.2, 7.3; g = zi("z0", -13)
    ext(p, [(-2.95, 4.24), (-2.95, 3.86), (-2.0, 3.52), (8, 3.52), (8, 4.24)], X0+.3, X1-.3, CON, 10)      # 床版
    for x in (X0+.17, X1-.17): ext(p, [(-3.0, 4.32), (-3.0, 3.80), (-1.95, 3.36), (8.02, 3.36), (8.02, 4.32)], x-.17, x+.17, "#98948a", 10)
    if hi: [ext(p, [(-2.93, 3.88), (-2.0, 3.50), (3.6, 3.50), (3.6, 3.40), (-2.0, 3.40)], x-.09, x+.09, "#858279", 10) for x in np.linspace(X0+1.5, X1-1.5, 5)]
    p.box(((X0+X1)/2, 2.6, 4.27), (X1-X0-.5, 10.6, .09), "#3f4c26", 20)      # 草の生えた土
    for x in (X0+.35, X1-.35): p.box((x, -1.85, 1.5), (.62, .46, 4.1), "#96928a", 10, .03 if hi else 0); p.box((x, -1.85, -.05), (.72, .56, .5), CON, 10)
    p.box(((X0+X1)/2, 5.8, 1.4), (X1-X0-.05, 4.4, 4.4), CON, 10)      # 山側の壁
    if hi:
        for z in np.arange(.3, 3.4, .62): p.box(((X0+X1)/2, 3.597, z), (X1-X0-.1, .008, .018), "#6f6c65")
        for x in (X0-.0, X1+.0): [p.box((x, 5.8, z), (.06, 4.3, .018), "#6f6c65") for z in np.arange(.3, 3.4, .62)]
    # 案内図の板: 川・道・宿の印を描いた略図(推定)
    p.box((2.75, 3.57, 1.75), (5.3, .07, 2.2), "#4d463c"); p.box((2.75, 3.545, 1.7), (5.1, .05, 1.95), "#cfd6c8")
    R = random.Random(4); rv = lambda t: (.3+4.9*t, 1.25+.55*math.sin(t*5+.4)); rd = lambda t: (.3+4.9*t, 1.62+.5*math.sin(t*5+.1))
    for f, w, c in ((rv, .15, "#5d8fb5"), (rd, .055, "#c98a4a")):
        for a, b in zip(np.linspace(0, 1, 25), np.linspace(0, 1, 25)[1:]): (xa, za), (xb, zb) = f(a), f(b); p.quad([(xa, 3.516-(w < .1)*.004, za-w/2), (xb, 3.516-(w < .1)*.004, zb-w/2), (xb, 3.516-(w < .1)*.004, zb+w/2), (xa, 3.516-(w < .1)*.004, za+w/2)], c)
    for k in range(17 if hi else 7): t = R.random(); x, z = rd(t); p.box((x, 3.514, min(2.5, max(.85, z+R.choice((-.22, .2, .32))))), (.24, .008, .09), R.choice(("#a8483a", "#f4f0e2", "#6d8a5a")))
    # 覆いの両脇の岩と蔦の斜面
    for xa, xb in ((-9.4, X0+.02), (X1-.02, 9.6)):
        n, m = (int((xb-xa)/(.32 if hi else 1.2))+2, 16 if hi else 6); G = []
        for i in range(n):
            x = xa+(xb-xa)*i/(n-1); r = []; f = min(1, (x-xa)/3.) if xa < 0 else min(1, (xb-x)/1.6)
            for j in range(m):
                t = j/(m-1); q = Vector((x*.8, t*4, 3.)); w = noise.noise(q)*.75+noise.noise(q*2.7)*.45; y = 3.7+.8*(1-f)+t*4.6-w*.5*math.sin(math.pi*min(1, t*1.3+.12)); r.append((x, y, -.7+(1-(1-t)**2.1)*(1.8+3.6*f)+w*.4*t))
            G.append(r)
        p.grid(G, "#5b5a4c", 30); p.box(((xa+xb)/2, 4.05, .3), (abs(xb-xa)-.4, .3, 1.5), "#7d7a71", 10)      # 裾の低い擁壁
    # 川側の壁と茶色の笠木
    P = D["par"]
    for a, b in zip(P, P[1:]):
        for (w, z0, z1, c, e) in ((.11, -1.2, .92, "#57513f", 10), (.17, .92, 1.03, "#4a322b", 0)):
            q = [(v[0], v[1]+s*w, v[2]+z) for v in (a, b) for s in (-1, 1) for z in (z0, z1)]; A = [q[0], q[1], q[5], q[4]]; B = [q[2], q[3], q[7], q[6]]; p.quad(A, c, e); p.quad(B[::-1], c, e); p.quad([q[1], q[3], q[7], q[5]], c, e)
    for xs in (np.arange(-13, -2.1, 1.35), np.linspace(-1.5, 6.6, 7), np.linspace(7.3, 10, 3)): rail(p, [(x, -2.0, g(x)+.12) for x in xs], 1.0, hi, "#4a2f28")
    return p
def yaekan(hi):
    p = Part(); g = zi("z1", -9); b = .02 if hi else 0
    # 石積みの基礎と黒い板塀・黄土色の板塀
    for a in np.arange(-6, 18.5, 1.): p.box((a+.5, .1, g(a+.5)+.0), (1.02, .5, .9), STN, 30, b*2)
    top = lambda x: g(x)+(2.55 if x < 11 else 2.3)
    for a in np.arange(-6, 11, 1.7):
        m, z = a+.85, g(a+.85); p.box((m, .06, z+1.45), (1.7, .05, 2.1), "#2c211c", 16); p.box((a+.05, .02, z+1.45), (.13, .15, 2.2), DK, 16); p.box((a+.05, .0, z+.42), (.24, .24, .22), "#b7948a", 10)
        for zz in (.55, 2.4): p.box((m, .01, z+zz), (1.7, .07, .08), DK, 16)
        if hi: [p.box((x, .025, z+1.45), (.035, .03, 1.85), "#3b2c25", 16) for x in np.arange(a+.18, a+1.66, .085)]
    for a in np.arange(11, 18.5, .38):
        z = g(a); p.box((a+.19, .06, z+1.33), (.38, .05, 1.85), CRM, 17); p.box((a, .02, z+1.33), (.09, .09, 1.9), "#4b2f24", 16)
    p.box((18.5, .02, g(18.5)+1.3), (.12, .14, 2.0), "#4b2f24", 16); [p.box((14.75, .02, g(14.75)+z), (7.5, .1, .1), "#4b2f24", 16) for z in (.5, 2.2)]
    coping(p, -6.2, 11, .06, top, hi); coping(p, 11, 18.7, .06, top, hi)
    if hi: p.lathe([(.0, 0), (.42, 0), (.36, .5), (.2, 1.0), (.0, 1.25)], "#6f6d66", 30, 9, Matrix.Translation((7.3, -.28, g(7.3)+.2)))      # 塀の前の立石
    # 木造2階建て(本館)
    p.box((.75, 4.95, 1.5), (16.5, 8.1, 5.0), "#3a2b23", 15); p.box((.75, 4.95, 5.0), (16.4, 8.0, 2.4), OCH, 17)
    for x in np.linspace(-7.42, 8.92, 10): p.box((x, .9, 4.9), (.17, .14, 2.6), DK, 16); hi and p.box((x, 9.02, 4.9), (.17, .1, 2.6), DK, 16)
    for z in (3.75, 5.45, 6.15): p.box((.75, .9, z), (16.5, .13, .15), DK, 16)
    xs = np.linspace(-7.42, 8.92, 10)
    for a, c in zip(xs, xs[1:]): win(p, a+.14, c-.14, .93, 3.85, 5.4, 2, hi, "#3a2a22")
    for sx in (-7.5, 9.):      # 妻側の柱と貫
        for y in np.linspace(.98, 8.92, 5): p.box((sx, y, 4.9), (.14, .17, 2.6), DK, 16)
        for z in (3.75, 5.2, 6.15): p.box((sx, 4.95, z), (.12, 8.0, .14), DK, 16)
    p.box((.75, .35, 3.62), (16.5, 1.2, .16), DK, 16); rail(p, [(x, -.18, 3.68) for x in np.linspace(-7.4, 8.9, 8)], .85, hi, DK, .5); [p.box((.75, -.18, 3.68+z), (16.3, .035, .06), DK, 16) for z in (.35, .6)]      # 張り出しの縁と手すり
    for x in np.linspace(-6.9, 8.4, 6): p.box((x, .38, 3.2), (.13, 1.25, .13), DK, 16, 0, 1, Matrix.Rotation(-.62, 4, "X")); lamp(p, (x+.7, -.28, 4.25), hi)
    hip(p, -7.5, 9, .9, 9, 6.35, 2.0, hi, o=1.0)
    # 裏の棟・手前の平屋
    p.box((.5, 11.5, 2.2), (13, 5, 5.6), "#8b7551", 17); hip(p, -6, 7, 9, 14, 5.0, 1.5, False, o=.6)
    p.box((12.75, 3.6, 1.4), (7.5, 4.8, 4.0), OCH, 17)
    for x in np.linspace(9.1, 16.4, 5): p.box((x, 1.2, 1.4), (.16, .1, 4.0), DK, 16)
    for y in (1.3, 3.6, 5.9): p.box((16.5, y, 1.4), (.1, .16, 4.0), DK, 16)
    p.box((12.75, 1.18, 2.75), (7.5, .12, .14), DK, 16); hip(p, 9, 16.5, 1.2, 6, 3.45, 1.35, hi, o=.8, gable=True); lamp(p, (16.6, .7, 3.05), hi, .15); lamp(p, (11.2, .7, 3.0), hi)
    return p
def houses(hi):
    p = Part(); W, BG = "#e6e6e3", "#bfa78c"; b = .015 if hi else 0
    # 白いサイディングの2階建て
    p.box((4.95, 2.75, 2.35), (9.9, 5.5, 7.1), W, 14)
    if hi: [p.box((4.95, 2.75, z), (9.93, 5.53, .012), "#c9cac8") for z in np.arange(-.2, 5.85, .19)]
    for x in (1.7, 4.95, 8.2): win(p, x-.78, x+.78, 0, 3.75, 5.1, 2, hi); win(p, x-1.0, x+1.0, 0, .75, 2.6, 2, hi, cur=0); 
    for x in (3.32, 6.58): p.box((x, -.02, 2.35), (1.2, .04, .5), "#6b4a3c", 16)
    ext(p, [(-.75, 5.85), (6.1, 5.85), (6.1, 6.0), (2.7, 6.95), (-.75, 6.02)], -.6, 10.4, "#75736d", 18); p.cyl((-.6, -.8, 5.85), (10.4, -.8, 5.85), .07, "#c9b999", 3, 8); p.cyl((.12, -.08, -.6), (.12, -.08, 5.8), .045, "#dcdcd8", 3, 8); p.box((4.95, -.45, .02), (9.2, .5, .5), STN, 30)
    # ベージュの家: 2階の大窓・庇・格子戸
    p.box((13, 2.95, 2.4), (5.2, 5.3, 7.0), BG, 17); win(p, 11.6, 14.4, .3, 3.7, 5.35, 2, hi, "#3a332c"); [p.box((x, .27, 4.5), (.62, .06, 2.0), "#c9b298", 17, b) for x in (11.0, 15.05)]
    for z in (3.0, 3.16, 3.32): p.box((13, .22, z), (5.2, .14, .06), "#7a604b", 16)
    ext(p, [(-.95, 2.55), (.35, 2.95), (.35, 3.05), (-.95, 2.63)], 10.2, 15.8, TILE, 18); p.box((13, -.42, 2.52), (5.5, .9, .05), DK, 16); hip(p, 10.4, 15.6, .3, 5.6, 5.95, 1.35, hi, "#5a5148", .65, True, BG)
    p.box((13.6, .27, 1.15), (1.75, .08, 2.25), "#4b3527", 16); [p.box((x, .22, 1.15), (.035, .04, 2.1), "#6e5038", 16) for x in np.arange(12.85, 14.4, .11 if hi else .4)]; p.cyl((11.6, .31, 1.6), (11.6, .24, 1.6), .5, "#2f2622", 0, 20 if hi else 10); hi and [p.box((11.6, .23, 1.6), (.96, .02, .03), "#a58d6c", 16, 0, 1, Matrix.Rotation(a, 4, "Y")) for a in (0, 1.05, 2.1)]
    p.box((14.7, -.45, 2.4), (.3, .3, .1), "#fff0d2", 23); lamp(p, (11.0, -.15, 2.05), hi, .12)
    p.box((13, -.35, -.05), (5.2, 1.3, .22), "#8f8a80", 10)
    # 車庫の上のバルコニー
    for x in (15.9, 20.4):
        for y in (1.6, 4.9): p.box((x, y, 2.2), (.12, .12, 5.6), "#2e2925", 16)
    p.box((18.15, 3.25, 2.65), (4.8, 3.7, .2), "#352e29", 16); rail(p, [(15.9, 1.5, 2.75), (18.15, 1.5, 2.75), (20.45, 1.5, 2.75), (20.45, 4.9, 2.75)], 1.0, hi, "#2e2925", .12); ext(p, [(1.0, 5.0), (5.1, 5.45), (5.1, 5.5), (1.0, 5.06)], 15.8, 20.6, "#7c7a74", 18); p.box((18.15, 5.1, 1.2), (4.9, .15, 3.4), "#8b7a63", 10)
    # 赤茶の壁と、黒板・白壁の塀
    a, c = Vector((20.8, 1.75, 0)), Vector((29.5, 2.5, 0)); d = (c-a).normalized(); Q = Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z"); L = (c-a).length; M = Matrix.Translation(a) @ Q; bx = lambda x, y, z, s, col, e=0: p.box(M @ Vector((x, y, z)), s, col, e, 0, 1, Q)
    bx(1.4, 0, .95, (2.8, .22, 2.5), "#a5785c", 10); bx(1.4, 0, 2.23, (2.9, .3, .08), CON, 10); bx(L/2+1.4, .0, .2, (L-2.8, .4, 1.1), STN, 30); bx(L/2+1.4, 0, 1.15, (L-2.8, .12, .9), "#2b2624", 25); bx(L/2+1.4, 0, 1.95, (L-2.8, .14, .75), "#e4e0d4", 17)
    for k in range(4): bx(3.6+1.45*k, -.075, 1.98, (.62, .03, .3), DK, 16)
    q = Part(); coping(q, 0, L-2.8, 0, lambda x: 2.35, hi); p.merge(q, M @ Matrix.Translation((2.8, 0, 0))); return p
JOBS = {"tk0": cover, "tk1": yaekan, "tk2": houses}
