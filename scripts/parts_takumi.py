"""tkm=箱根海鮮丼 匠海(黒い2階建ての1階)と両隣の正面、匠海の店内。原点=匠海の正面の西の端の床、+x=東 +y=北(店の奥)"""
from parts_lib import *
import json, pathlib, random
D = json.load(open(pathlib.Path(__file__).resolve().parent.parent/"data/takumi.json")); FS_ = D["f"]
BLK, ALU, WOOD, DARK, CREAM = "#2b2c2e", "#a9adb0", "#6e4a30", "#1d1c1c", "#dcd3bd"
class Fr:
    """正面1枚ぶんの座標: x=壁に沿う y=奥(負が道側)"""
    def __init__(s, p, f): s.p = p; s.a = Vector((f[0], f[1], 0)); d = Vector((f[2]-f[0], f[3]-f[1], 0)); s.L = d.length; s.R = Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z"); s.M = Matrix.Translation(s.a) @ s.R; s.t = lambda x: f[4]+(f[5]-f[4])*x/s.L
    def v(s, x, y, z): return s.M @ Vector((x, y, z))
    def box(s, c, d, col, e=0, bev=0, rot=None): return s.p.box(s.v(*c), d, col, e, bev, 2, s.R @ (rot or Matrix()))
    def quad(s, P, col, e=0): s.p.quad([s.v(*q) for q in P], col, e)
    def cyl(s, a, b, r, col, e=0, n=10): s.p.cyl(s.v(*a), s.v(*b), r, col, e, n)
    def wall(s, holes, z0, col, e=0, y=0, top=None):
        """開口(x0,x1,z0,z1)を除いた壁"""
        xs = sorted({0, s.L, *[h[0] for h in holes], *[h[1] for h in holes]})
        for a, b in zip(xs, xs[1:]):
            z = z0; H = sorted((h for h in holes if h[0] <= a+1e-6 and h[1] >= b-1e-6), key=lambda h: h[2])
            for h in H:
                if h[2] > z: s.quad([(a, y, z), (b, y, z), (b, y, h[2]), (a, y, h[2])], col, e)
                z = h[3]
            t0, t1 = (s.t(a), s.t(b)) if top is None else (top, top); s.quad([(a, y, z), (b, y, z), (b, y, t1), (a, y, t0)], col, e)
    def window(s, x0, x1, z0, z1, n, hi, col=ALU, glass="#26343c"):
        s.quad([(x0, .1, z0), (x1, .1, z0), (x1, .1, z1), (x0, .1, z1)], glass, 12)
        for a, b, c, d in ((x0, x0, z0, z1), (x1, x1, z0, z1)): s.quad([(a, 0, z0), (a, .1, z0), (a, .1, z1), (a, 0, z1)], col, 14)
        for z in (z0, z1): s.box(((x0+x1)/2, .02, z), (x1-x0+.08, .16, .06), col, 14)
        for k in range(n+1): s.box((x0+(x1-x0)*k/n, .05 if k % 2 else .02, (z0+z1)/2), (.05, .06, z1-z0), col, 14)
        if hi: s.box(((x0+x1)/2, -.07, z0-.05), (x1-x0+.16, .16, .04), col, 14); [s.box((x0+(x1-x0)*(k+.5)/n-.2, .075, (z0+z1)/2), (.45, .02, z1-z0-.1), "#c9c6bb", 0) for k in range(0, n, 2)]
    def shutter(s, x0, x1, z0, z1, hi, y=.06):
        s.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], "#d9dad7", 14)
        if hi: [s.box(((x0+x1)/2, y-.012, z), (x1-x0, .025, .035), "#c3c5c3", 14) for z in np.arange(z0+.04, z1, .085)]
        s.box(((x0+x1)/2, y-.02, z0+.03), (x1-x0, .06, .07), "#8d9092", 14)
def bowl(p, q, k, hi, R):
    """海鮮丼1杯"""
    n = 18 if hi else 7; M = Matrix.Translation(q); c = ("#1d2b4a", "#7a1f18", "#23211f", "#e8e4d8")[k % 4]; p.lathe([(0, 0), (.04, 0), (.042, .012), (.085, .045), (.098, .085), (.092, .085), (.08, .06), (0, .062)], c, 14, n, M); p.lathe([(.088, .07), (.05, .088), (0, .092)], "#f2eee2", 0, n, M)
    if not hi: return p.lathe([(.08, .08), (0, .11)], "#d9532f", 14, n, M)
    for i in range(6): a = i*1.05+k; p.box(q+Vector((math.cos(a)*.045, math.sin(a)*.045, .098)), (.055, .03, .012), ("#e8683a", "#a81f2a", "#f0a07a", "#f3ddd4", "#c22c36", "#f2c84a")[(i+k) % 6], 14, .004, 1, Matrix.Rotation(a+.6, 4, "Z") @ Matrix.Rotation(.35, 4, "X"))
    for i in range(12): a, r = R.uniform(0, 6.28), R.uniform(0, .02); p.box(q+Vector((.01+math.cos(a)*r, math.sin(a)*r, .106+R.uniform(0, .008))), (.009, .009, .009), "#e8481c", 14)
    p.quad([q+Vector(o) for o in ((-.03, .05, .1), (.0, .085, .13), (.035, .06, .13), (.01, .035, .105))], "#4c8a38", 0); p.box(q+Vector((-.05, -.04, .105)), (.018, .018, .014), "#a9c46a", 0)
def tray(p, q, k, hi, R):
    p.box(q+Vector((0, 0, .008)), (.44, .31, .016), "#231a16", 14, .006 if hi else 0); bowl(p, q+Vector((-.09, .01, .016)), k, hi, R); n = 14 if hi else 6; M = Matrix.Translation(q+Vector((.12, -.04, .016))); p.lathe([(0, 0), (.03, 0), (.055, .035), (.055, .055), (.05, .055), (0, .045)], "#7a1f18", 14, n, M); p.lathe([(.05, .05), (0, .051)], "#b98a4c", 14, n, M)
    if hi: M = Matrix.Translation(q+Vector((.13, .085, .016))); p.lathe([(0, 0), (.03, 0), (.04, .018), (.035, .018), (0, .01)], "#e8e4d8", 14, 12, M); p.box(q+Vector((.13, .085, .032)), (.03, .02, .014), "#e0c040", 0); [p.box(q+Vector((0, -.13+.009*i, .02)), (.23, .005, .005), "#8a4a2a", 0) for i in (0, 1)]
def fish(p, M, L, hi, c="#9fb0b8", b="#38505f"):
    n = 12 if hi else 6; X = np.linspace(0, 1, 9 if hi else 5); R = [[M @ Vector((L*(x-.5), L*.035*math.sin(math.pi*min(1, x*1.05+.04))**.7*math.cos(a), L*.12*math.sin(math.pi*min(1, x*1.02+.05))**.8*math.sin(a))) for a in np.arange(n+1)*2*math.pi/n] for x in X]; f = p.grid(R, c, 14)
    p.quad([M @ Vector(q) for q in ((L*.46, 0, .01*L), (L*.62, 0, .11*L), (L*.57, 0, 0), (L*.62, 0, -.11*L))], b, 14); p.quad([M @ Vector(q) for q in ((-L*.1, .001, L*.11), (L*.12, .001, L*.17), (L*.22, .001, L*.09), (L*.1, .001, L*.08))], b, 14)
    p.grid([[M @ Vector((L*(x-.5), s*L*.036*math.sin(math.pi*min(1, x*1.05+.04))**.7*math.cos(a), L*.123*math.sin(math.pi*min(1, x*1.02+.05))**.8*math.sin(a))) for a in np.linspace(.75, 1.57, 4)] for x in X for s in (1,)], b, 14); hi and [p.cyl(M @ Vector((-L*.4, 0, L*.025)), M @ Vector((-L*.4, s*L*.031, L*.025)), L*.013, "#101010", 14, 8) for s in (-1, 1)]
def takumi(hi):
    p = Part(); R = random.Random(9); b = .015 if hi else 0; iB = next(i for i, f in enumerate(FS_) if abs(f[0]) < .01 and abs(f[1]) < .01); f = Fr(p, FS_[iB]); L = f.L
    H = [(.35, 2.35, -.3, 2.55), (2.75, 6.15, -.3, 2.6), (6.7, 8.35, -.3, 2.6)]; W2 = [(.7, 2.5, 4.6, 5.85), (2.95, 4.75, 4.6, 5.85), (5.2, 7.0, 4.6, 5.85), (7.45, 9.25, 4.6, 5.85)]
    f.wall(H+W2, -1.3, BLK, 0)
    for x0, x1, z0, z1 in W2: f.window(x0, x1, z0, z1, 2, hi)
    if hi:
        for x in np.arange(.0, L, .91): f.box((x, -.012, (2.7+f.t(x))/2), (.03, .025, f.t(x)-2.7), "#222325", 0)
    f.box((L/2, -.05, 3.95), (L, .1, .09), "#202123", 14); f.box((L/2, -.03, -.35), (L, .08, 1.0), "#4b4c4e", 10); f.box((L/2, -.35, -.11), (L, .75, .12), "#8a877f", 10)
    for x in (.02, L-.02): f.cyl((x, -.08, -.5), (x, -.08, f.t(x)-.3), .04, "#3a3b3d", 14, 8)
    f.cyl((5.1, -.14, 6.75), (5.1, -.1, 6.75), .01, BLK); f.box((5.1, -.07, 6.75), (1.7, .06, .72), "#ece6d6", 1, b); f.cyl((7.0, -.02, 6.75), (7.0, -.12, 6.75), .42, "#ece6d6", 1, 24 if hi else 10); f.cyl((7.0, -.12, 6.75), (7.0, -.14, 6.75), .33, "#8e1f16", 0, 24 if hi else 10)
    # 左の玄関(ポスター2枚とガラス戸)
    f.quad([(.35, .6, -.05), (2.35, .6, -.05), (2.35, .6, 2.55), (.35, .6, 2.55)], "#1b1c1e", 0); [f.quad([(x, 0, -.05), (x, .6, -.05), (x, .6, 2.55), (x, 0, 2.55)], "#242527", 0) for x in (.35, 2.35)]; f.quad([(.35, 0, 2.55), (2.35, 0, 2.55), (2.35, .6, 2.55), (.35, .6, 2.55)], "#242527", 0); f.quad([(.35, 0, .0), (2.35, 0, .0), (2.35, .6, .0), (.35, .6, .0)], "#6d6a63", 10)
    f.box((1.35, .57, 1.0), (1.5, .05, 1.95), "#33464a", 12); [f.box((x, .54, 1.0), (.05, .07, 2.0), ALU, 14) for x in (.6, 1.35, 2.1)]; [f.box((1.35, .54, z), (1.55, .07, .05), ALU, 14) for z in (.05, 1.98)]; [f.box((1.35+s*.1, .5, 1.0), (.03, .05, .4), ALU, 14) for s in (-1, 1)]
    for x, c in ((.9, "#b8462a"), (1.8, "#c99b3a")): f.box((x, .56, 2.27), (.62, .04, .46), "#c8b48a", 14, b); f.box((x, .535, 2.27), (.54, .01, .38), c, 1); hi and f.box((x-.08, .528, 2.25), (.25, .006, .16), "#efe4c8", 1)
    # 木の看板と魚の絵
    f.box((5.45, -.2, 3.27), (6.1, .12, 1.15), "#8a5230", 16, .02 if hi else 0); [f.box((5.45, -.27, z), (6.2, .04, .05), "#5a321c", 16) for z in (2.7, 3.84)]; [f.box((x, -.12, 3.27), (.08, .2, 1.0), DARK, 14) for x in (2.9, 8.0)]
    fish(p, f.M @ Matrix.Translation((7.85, -.3, 3.55)) @ Matrix.Rotation(-.12, 4, "Y"), .95, hi, "#2a1a12", "#1c110b"); [f.cyl((x, -.75, 3.95), (x, -.35, 3.98), .012, DARK, 3, 6) for x in (3.4, 5.4, 7.4)]; [f.box((x, -.78, 3.92), (.16, .1, .07), "#fff0cf", 1) for x in (3.4, 5.4, 7.4)]
    # 巻き上げたシャッター、木の引き戸とのれん
    for x0, x1, z in ((2.75, 6.15, 2.36), (6.7, 8.35, 2.36)): f.shutter(x0, x1, z, 2.6, hi); f.box(((x0+x1)/2, -.06, 2.66), (x1-x0+.1, .24, .2), "#cfd0cd", 14, b); [f.box((x, .02, 1.25), (.06, .1, 2.6), "#9a9da0", 14) for x in (x0+.03, x1-.03)]
    f.box((6.43, -.03, 1.15), (.5, .1, 2.9), "#1f2022", 0); f.box((6.45, -.2, 2.08), (.4, .28, .42), "#3f8a5a", 1, b)
    def koshi(x0, x1, y):      # 格子の引き戸
        f.quad([(x0, y, .5), (x1, y, .5), (x1, y, 2.05), (x0, y, 2.05)], "#c9d2cb", 12) if False else None; f.box(((x0+x1)/2, y, .26), (x1-x0, .035, .48), "#7b5234", 16)
        for x in (x0+.03, x1-.03): f.box((x, y, 1.05), (.06, .045, 2.08), "#7b5234", 16)
        for z in (.52, 2.06): f.box(((x0+x1)/2, y, z), (x1-x0, .045, .06), "#7b5234", 16)
        [f.box((x, y, 1.3), (.018 if hi else .04, .03, 1.52), "#6b452b", 0) for x in np.linspace(x0+.06, x1-.06, 11 if hi else 4)[1:-1]]
    koshi(2.8, 3.62, .14); koshi(3.55, 4.32, .2); koshi(5.38, 6.12, .14); f.box((4.45, .17, 2.14), (3.4, .16, .12), "#5f3f28", 16); f.box((4.45, .17, 2.24), (3.4, .05, .12), "#e6dfcd", 0); f.box((4.45, .12, .0), (3.4, .2, .03), "#3a3b3d", 14)
    f.cyl((3.9, -.13, 2.24), (5.8, -.13, 2.24), .018, "#8a6a44", 16, 8)
    for k in range(4):
        x = 4.05+.44*k; n = 6 if hi else 2; p.grid([[f.v(x+u*.42, -.13-.03*math.sin(k*1.7+w*2.2+u*3)*w, 2.22-.46*w) for w in np.linspace(0, 1, n)] for u in np.linspace(0, 1, 5 if hi else 2)], "#1f3560", 0)
    # 右の小窓: 見本の丼と魚の氷ケース
    f.box((7.52, .22, .42), (1.55, .5, .84), "#7b5234", 16, b); f.box((7.52, .22, .87), (1.6, .56, .05), "#c8ccce", 14); f.box((7.52, .22, .93), (1.5, .48, .08), "#e8eef0", 0); f.quad([(6.73, .02, .95), (8.32, .02, .95), (8.32, .02, 1.6), (6.73, .02, 1.6)], "#a8c0bd", 14) if False else None
    for i in range(5): fish(p, f.M @ Matrix.Translation((6.98+.26*i, .2+.03*(i % 2), 1.02)) @ Matrix.Rotation(1.35+.1*(i % 3), 4, "Z") @ Matrix.Rotation(1.4, 4, "X"), .40+.05*(i % 2), hi, ("#b9c4c8", "#d86a52", "#a9b6bd", "#c9ced0", "#d8745a")[i], ("#38505f", "#a83a2c", "#2f4756", "#566a75", "#b04534")[i])
    f.box((7.52, .4, 1.62), (1.56, .3, .03), "#9a6a44", 16); [bowl(p, f.v(6.95+.38*i, .4, 1.635), i, hi, R) for i in range(4)]
    # 茶碗形の看板
    q = f.v(9.35, -.2, 3.2); n = 26 if hi else 10; M = Matrix.Translation(q) @ f.R; P = [(.30, -.42), (.46, -.25), (.52, .0), (.53, .34)]; 
    for y0, y1 in ((-.13, -.13), (.13, .13)): p.quad([M @ Vector((s*x, y0, z)) for x, z, s in [(a, c, 1) for a, c in P]+[(a, c, -1) for a, c in P[::-1]]], "#a9c98a", 1)
    p.grid([[M @ Vector((x, y, z)) for y in (-.13, .13)] for x, z in [(a, c) for a, c in P]+[(-a, c) for a, c in P[::-1]]+[P[0]]], "#8fb070", 0); p.box(q+Vector((0, 0, .37)), (1.02, .24, .07), "#5f8a45", 0, .02 if hi else 0, 2, f.R); f.box((9.35, -.05, 3.2), (.08, .2, .1), DARK, 14)
    # 置き看板・傘立て
    A = f.M @ Matrix.Translation((1.5, -.95, -.05)); [p.box(A @ Vector((0, s*.14, .55)), (.6, .03, 1.1), "#5f3f28", 16, 0, 1, f.R @ Matrix.Rotation(s*.13, 4, "X")) for s in (-1, 1)]; p.box(A @ Vector((0, -.165, .62)), (.5, .01, .78), "#22302a", 3, 0, 1, f.R @ Matrix.Rotation(-.13, 4, "X"))
    if hi: [p.box(A @ Vector((R.uniform(-.06, .06), -.176+.13*(z-.55), z)), (R.uniform(.22, .4), .004, .025), c, 3, 0, 1, f.R @ Matrix.Rotation(-.13, 4, "X")) for z, c in zip(np.arange(.32, .95, .09), ("#efe9da", "#efe9da", "#f0c860", "#efe9da", "#f0a080", "#efe9da", "#efe9da"))]
    for x in (2.5, 8.6): f.cyl((x, -1.0, -.05), (x, -1.0, 2.35), .014, '#e8e6e0', 14, 8); f.cyl((x, -1.0, 2.24), (x+.56, -1.0, 2.24), .008, '#e8e6e0', 14, 6); f.p.lathe([(0, -.08), (.2, -.08), (.2, .02), (.05, .1), (0, .1)], '#e4e2db', 14, 14 if hi else 6, Matrix.Translation(f.v(x, -1.0, 0))); f.quad([(x+.02, -1.0, .67), (x+.52, -1.0, .67), (x+.52, -1.0, 2.17), (x+.02, -1.0, 2.17)], '#f3f1ea', 0)
    # ---------- 店内 ----------
    x1 = L-.25; f.quad([(.1, -.2, .0), (L-.1, -.2, .0), (L-.1, 6.9, .0), (.1, 6.9, .0)], "#6b665e", 27); f.quad([(.25, .22, 2.75), (x1, .22, 2.75), (x1, 6.8, 2.75), (.25, 6.8, 2.75)], "#5a4030", 16)
    for a, c in (((.25, .62), (.25, 6.8)), ((.25, 6.8), (x1, 6.8)), ((x1, 6.8), (x1, .22))): f.quad([(*a, 0), (*c, 0), (*c, 2.75), (*a, 2.75)], "#e3d8bf", 0); f.quad([(a[0]+(.01 if a[0] < 1 and c[0] < 1 else -.01 if a[0] > 5 else 0), a[1]-(.01 if a[1] > 6 and c[1] > 6 else 0), 0), (c[0]+(.01 if a[0] < 1 and c[0] < 1 else -.01 if a[0] > 5 else 0), c[1]-(.01 if a[1] > 6 and c[1] > 6 else 0), 0), (c[0]+(.01 if a[0] < 1 and c[0] < 1 else -.01 if a[0] > 5 else 0), c[1]-(.01 if a[1] > 6 and c[1] > 6 else 0), .95), (a[0]+(.01 if a[0] < 1 and c[0] < 1 else -.01 if a[0] > 5 else 0), a[1]-(.01 if a[1] > 6 and c[1] > 6 else 0), .95)], "#7b5234", 25)
    f.quad([(.25, .62, 0), (2.7, .62, 0), (2.7, .62, 2.75), (.25, .62, 2.75)], "#e3d8bf", 0); f.quad([(8.4, .1, 0), (x1, .1, 0), (x1, .1, 2.75), (8.4, .1, 2.75)], "#e3d8bf", 0)
    for y in np.arange(.8, 6.8, .75): f.box((L/2, y, 2.7), (L-.5, .09, .1), "#3c2a1e", 16)
    f.box((3.85, 4.4, .5), (6.9, .5, 1.0), "#7b5234", 25); f.box((3.85, 4.3, 1.03), (7.1, .62, .06), "#b98a58", 16, b); f.box((3.85, 4.72, 1.22), (6.9, .3, .32), "#8a5c38", 16); f.box((3.0, 4.72, 1.42), (3.4, .3, .1), "#cfe0e2", 14); [fish(p, f.M @ Matrix.Translation((1.6+.55*i, 4.72, 1.5)) @ Matrix.Rotation(1.5, 4, "X"), .42, hi, ("#b9c4c8", "#d86a52")[i % 2], ("#38505f", "#a83a2c")[i % 2]) for i in range(6)]
    f.box((3.8, 6.5, .45), (6.6, .55, .9), "#c4c8ca", 14, b); f.box((3.8, 6.5, .92), (6.7, .6, .04), "#d6dadb", 14); f.box((2.0, 6.6, 1.6), (2.4, .3, .04), "#8a5c38", 16); f.box((5.6, 6.6, 1.6), (2.4, .3, .04), "#8a5c38", 16); f.box((1.0, 6.45, 1.15), (.5, .4, .42), "#e6e4dd", 14, .04 if hi else 0); f.cyl((4.0, 6.45, .94), (4.0, 6.45, 1.2), .19, "#9fa4a6", 14, 18 if hi else 7)
    if hi:
        for i in range(26): f.p.lathe([(0, 0), (.04, 0), (.07, .05), (.065, .05), (0, .02)], R.choice(("#1d2b4a", "#e8e4d8", "#7a1f18", "#5a6a5a")), 14, 10, Matrix.Translation(f.v(.95+.17*(i % 13)+(3.6 if i > 12 else 0), 6.6, 1.63)))
    for i in range(7):
        x = .85+1.0*i; f.cyl((x, 3.75, .55), (x, 3.75, .62), .17, "#a2342a" if i % 2 else "#23211f", 0, 16 if hi else 7); f.cyl((x, 3.75, 0), (x, 3.75, .55), .025, ALU, 14, 8); f.cyl((x, 3.75, 0), (x, 3.75, .025), .17, ALU, 14, 14 if hi else 6)
        if i in (0, 1, 3, 4, 6): tray(p, f.v(x, 4.2, 1.06), i, hi, R)
        f.cyl((x, 4.3, 2.75), (x, 4.3, 2.2), .006, DARK, 3, 4); p.lathe([(.0, .14), (.03, .14), (.13, 0), (.125, 0), (.02, .125)], "#ffe0a8", 1, 14 if hi else 6, Matrix.Translation(f.v(x, 4.3, 2.06)))
    for i, (x, y) in enumerate(((1.7, 1.7), (8.5, 2.5))):      # 卓と椅子
        f.box((x, y, .71), (1.4, .75, .05), "#b98a58", 16, b); [f.box((x+sx*.62, y+sy*.3, .35), (.06, .06, .7), "#5f3f28", 0) for sx in (-1, 1) for sy in (-1, 1)]
        for sx in (-1, 1):
            for sy in (-1, 1): f.box((x+sx*.36, y+sy*.62, .43), (.4, .38, .05), "#8a5c38", 16, b); f.box((x+sx*.36, y+sy*.8, .7), (.4, .03, .45), "#8a5c38", 16); [f.box((x+sx*.36+a*.17, y+sy*.62+c*.16, .21), (.035, .035, .42), "#5f3f28", 0) for a in (-1, 1) for c in (-1, 1)] if hi else None
        tray(p, f.v(x-.36, y-.18, .735), i+2, hi, R); tray(p, f.v(x+.36, y+.18, .735), i+5, hi, R); f.box((x, y, .78), (.09, .09, .1), "#23211f", 14); f.cyl((x+.13, y-.05, .735), (x+.13, y-.05, .85), .025, "#6a2a1a", 14, 8)
        f.cyl((x, y, 2.75), (x, y, 2.05), .006, DARK, 3, 4); p.lathe([(.0, .24), (.05, .24), (.2, .12), (.2, .0), (.04, -.08), (0, -.08)], "#ffe6bd", 1, 16 if hi else 7, Matrix.Translation(f.v(x, y, 1.82)))
    # 壁: 大漁旗・品書き・魚拓
    y = 6.77; f.box((3.0, 6.62, 2.32), (3.6, .06, .36), "#ece2c8", 1); w = x1-.03; f.quad([(w, 1.6, 1.3), (w, 4.0, 1.3), (w, 4.0, 2.55), (w, 1.6, 2.55)], "#2a62a8", 0); f.quad([(w-.01, 1.6, 1.3), (w-.01, 4.0, 1.3), (w-.01, 4.0, 1.62), (w-.01, 1.6, 1.62)], "#e8e8e2", 0); f.cyl((w-.012, 3.3, 2.15), (w-.02, 3.3, 2.15), .27, "#d9341f", 0, 22 if hi else 8); f.quad([(w-.01, 1.6, 2.4), (w-.01, 4.0, 2.4), (w-.01, 4.0, 2.55), (w-.01, 1.6, 2.55)], "#e8b52a", 0); fish(p, f.M @ Matrix.Translation((w-.05, 2.5, 1.85)) @ Matrix.Rotation(math.pi/2, 4, "Z"), 1.1, hi, "#d8483a", "#8e1f16")
    for i in range(9): f.box((.29, 1.1+.33*i, 1.95), (.02, .2, .72), "#efe6cc" if i % 3 else "#f0d890", 0); hi and [f.box((.303, 1.1+.33*i, 2.2-.13*k), (.004, .09, .075), "#2a1c14", 3) for k in range(4 if i % 2 else 3)]
    f.box((.31, 4.0, 1.75), (.03, .5, .9), "#c9b48a", 16); f.box((.33, 4.0, 1.75), (.01, .42, .8), "#f2ecdc", 0); fish(p, f.M @ Matrix.Translation((.345, 4.0, 1.8)) @ Matrix.Rotation(math.pi/2, 4, "Z") @ Matrix.Rotation(.0, 4, "Y"), .36, hi, "#2b2b2b", "#141414")
    f.box((9.2, .45, 1.05), (.6, .5, .05), "#8a5c38", 16, b); f.box((9.2, .45, .5), (.56, .46, 1.0), "#5f3f28", 25); f.box((9.2, .45, 1.2), (.32, .28, .22), "#2a2c2f", 14, b); f.box((8.6, 5.9, .95), (1.5, 1.4, 1.9), "#cfd3d4", 14, .03 if hi else 0) if False else None
    f.box((8.6, 6.3, 1.0), (1.3, .7, 2.0), "#d4d8d9", 14, .03 if hi else 0); f.quad([(8.02, 5.94, .25), (9.18, 5.94, .25), (9.18, 5.94, 1.9), (8.02, 5.94, 1.9)], "#bfe0e6", 1); [f.box((8.05+.13*(i % 9), 5.93, .45+.42*(i//9)), (.08, .03, .24), ("#3a6a3a", "#c8862a", "#7a2a1e", "#2a4a7a")[i % 4], 14) for i in range(36 if hi else 9)]
    # ---------- 西どなり(クリーム色の2階と、車庫) ----------
    for i, g in enumerate(FS_):
        if i == iB: continue
        f = Fr(p, g); L = f.L
        if g[0] < -2 and L > 5:
            z0 = .15; wins = [(x, x+1.5, z0+4.0, z0+5.2) for x in np.arange(.8, L-1.6, 2.0)]; f.wall([(3.2, L-1.9, -1, z0+2.7)]+wins, -1.6, CREAM, 17)
            for w_ in wins: f.window(*w_, 2, hi, "#4b4d50")
            f.box(((3.2+L)/2, -1.0, z0+2.82), (L-3.2, 2.5, .16), "#33353a", 14); f.box(((3.2+L)/2, -2.24, z0+2.8), (L-3.2, .06, .26), "#26282b", 14); [f.cyl((x, -2.1, -.5), (x, -2.1, z0+2.8), .045, "#5a5d61", 14, 10) for x in np.linspace(3.5, L-.3, 4)]
            f.quad([(3.2, 3.8, -.5), (L-1.9, 3.8, -.5), (L-1.9, 3.8, 3), (3.2, 3.8, 3)], "#56544f", 10); [f.quad([(x, 0, -.5), (x, 3.8, -.5), (x, 3.8, 3), (x, 0, 3)], "#6b6862", 10) for x in (3.2, L-1.9)]; f.quad([(3.2, 0, z0+2.7), (L-1.9, 0, z0+2.7), (L-1.9, 3.8, z0+2.7), (3.2, 3.8, z0+2.7)], "#3a3a3a", 0); f.quad([(3.2, -.2, .38), (L-1.9, -.2, .12), (L-1.9, 3.8, .12), (3.2, 3.8, .38)], "#77746d", 10)
            f.box((1.6, -.1, 1.3), (3.0, .22, 3.2), "#7b4030", 27); f.box((1.6, -.23, 1.35), (1.7, .05, 1.5), "#2f3b3d", 12); [f.box((x, -.25, 1.35), (.05, .06, 1.5), "#3a2a20", 0) for x in np.linspace(.75, 2.45, 5)]
            f.quad([(.1, -.15, z0+2.95), (3.1, -.15, z0+2.95), (3.1, -1.1, z0+2.5), (.1, -1.1, z0+2.5)], "#2f6a4a", 0); f.quad([(.1, -1.1, z0+2.5), (3.1, -1.1, z0+2.5), (3.1, -1.1, z0+2.28), (.1, -1.1, z0+2.28)], "#2f6a4a", 0)
            [f.box((x, -.05, z0+6.0), (.04, .1, .3), "#9a9488", 0) for x in np.arange(1, L, 3)] if hi else None
        elif L > 2.5:
            wins = [(L*.16, L*.44, 3.6, 4.9), (L*.56, L*.84, 3.6, 4.9)]; f.wall(wins, -2.2, "#e6e0d0", 17); [f.window(*w_, 2, hi, "#6b5038") for w_ in wins]
            f.box((L*.3, -.04, .75), (L*.42, .1, 1.7), "#4a3a2c", 16); [f.box((x, -.1, .75), (.035, .04, 1.65), "#7b5a3c", 16) for x in np.linspace(L*.1, L*.5, 15 if hi else 5)]
            for k in range(2): x = L*(.62+.19*k); f.box((x, -.05, .35), (L*.18, .08, 2.1), "#eceae2", 0); [f.box((x, -.1, z), (L*.16, .02, .03), "#cfccc2", 0) for z in np.linspace(-.5, 1.3, 9)] if hi else None
            f.box((L*.5, -.3, 1.75), (L*.96, .7, .08), "#4b4f55", 14); f.box((L*.5, -.05, 2.35), (L*.5, .1, .6), "#5f4631", 16, b); f.box((L*.93, -.45, 2.6), (.08, .6, 2.0), "#efece2", 1); f.box((L*.93, -.45, 2.6), (.09, .5, 1.5), "#3a6a8a", 1)
        else: f.wall([], -2.2, "#e6e0d0" if g[0] > 5 else CREAM, 17)
    return p
JOBS = {"tkm": takumi}
