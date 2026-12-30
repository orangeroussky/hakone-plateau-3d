"""早雲寺一帯: data/sounji.json の配置と地盤高に沿って造形する。原点は SJ["o"]、x:東 y:北
 sj1=本堂・瓦門・白壁・鐘楼・北条五代の墓 / sj2=惣門(金湯山)・参道・石畳の道・稲荷 / sj3=墓地
 形は公開写真(README参照)を見て起こした。寸法は PLATEAU の建物枠と写真からの目分量"""
from parts_lib import *
from parts_bridge import beam, stones
import json, pathlib, random; import parts_sounji2 as F
S = json.load(open(pathlib.Path(__file__).resolve().parent.parent/"data/sounji.json")); O = S["o"]; G = np.array(S["g"])
def gz(x, y):
    """地面の高さ(部品座標)。x,y は世界座標"""
    u, v = np.clip(x-S["gx"][0], 0, S["gx"][2]-1.001), np.clip(y-S["gy"][0], 0, S["gy"][2]-1.001); i, j = int(u), int(v); a, b = u-i, v-j
    return float((G[j, i]*(1-a)+G[j, i+1]*a)*(1-b)+(G[j+1, i]*(1-a)+G[j+1, i+1]*a)*b)
W = lambda x, y, z=0.: Vector((x-O[0], y-O[1], z))
def place(k, z=None): x, y, a = S[k]; return Matrix.Translation(W(x, y, gz(x, y) if z is None else z)) @ Matrix.Rotation(math.radians(a), 4, "Z")
WOOD, DARK, COPPER, COPD, WHITE, STONE, MOSS, GOLD, VERD, TILE = "#4a3022", "#2e1f17", "#6a5148", "#54392e", "#e6e2d6", "#8a867a", "#6f7350", "#c79a3a", "#7da096", "#53565a"
def crest(p, x, y, z, s=.17, n=-1):
    """三つ鱗: 小さな金の三角3枚"""
    for dx, dz in ((0, s), (-s*.58, 0), (s*.58, 0)):
        q = [(x+dx-s*.55, y, z+dz), (x+dx+s*.55, y, z+dz), (x+dx, y, z+dz+s*.95)]; p.quad(q if n < 0 else q[::-1], GOLD, 4)
def hiproof(p, a, b, r, z0, h, rows, col, edge, th=.2, lift=.3, curve=.5, seg=12, stripe=None, e=18):
    """反りのある寄棟: 軒の半幅 a,b 棟の半長 r"""
    f = lambda t: z0+h*((1-curve)*t+curve*t*t)
    def pt(face, s, t):
        A, B = a+(r-a)*t, b*(1-t); up = lift*abs(s)**3*(1-t)**2
        return {0: (s*A, -B), 1: (A, s*B), 2: (-s*A, B), 3: (-A, -s*B)}[face]+(f(t)+up,)
    T = np.linspace(0, 1, rows+1)
    for k in range(4):
        n = seg if k % 2 == 0 else max(4, seg//2); U = np.linspace(-1, 1, n+1)
        for i in range(rows): p.grid([[pt(k, s, T[i]), pt(k, s, T[i+1])] for s in U], col if stripe is None or i % 2 else stripe, e)
        p.grid([[tuple(np.array(pt(k, s, 0))-(0, 0, th)), pt(k, s, 0)] for s in U], edge, 16 if e == 18 else e)      # 軒の厚み
        p.grid([[tuple(np.array(pt(k, s, 0))*(.72, .72, 1)-(0, 0, th-.12)), tuple(np.array(pt(k, s, 0))-(0, 0, th))] for s in U], DARK, 16)      # 軒裏
def gable(p, a, b, z0, h, rows, col, edge, th=.16, curve=.35, seg=2, tile=0, e=3):
    """切妻(棟は x 方向)。tile>0 なら瓦の丸い筋をその間隔で並べる"""
    f = lambda t: z0+h*((1-curve)*t+curve*t*t); T = np.linspace(0, 1, rows+1)
    for s in (-1, 1):
        Q = [[(x, s*b*(1-t), f(t)) for t in T] for x in np.linspace(-a, a, seg+1)]; p.grid(Q[::1 if s < 0 else -1], col, e); Q = [[(x, s*b*(1-t), f(t)-th) for t in T] for x in (-a, a)]; p.grid(Q[::-1 if s < 0 else 1], DARK, 16)
        for x in (-a, a): q = [[(x, s*b*(1-t), f(t)-th), (x, s*b*(1-t), f(t))] for t in T]; p.grid(q[::1 if s*x > 0 else -1], edge, 3)
        q = [(-a, s*b, z0-th), (a, s*b, z0-th), (a, s*b, z0), (-a, s*b, z0)]; p.quad(q[::1 if s < 0 else -1], edge, 3)
        if tile:
            for x in np.arange(-a+tile/2, a, tile):
                for t0, t1 in zip(T, T[1:]): p.cyl((x, s*b*(1-t0), f(t0)+.01), (x, s*b*(1-t1), f(t1)+.01), .045, col, 3, 5)
    return f
def rafters(p, a, b, z, n, white=True, y0=.0):
    for s in (-1, 1):
        for x in np.linspace(-a+.15, a-.15, n): beam(p, (x, s*(b-1.0), z+.16), (x, s*(b-.12), z), .07, .09, WOOD, 16); white and p.box((x, s*(b-.10), z), (.06, .03, .08), WHITE, 17)
# ---------------- 境内 ----------------
def hondo(hi):
    p = Part(); bv = .02 if hi else 0; fz = .82
    p.box((0, 0, .1), (22.6, 14.4, .34), "#8d8778", 10, .04 if hi else 0); p.box((0, 0, fz-.07), (21.4, 13.2, .14), "#6f5a48", 16, bv)      # 基壇と縁
    for x in np.linspace(-10.4, 10.4, 13 if hi else 5):
        for y in (-6.4, 6.4): p.box((x, y, .45), (.17, .17, .7), DARK, 16)
    for x in np.linspace(-10.4, 10.4, 2):
        for y in np.linspace(-4.5, 4.5, 4): p.box((x, y, .45), (.17, .17, .7), DARK, 16)
    p.box((0, 0, .45), (20, 12, .6), "#191411", 0); p.box((0, 0, 2.5), (20, 12, 3.3), "#54362a", 15)      # 胴
    for s in (-1, 1): p.box((0, s*6.01, 3.72), (19.9, .05, .62), "#d8d0ba", 17); p.box((s*10.01, 0, 3.72), (.05, 11.9, .62), "#d8d0ba", 17)      # 白壁の帯
    for z in (3.36, 4.08): p.box((0, 0, z), (20.24, 12.24, .13), DARK, 16, bv)
    p.box((0, 0, 3.05 if hi else 3.0), (20.12, 12.12, .1), DARK, 16)
    for x in np.linspace(-9.95, 9.95, 11):
        for y in (-6.05, 6.05): p.box((x, y, 2.5), (.2, .2, 3.3), DARK, 16, bv)
    for y in np.linspace(-3.6, 3.6, 4):
        for x in (-10.05, 10.05): p.box((x, y, 2.5), (.2, .2, 3.3), DARK, 16, bv)
    for a, b in ((-8.0, -4.3), (-1.95, -.75), (.75, 1.95), (4.9, 8.6)):      # 白い障子戸
        n = max(1, round((b-a)/1.2)); w = (b-a)/n
        for i in range(n):
            x = a+w*(i+.5); p.box((x, -6.07, 1.98), (w-.08, .05, 1.75), "#e9e4d4", 17)
            if hi: [p.box((x+q*w/2, -6.09, 1.98), (.05, .05, 1.85), DARK, 16) for q in (-.96, .96)]
        p.box(((a+b)/2, -6.08, 2.9), (b-a+.1, .07, .1), DARK, 16); p.box(((a+b)/2, -6.08, 1.06), (b-a+.1, .07, .1), DARK, 16)
    p.box((0, -6.06, 1.95), (1.4, .05, 1.8), "#140e0a", 0)
    if hi:
        for x in np.linspace(-.6, .6, 9): p.box((x, -6.1, 1.95), (.045, .05, 1.8), "#5a3d2a", 16)
        for z in np.linspace(1.15, 2.75, 7): p.box((0, -6.1, z), (1.35, .045, .035), "#5a3d2a", 16)
        for x in np.arange(-9.9, 9.9, .42):      # 板壁の目地
            if not any(a-.1 < x < b+.1 for a, b in ((-8, -4.3), (-1.95, 1.95), (4.9, 8.6))): p.box((x, -6.03, 2.1), (.025, .03, 2.4), "#2a1a12", 0)
        for x0, x1 in ((-3.4, -1.0), (1.0, 3.4)):      # 竹の低い柵
            for z in (1.05, 1.35): p.cyl((x0, -6.45, z), (x1, -6.45, z), .022, "#94804f", 16, 6)
            for x in np.arange(x0, x1+.01, .3): p.cyl((x, -6.45, fz), (x, -6.45, 1.5), .02, "#94804f", 16, 6)
    p.box((0, -6.35, fz+.32), (1.25, .5, .62), "#6d4425", 16, bv)      # 賽銭箱
    for i in range(3): p.box((0, -7.0-.42*(2-i)-.1, .12+.2*i), (3.0, .62+.0*i, .24), STONE, 10, bv)
    hiproof(p, 12.5, 8.4, 6.6, 4.5, 5.0, 15 if hi else 5, "#5f5550", COPD, .24, .42, .5, 20 if hi else 8, "#574d49" if hi else None)
    if hi:
        for s in (-1, 1):      # 垂木の木口
            for x in np.arange(-12, 12.01, .4): p.box((x, s*8.2, 4.27+.42*abs(x/12.5)**3), (.09, .3, .1), WOOD, 16); p.box((x, s*8.37, 4.27+.42*abs(x/12.5)**3), (.07, .03, .08), WHITE, 17)
            for y in np.arange(-8, 8.01, .4): p.box((s*12.3, y, 4.27+.42*abs(y/8.4)**3), (.3, .09, .1), WOOD, 16)
    p.box((0, 0, 9.62), (13.6, .62, .5), "#744636", 3, .05 if hi else 0); p.box((0, 0, 9.93), (13.9, .85, .14), COPD, 3, bv)
    for s in (-1, 1): p.box((s*6.95, 0, 9.75), (.3, .95, 1.1), COPD, 3, .06 if hi else 0)
    for x in (-3.7, 0, 3.7): crest(p, x, -.34, 9.5); crest(p, x, .34, 9.5, n=1)
    return p
def tgate(hi):
    """道沿いの瓦門: 門前の写真どおり、瓦の切妻・焦げ茶の柱・片開きの脇戸・石柱"""
    p = Part(); bv = .02 if hi else 0; p.box((0, 0, .03), (6.8, 4.2, .1), "#a39a88", 10)
    for s in (-1, 1): p.box((s*1.75, 0, 1.55), (.36, .36, 3.0), DARK, 16, bv); p.box((s*1.75, 1.35, 1.4), (.2, .2, 2.7), DARK, 16, bv); p.box((s*1.75, 0, .12), (.5, .5, .2), STONE, 10, bv); beam(p, (s*1.75, -1.2, 2.95), (s*1.75, 1.7, 2.95), .2, .24, DARK, 16)
    beam(p, (-3.0, 0, 2.95), (3.0, 0, 2.95), .3, .36, WOOD, 16, bv); beam(p, (-2.1, 0, 2.5), (2.1, 0, 2.5), .16, .22, WOOD, 16, bv)
    for s in (-1, 1): p.box((s*2.55, 0, 1.2), (1.2, .1, 2.1), "#6d5442" if s < 0 else WHITE, 15 if s < 0 else 17); p.box((s*2.55, 0, .16), (1.3, .24, .3), STONE, 10)
    if hi:
        for x in np.arange(-3.1, -1.98, .16): p.box((x, -.06, 1.2), (.02, .02, 2.05), "#3a2a20", 0)
        for x in (-.75, 0, .75):      # 車止め
            for d in (-.24, .24): p.cyl((x+d, .5, .05), (x+d, .5, .8), .024, "#3b3b3b", 4, 7)
            p.cyl((x-.24, .5, .8), (x+.24, .5, .8), .024, "#3b3b3b", 4, 7)
    for s in (-1, 1): p.box((s*1.42, .95, 1.35), (.07, 1.5, 2.2), "#5a4232", 15)      # 開いた扉
    gable(p, 3.5, 2.25, 3.25, 1.35, 5 if hi else 2, TILE, "#46484b", .16, .25, 2, .27 if hi else 0); rafters(p, 3.4, 2.2, 3.05, 18 if hi else 0, False)
    p.box((0, 0, 4.72), (6.9, .26, .34), TILE, 3, bv); p.cyl((-3.5, 0, 4.92), (3.5, 0, 4.92), .1, TILE, 3, 8)
    for s in (-1, 1): p.box((s*3.5, 0, 4.82), (.16, .42, .62), "#46484b", 3, .04 if hi else 0)
    p.box((1.75, -.21, 1.75), (.24, .05, 1.35), "#8a6638", 15)      # 門札
    p.box((-2.95, -1.7, 1.42), (.34, .34, 2.4), "#a7a294", 10, .03 if hi else 0); stones(p, [(-2.95, -1.7, .12)], .62, hi)
    stones(p, [(-4.3, -1.5, .2), (-5.0, -1.3, .15), (-4.7, -1.9, .1), (-5.6, -1.6, .1)], .5, hi); return p
def bell(hi):
    p = Part(); rnd = random.Random(2); p.box((0, 0, .32), (5.0, 5.0, .8), "#7d776a", 10); p.box((0, 0, .77), (5.1, 5.1, .1), "#a09880", 10, .03 if hi else 0)
    if hi:      # 切石積み
        for s in range(4):
            M = Matrix.Rotation(s*math.pi/2, 4, "Z")
            for r in range(2):
                x = -2.6+(.2*r)
                while x < 2.5: w = rnd.uniform(.4, .7); w = min(w, 2.6-x); p.box(M @ Vector((x+w/2, -2.54, .14+.36*r)), (w-.03, .16, .33) if s % 2 == 0 else (.16, w-.03, .33), rnd.choice(("#8b8475", "#7a7466", "#948d7c", "#6f6a5c")), 10, .035); x += w
    c = lambda s, t, z: Vector((s*(1.75-.13*z), t*(1.75-.13*z), .82+z))
    for s in (-1, 1):
        for t in (-1, 1): beam(p, c(s, t, 0), c(s, t, 3.0), .27, .27, "#5d4637", 16, .02 if hi else 0); p.box(c(s, t, .04), (.44, .44, .12), STONE, 10)
        for z in (.95, 2.45, 2.85): beam(p, c(-1.12, s, z), c(1.12, s, z), .11, .2, "#5d4637", 16); beam(p, c(s, -1.12, z), c(s, 1.12, z), .11, .2, "#5d4637", 16)
    beam(p, (-1.5, 0, 3.75), (1.5, 0, 3.75), .2, .24, WOOD, 16); p.cyl((0, 0, 3.4), (0, 0, 3.75), .04, "#2c3a35", 3, 6)
    p.lathe([(.36, 2.15), (.40, 2.17), (.40, 2.26), (.37, 2.3), (.355, 2.7), (.33, 3.05), (.25, 3.3), (.1, 3.4), (0, 3.42)], "#2f4640", 3, 24 if hi else 10); p.cyl((1.2, 0, 2.75), (2.4, 0, 2.75), .08, "#8a6a4c", 0, 8)
    if hi:
        for s in range(4):
            M = Matrix.Rotation(s*math.pi/2, 4, "Z")
            for x in np.arange(-2.6, 2.61, .3): beam(p, M @ Vector((x*.55, -1.5, 4.25)), M @ Vector((x, -2.95, 3.72)), .07, .09, WOOD, 16)
    hiproof(p, 3.55, 3.2, 1.0, 4.35, 2.75, 7 if hi else 3, "#7d6c52", "#7a6a50", .62, .12, .12, 10 if hi else 4, None, 19); p.box((0, 0, 7.15), (2.5, .55, .35), "#5f6b3c", 19, .1 if hi else 0)      # 茅葺と苔むした棟
    for x in (-.8, 0, .8): p.box((x, 0, 7.36), (.14, .8, .14), "#4a3b2c", 0)
    p.box((-1.2, -2.2, 1.2), (.08, .08, .8), DARK, 16); p.box((-1.2, -2.24, 1.75), (.5, .06, .55), "#6d4a38", 0); beam(p, (-1.55, -2.22, 2.0), (-1.2, -2.22, 2.16), .2, .04, "#9a8a70", 0); beam(p, (-1.2, -2.22, 2.16), (-.85, -2.22, 2.0), .2, .04, "#9a8a70", 0); return p
def graves(hi):
    """北条五代の墓: 苔むした二段の石壇に5基の角柱、竹の花立て"""
    p = Part(); rnd = random.Random(5); b = .03 if hi else 0; p.box((0, .3, -.75), (9.0, 2.6, 1.8), "#77745f", 10, b); p.box((0, .55, .2), (7.9, 1.9, .42), "#80805f", 10, b); p.box((0, 1.7, .1), (8.4, .5, 1.7), "#6a6a50", 10, b)
    for i in range(5):
        x = -3.0+1.5*i; p.box((x, .55, .5), (.86, .74, .22), "#85826f", 10, b); p.box((x, .55, .7), (.6, .55, .2), "#8d8a77", 10, b); p.box((x, .55, 1.48), (.36, .32, 1.4), rnd.choice(("#a19f8b", "#98988a", "#a5a58c")), 10, .035 if hi else 0); p.box((x, .02, .5), (.62, .28, .22), "#99958a", 10, b)
        for s in (-1, 1):
            q = x+s*.42; p.cyl((q, .1, .38), (q, .1, 1.02), .045, "#7f9a45", 0, 8 if hi else 5)
            if hi: [p.cyl((q, .1, 1.0), (q+rnd.uniform(-.16, .16), .1+rnd.uniform(-.12, .12), 1.0+rnd.uniform(.25, .55)), .014, "#4f7a34", 0, 4) for _ in range(6)]; [p.box((q+rnd.uniform(-.1, .1), .06+rnd.uniform(-.06, .06), 1.12+rnd.uniform(0, .14)), (.07, .07, .06), rnd.choice(("#e8d14a", "#e9e6ee", "#8a5fb0", "#d77a9a")), 0) for _ in range(4)]
    return p
def fence_wall(p, P, hi):
    """白壁の塀: 腰石・漆喰・瓦の笠木"""
    P = [np.array(q, float) for q in P]
    for a, b in zip(P, P[1:]):
        L = np.hypot(*(b-a)); n = max(1, int(L/4)); u = (b-a)/L; m = np.array([-u[1], u[0]])
        for i in range(n):
            q, r = a+(b-a)*i/n, a+(b-a)*(i+1)/n; z = min(gz(*q), gz(*r)); z1 = max(gz(*q), gz(*r)); beam(p, W(*q, z+.1), W(*r, z+.1), .5, .7, "#8b8778", 10); beam(p, W(*q, z1+1.1), W(*r, z1+1.1), .3, 1.4, WHITE, 17)
            for s in (-1, 1):
                e = [W(*(q+m*s*.42), z1+1.78), W(*(r+m*s*.42), z1+1.78), W(*r, z1+2.06), W(*q, z1+2.06)]; p.quad(e[::1 if s < 0 else -1], TILE, 3); f = [W(*(q+m*s*.42), z1+1.7), W(*(r+m*s*.42), z1+1.7), W(*(r+m*s*.42), z1+1.78), W(*(q+m*s*.42), z1+1.78)]; p.quad(f[::1 if s < 0 else -1], "#46484b", 3)
                if hi: [p.cyl(W(*(q+u*t+m*s*.43), z1+1.79), W(*(q+u*t), z1+2.07), .04, TILE, 3, 5) for t in np.arange(.14, L/n, .28)]
            beam(p, W(*q, z1+1.7), W(*r, z1+1.7), .8, .05, "#3c3d3f", 0); p.cyl(W(*q, z1+2.12), W(*r, z1+2.12), .085, TILE, 3, 7)
def precinct(hi):
    p = Part(); p.merge(hondo(hi), place("hondo")); p.merge(F.hondo_fine(hi), place("hondo")); p.merge(F.tgate_fine(hi), place("tgate")); p.merge(F.bell_fine(hi), place("bell")); p.merge(tgate(hi), place("tgate")); p.merge(bell(hi), place("bell")); p.merge(graves(hi), place("grave", 1.55)); 
    M = place("grave", 0); R = Matrix.Rotation(math.radians(S["grave"][2]), 4, "Z")
    for i in range(6):      # 墓前の敷石
        for s in (-1, 0, 1): q = M @ Vector((s*.56, -1.4-.62*i, 0)); p.box((q.x, q.y, gz(q.x+O[0], q.y+O[1])+.02), (.53, .58, .16), ("#9a9682", "#8d8a78", "#a29e8c")[(i+s) % 3], 10, .02 if hi else 0, 1, R)
    fence_wall(p, S["wallw"], hi); fence_wall(p, S["walle"], hi); rnd = random.Random(9)
    a, b = np.array([12.2, -350.]), np.array([-4.8, -341.6])      # 門から本堂への敷石
    c = np.array([9.5, -343.]); L = [a+(c-a)*t for t in np.linspace(0, 1, 13)]+[c+(b-c)*t for t in np.linspace(.05, 1, 24)]
    for q in L: p.box(W(*q, gz(*q)+.03), (.52*rnd.uniform(.85, 1.1), .5, .1), rnd.choice(("#8f8c80", "#7f7c72", "#9b978a")), 10, .02 if hi else 0, 1, Matrix.Rotation(rnd.uniform(-.2, .2), 4, "Z"))
    for x in np.arange(2.0, 7.6, .45):      # 四つ目垣
        z = gz(x, -346.5); p.cyl(W(x, -346.5, z), W(x, -346.5, z+1.05), .028, "#8f8456", 16, 7 if hi else 4)
    for h in (.3, .6, .9): p.cyl(W(1.9, -346.5, gz(2, -346.5)+h), W(7.6, -346.5, gz(7, -346.5)+h), .024, "#8f8456", 16, 7 if hi else 4)
    stones(p, [W(x, y, gz(x, y)+.1) for x, y in ((-14.5, -315), (-13, -316.2), (-11.6, -315.2), (-9.5, -316), (-7.8, -317.4), (-16.2, -317.2), (-12.2, -318.4), (-5.6, -316.4), (-10.6, -317.8))], .75, hi)
    for x, y in ((9.2, -345.4), (-3.4, -343.4), (-25.5, -326.4)): p.merge(F.lantern(hi), Matrix.Translation(W(x, y, gz(x, y)-.05)))
    p.merge(F.basin(hi), Matrix.Translation(W(8.4, -341.6, gz(8.4, -341.6)-.05))); p.merge(F.stupa(hi), Matrix.Translation(W(-23.3, -323.6, gz(-23.3, -323.6)-.03))); p.merge(F.stupa(hi), Matrix.Translation(W(-22.3, -324.0, gz(-22.3, -324.0)-.03)))
    p.merge(F.notice(hi, 1.1), Matrix.Translation(W(17.4, -351.4, gz(17.4, -351.4)-.05)) @ Matrix.Rotation(-.9, 4, "Z")); F.garden(p, W, gz, hi)
    if hi: F.wall_tiles(p, S["wallw"], W, gz); F.wall_tiles(p, S["walle"], W, gz); F.leaves(p, [(-14, -350, 5), (3, -350, 3), (-26, -327, 3), (22, -350, 3), (0, -343, 4)], W, gz, 420, 2)
    return p
# ---------------- 惣門と参道 ----------------
def gate(hi):
    """惣門: 銅板葺きの切妻、金湯山の額、緑青の柱根、両脇の板塀"""
    p = Part(); bv = .025 if hi else 0; p.box((0, .1, .06), (6.2, 3.6, .22), "#8b8675", 10, .03 if hi else 0)
    for s in (-1, 1):
        p.box((s*1.95, -.2, 1.85), (.42, .36, 3.4), DARK, 16, bv); p.box((s*1.95, 1.35, 1.6), (.28, .28, 2.9), DARK, 16, bv)
        for y in (-.2, 1.35): p.box((s*1.95, y, .4), (.46, .4, .5), VERD, 3, bv)
        beam(p, (s*1.95, -1.4, 3.28), (s*1.95, 2.0, 3.28), .22, .3, WOOD, 16, bv); p.box((s*1.55, .62, 1.6), (.08, 1.5, 2.7), "#3d2a20", 15)      # 内へ開いた板戸
        x = s*3.75; p.box((x, 0, .0), (3.1, .34, 1.4), STONE, 10, bv); p.box((x, 0, 1.4), (3.0, .1, 1.45), "#4b3126", 15); p.box((x, 0, 2.38), (3.0, .05, .25), "#201612", 0)
        for z in (.72, 2.16, 2.52): p.box((x, 0, z), (3.1, .17, .1), DARK, 16)
        for q in (2.3, 3.75, 5.2): p.box((s*q, 0, 1.55), (.17, .2, 2.0), DARK, 16, bv)
        if hi: [p.box((s*q, y, 1.4), (.02, .02, 1.4), "#2e1c14", 0) for q in np.arange(2.45, 5.2, .22) for y in (-.06, .06)]; [p.box((s*q, 0, 2.38), (.05, .12, .26), "#4b3126", 15) for q in np.arange(2.45, 5.2, .3)]
        o = Part(); gable(o, 1.6, .62, 0, .3, 2, COPPER, COPD, .07, .1); p.merge(o, Matrix.Translation((x+s*.05, 0, 2.66)))
    beam(p, (-2.75, -.2, 3.3), (2.75, -.2, 3.3), .34, .42, WOOD, 16, bv); beam(p, (-2.3, 1.35, 3.1), (2.3, 1.35, 3.1), .22, .28, WOOD, 16, bv); beam(p, (-2.1, -.2, .22), (2.1, -.2, .22), .2, .16, DARK, 16)
    p.box((0, -.52, 3.62), (1.75, .1, .62), GOLD, 3, bv); p.box((0, -.58, 3.62), (1.6, .05, .48), "#3a2418", 0)      # 額(文字は看板として重ねる)
    if hi:
        for s in (-1, 1):
            for x in np.linspace(-3.6, 3.6, 28): beam(p, (x, .55+s*1.5, 4.1), (x, .55+s*2.65, 3.82), .07, .09, WOOD, 16); p.box((x, .55+s*2.67, 3.82), (.06, .03, .08), WHITE, 17)
    o = Part(); gable(o, 3.8, 2.85, 4.02, 2.1, 9 if hi else 3, "#5d5656", COPD, .2, .5, 2, 0, 18); o.box((0, 0, 6.3), (6.9, .42, .5), "#4a3a34", 3, .04 if hi else 0); o.box((0, 0, 6.6), (7.2, .62, .12), "#5d5656", 3, bv)
    for s in (-1, 1): o.box((s*3.5, 0, 6.42), (.26, .7, .85), "#4a3a34", 3, .06 if hi else 0); crest(o, s*1.7, -.24, 6.2); crest(o, s*1.7, .24, 6.2, n=1)
    p.merge(o, Matrix.Translation((0, .55, 0))); return p
def approach(hi):
    p = Part(); rnd = random.Random(12); M = place("gate"); p.merge(gate(hi), M); c = np.array(S["gate"][:2]); a = math.radians(S["gate"][2]); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); R = Matrix.Rotation(a, 4, "Z")
    at = lambda s, t: c+u*s+v*t
    def blk(s, t, d, col, h, r=0, bev=.02): q = at(s, t); p.box(W(*q, gz(*q)+h), d, col, 10, bev if hi else 0, 1, R @ Matrix.Rotation(r, 4, "Z"))
    ST = ("#77756d", "#6b6a63", "#85827a", "#7c7a70")
    for t in np.arange(2.45, 29, .8 if hi else 2.4):      # 苔の参道
        for s in np.arange(-3.25, 3.2, .8125 if hi else 3.25): w, d = (.8125, .8) if hi else (3.25, 2.4); Q = [at(s+a_, t+b_) for a_, b_ in ((0, 0), (w, 0), (w, d), (0, d))]; p.quad([W(*q, gz(*q)+.035) for q in Q], "#6a7038", 20)
    for t in np.arange(2.7, 30, .66): blk(rnd.uniform(-.04, .04), t, (.56, .58, .12), rnd.choice(ST), .02, rnd.uniform(-.05, .05))      # 参道の飛び石
    for t in np.arange(-6.8, -1.9, .66): blk(0, t, (.56, .58, .12), rnd.choice(ST), .02)
    for t in (2.9, 8.2, 14.6, 22, 29.6):
        for s in np.arange(-3.2, 3.3, .8): blk(s, t, (.78, .3, .26), rnd.choice(("#6f6d5c", "#7b7966", "#65654f")), .02)
    for sd in (-1, 1):      # 両脇の縁石
        for t in np.arange(2.4, 30, .72): blk(sd*3.4, t, (.3, .7*rnd.uniform(.9, 1), .42), rnd.choice(("#6f6d5c", "#7b7966", "#65654f", "#83806f")), .1, rnd.uniform(-.06, .06), .04)
        blk(sd*.95, -3.0, (.3, .3, 1.0), "#7c7a6c", .5, 0, .06)      # 石柱
    q = at(3.3, -2.6); z = gz(*q); N = Matrix.Translation(W(*q, z)); p.box(W(*q, z+.12), (.5, .5, .28), STONE, 10, .03 if hi else 0); p.lathe([(.17, .25), (.2, .4), (.17, .75), (.21, 1.0), (.17, 1.15), (.09, 1.2), (.12, 1.28), (.13, 1.38), (.1, 1.5), (0, 1.54)], "#a3a294", 10, 12 if hi else 7, N)      # 石仏
    q = at(-3.5, -2.4); z = gz(*q); p.cyl(W(*q, z), W(*q, z+1.3), .035, "#3a3a38", 3, 6); p.box(W(*q, z+1.6), (.62, .05, .72), "#7c4a3a", 0, 0, 1, R); p.box(W(*q, z+2.02), (.8, .2, .08), "#5a2f26", 0, 0, 1, R)      # 案内板
    n = 7; q0, q1 = at(0, -9.9), at(0, -6.9); zt, zb = gz(*q0), gz(*q1)      # 県道側の石段
    for i in range(n): q = q0+(q1-q0)*(i+.5)/n; h = zt+(zb-zt)*(i+1)/n; p.box(W(*q, h-.12), (3.9, 3.0/n+.06, .4), "#8f8c80", 10, .02 if hi else 0, 1, R)
    for sd in (-1, 1): e0, e1 = at(sd*2.05, -9.9), at(sd*2.05, -6.9); beam(p, W(*e0, zt+.12), W(*e1, zb+.12), .3, .45, "#a19c8c", 10, .02 if hi else 0); [p.cyl(W(*(e0+(e1-e0)*t), zt+(zb-zt)*t), W(*(e0+(e1-e0)*t), zt+(zb-zt)*t+.95), .025, "#33302c", 3, 6) for t in (0, .5, 1)]; p.cyl(W(*e0, zt+.95), W(*e1, zb+.95), .03, "#33302c", 3, 6)
    # 石畳の道
    P = np.array(S["lane"]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; pt = lambda d: np.array([np.interp(d, s, P[:, 0]), np.interp(d, s, P[:, 1])]); hw = 2.45; ds, dw = (.5, .35) if hi else (2.5, 2.45); D = np.arange(0, s[-1], ds); C = ("#8d8a86", "#85837f", "#95918b", "#7e7c79", "#8a8580")
    def pq(d, w): q = pt(d); e = pt(min(d+.8, s[-1]))-pt(max(d-.8, 0)); e /= np.hypot(*e); q = q+np.array([-e[1], e[0]])*w; return W(*q, max(gz(q[0]+a_, q[1]+b_) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1))+.07)
    for i, d in enumerate(D):
        d1 = min(d+ds, s[-1])
        for k, w in enumerate(np.arange(-hw, hw-.01, dw)): o = ds/2*(k % 2) if hi else 0; d0, d2 = min(d+o if i else 0, s[-1]), min(d1+o, s[-1]); d2-d0 > .02 and p.quad([pq(d0, w+dw), pq(d0, w), pq(d2, w), pq(d2, w+dw)][::-1], rnd.choice(C) if hi else C[0], 10)
    for sd in (-1, 1):
        for d in np.arange(0, s[-1]-1, 1.0 if hi else 3): beam(p, pq(d, sd*2.56)+Vector((0, 0, .02)), pq(min(d+(1.0 if hi else 3), s[-1]), sd*2.56)+Vector((0, 0, .02)), .18, .22, "#97938a", 10)
    def iron(A, B, h=1.15):      # 黒い鉄柵
        A, B = np.array(A, float), np.array(B, float); L = np.hypot(*(B-A)); f = lambda t, z: W(*(A+(B-A)*t), gz(*(A+(B-A)*t))+z); m = max(1, int(L/2))
        for i in range(m+1): p.cyl(f(i/m, 0), f(i/m, h+.08), .035, "#26272a", 3, 7 if hi else 4)
        for i in range(m): [p.cyl(f(i/m, z), f((i+1)/m, z), .02, "#26272a", 3, 6 if hi else 4) for z in (.15, h)]
        if hi: [p.cyl(f(t, .15), f(t, h), .01, "#26272a", 3, 4) for t in np.arange(.15/L, 1, .15/L)]
    iron((33.0, -396.5), (36.6, -406.8)); iron((36.6, -406.8), (46, -405.2))
    q = (38.6, -401.5); z = gz(*q); N = Matrix.Translation(W(*q, z)) @ Matrix.Rotation(.3, 4, "Z"); o = Part()      # 白壁の小堂
    o.box((0, 0, .2), (2.6, 2.4, .4), STONE, 10, .03 if hi else 0); o.box((0, 0, 1.3), (2.0, 1.8, 1.9), WHITE, 17); o.box((-1.01, 0, 1.2), (.04, .7, 1.3), "#4b3c30", 0); gable(o, 1.55, 1.45, 2.2, .85, 3 if hi else 1, TILE, "#46484b", .1, .2, 1, .25 if hi else 0); o.box((0, 0, 3.12), (3.1, .2, .2), TILE, 3); p.merge(o, N)
    q = (40.6, -404.4); z = gz(*q); stones(p, [W(q[0]+x, q[1]+y, z+.1) for x, y in ((0, 0), (.8, .2), (-.8, .1), (.3, .6))], .75, hi); p.box(W(*q, z+1.75), (.95, .32, 2.7), "#6d6a63", 10, .07 if hi else 0, 2, Matrix.Rotation(.2, 4, "Z"))      # 石碑
    # 稲荷と赤いのぼり、ベンチ
    o = Part(); o.box((0, 0, .15), (2.1, 1.9, .3), STONE, 10, .02 if hi else 0); o.box((0, .1, 1.15), (1.3, 1.1, 1.7), "#7c3b2a", 0); o.box((0, -.47, 1.1), (.8, .04, 1.2), "#3b2018", 0)
    for sx in (-.72, .72): o.box((sx, -.75, 1.1), (.11, .11, 1.7), "#8e3427", 0)
    gable(o, 1.15, 1.2, 2.0, .7, 4 if hi else 2, "#5a4a42", "#8e3427", .1, .35); p.merge(o, place("inari"))
    for i in range(4): x, y = 8.6+.9*i, -381.0-.35*i; z = gz(x, y); p.cyl(W(x, y, z), W(x, y, z+2.0), .018, "#d8d8d4", 3, 5); p.box(W(x+.22, y, z+1.25), (.4, .02, 1.35), "#b5271f", 0)
    for x, y, a_ in ((9.3, -370.6, .1), (10.6, -376.4, 1.35)): p.merge(F.bench(hi), Matrix.Translation(W(x, y, gz(x, y))) @ Matrix.Rotation(a_, 4, "Z"))      # 水色のベンチ
    for sd in (-1, 1): q = at(sd*4.6, 4.2); p.merge(F.lantern(hi), Matrix.Translation(W(*q, gz(*q)-.05)))
    q = (15.2, -372.2); p.merge(F.notice(hi), Matrix.Translation(W(*q, gz(*q)-.05)) @ Matrix.Rotation(1.5, 4, "Z"))
    if hi: F.leaves(p, [(*at(s_, t_), 2.4) for s_ in (-4, 0, 4) for t_ in (4, 10, 17, 24)]+[(24.5, -372, 2.2), (28, -384, 2.2)], W, gz, 520)
    for d, w in ((9, 2.95), (27, -2.95), (41, 2.95)):      # 灯柱
        q = pq(d, w); p.cyl(q, q+Vector((0, 0, 3.7)), .06, "#4d6478", 3, 10 if hi else 6); p.lathe([(.12, 3.7), (.2, 4.05), (.24, 4.08), (0, 4.24)], "#f1e6c8", 9, 8, Matrix.Translation(q))
    q = pq(33, 3.1); p.box(q+Vector((0, 0, .65)), (.5, .4, 1.3), "#1f6a57", 3, .02 if hi else 0); return p
# ---------------- 墓地 ----------------
def cemetery(hi):
    p = Part(); rnd = random.Random(1590); from mathutils.geometry import intersect_point_tri_2d as I; P = [(-66, -361), (-34, -359), (-32, -341), (-45, -319), (-60, -318), (-69, -340)]
    ins = lambda x, y: any(I(Vector((x, y)), Vector(P[0]), Vector(P[i]), Vector(P[i+1])) for i in range(1, 5))
    for y in np.arange(-359.5, -318, 2.75):
        for x in np.arange(-68, -32, 1.8):
            if ins(x, y) and rnd.random() < .86 and abs(x+50) > .9: F.tomb(p, x+rnd.uniform(-.06, .06), y+rnd.uniform(-.08, .08), W, gz, rnd, hi)
    return p
JOBS = {"sj1": precinct, "sj2": approach, "sj3": cemetery}
