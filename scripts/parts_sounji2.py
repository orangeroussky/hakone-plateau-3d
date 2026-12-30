"""早雲寺の細部。形は一般的な寺の造作による推定を含む(灯籠・手水鉢・掲示板・供養塔の位置と形は推定)"""
from parts_lib import *
from parts_bridge import beam, stones
import random
WD, GR, RED = "#4a3022", "#8f8b7e", "#b5271f"
RZ = lambda a: Matrix.Rotation(a, 4, "Z")
def at(p, o, x, y, z, a=0): p.merge(o, Matrix.Translation((x, y, z)) @ RZ(a))
def bench(hi):
    """水色のベンチ: 座板3枚・背板2枚・鉄の脚"""
    p = Part(); b = .008 if hi else 0; C = "#4b8fb4"
    for y in (-.15, 0, .15): p.box((0, y, .43), (1.72, .13, .035), C, 16, b)
    for z in (.62, .78): p.box((0, .27+(z-.62)*.22, z), (1.72, .03, .12), C, 16, b, 2, Matrix.Rotation(-.2, 4, "X"))
    for x in (-.68, .68):
        beam(p, (x, -.2, 0), (x, -.16, .41), .05, .03, "#3d4246", 3); beam(p, (x, .24, 0), (x, .2, .41), .05, .03, "#3d4246", 3); beam(p, (x, -.19, .4), (x, .22, .4), .05, .03, "#3d4246", 3); beam(p, (x, .2, .4), (x, .32, .86), .05, .03, "#3d4246", 3)
        if hi: [p.cyl((x, y, .447), (x, y, .453), .011, "#c9cdd0", 4, 6) for y in (-.15, 0, .15)]
    return p
def lantern(hi):
    """石灯籠(春日型)"""
    p = Part(); n = 6; S = 20 if hi else 8
    p.lathe([(.42, 0), (.42, .12), (.36, .18), (.24, .24), (.17, .3), (.16, .62), (.19, .66), (.19, .72), (.16, .76), (.16, 1.12), (.2, 1.18), (.34, 1.28), (.36, 1.38), (.3, 1.4)], GR, 10, S); M = RZ(.3)
    p.lathe([(.24, 1.4), (.24, 1.74)], GR, 10, n, M); p.lathe([(.5, 1.74), (.52, 1.8), (.3, 1.93), (.12, 2.02), (.1, 2.05)], "#86836f", 10, n, M); p.lathe([(.08, 2.04), (.13, 2.09), (.13, 2.16), (.07, 2.25), (0, 2.3)], GR, 10, S)
    if hi:
        for k in range(6): a = .3+math.pi/6+k*math.pi/3; p.box((.205*math.cos(a), .205*math.sin(a), 1.57), (.02, .15, .2), "#231f19", 0, 0, 1, RZ(a))
    return p
def basin(hi):
    """手水鉢: 自然石に丸い水穴、竹の筧と柄杓"""
    p = Part(); p.lathe([(.36, -.05), (.44, .08), (.47, .3), (.44, .52), (.38, .68), (.35, .74), (.3, .76), (.26, .74), (.25, .62)], "#807c70", 10, 20 if hi else 8); p.lathe([(.25, .69), (0, .69)], "#1d2a2a", 4, 16 if hi else 8)
    p.cyl((.55, .3, 0), (.55, .3, 1.15), .045, "#8f8b56", 16, 8); p.cyl((.6, .33, 1.05), (.12, .06, .94), .03, "#8f8b56", 16, 8); p.cyl((-.42, .12, .79), (.42, -.12, .79), .012, "#b49a62", 16, 6); p.cyl((-.42, .12, .76), (-.42, .12, .86), .05, "#b49a62", 16, 10)
    stones(p, [(.7*math.cos(a), .7*math.sin(a), .05) for a in np.arange(0, 6.2, .6)], .2, hi); return p
def notice(hi, w=1.5):
    """屋根付きの掲示板"""
    p = Part(); b = .01 if hi else 0
    for s in (-1, 1): p.box((s*w/2, 0, 1.0), (.09, .09, 2.0), WD, 15, b); p.quad([(-w/2-.2, s*.32, 1.98), (w/2+.2, s*.32, 1.98), (w/2+.2, 0, 2.2), (-w/2-.2, 0, 2.2)][::1 if s < 0 else -1], "#5d534e", 18)
    p.box((0, 0, 1.38), (w, .05, .92), "#cfc7b2", 17); p.box((0, 0, 2.2), (w+.44, .08, .07), "#4a3f3a", 3)
    for z in (.9, 1.86): p.box((0, 0, z), (w, .08, .07), WD, 16, b)
    if hi:
        r = random.Random(3)
        for x in np.arange(-w/2+.22, w/2-.1, .36): h = r.uniform(.42, .62); p.box((x, 0, 1.42+r.uniform(-.06, .06)), (.27, .066, h), r.choice(("#e9e5d8", "#dfe3df", "#e6d9b8")), 3); [p.box((x+k, 0, 1.44), (.012, .074, h*.72), "#3a3733", 3) for k in (-.07, -.02, .03, .08)]
    return p
def stupa(hi):
    """五輪塔"""
    p = Part(); S = 16 if hi else 8; p.box((0, 0, .12), (.72, .72, .24), GR, 10, .02 if hi else 0); p.box((0, 0, .42), (.46, .46, .38), "#99958a", 10, .015 if hi else 0); p.lathe([(.16, .61), (.25, .7), (.27, .82), (.22, .95), (.14, 1.0)], "#8b887a", 10, S)
    p.lathe([(.4, 1.0), (.42, 1.07), (.16, 1.24), (.14, 1.26)], "#94907f", 10, 4, RZ(math.pi/4)); p.lathe([(.1, 1.25), (.17, 1.32), (.17, 1.36), (.1, 1.38), (.14, 1.46), (.12, 1.54), (0, 1.63)], GR, 10, S); return p
def hondo_fine(hi):
    """本堂の細部: 障子の桟・肘木・縁板の目地・賽銭箱の桟・雨落ちの玉石溝・床下の格子"""
    p = Part()
    if not hi: return p
    for a, b in ((-8.0, -4.3), (-1.95, -.75), (.75, 1.95), (4.9, 8.6)):
        for x in np.arange(a+.2, b-.05, .2): p.box((x, -6.1, 1.98), (.016, .02, 1.72), "#8b7a62", 16)
        for z in np.arange(1.35, 2.8, .29): p.box(((a+b)/2, -6.1, z), (b-a-.06, .02, .016), "#8b7a62", 16)
        p.box(((a+b)/2, -6.1, 1.2), (b-a-.06, .03, .28), "#54362a", 15)
    for x in np.linspace(-9.95, 9.95, 11):
        for y in (-6.1, 6.1): p.box((x, y, 4.2), (.62, .24, .13), "#3a271c", 16, .03); p.box((x, y*1.02, 4.31), (.95, .2, .1), "#3a271c", 16, .02)
    for x in np.arange(-10.6, 10.65, .5): p.box((x, -6.28, .824), (.012, .62, .006), "#2c1f17", 0)
    for y in np.arange(-6.5, 6.5, .5): [p.box((s*10.35, y, .824), (.66, .012, .006), "#2c1f17", 0) for s in (-1, 1)]
    for x in np.arange(-9.8, 9.8, .17): p.box((x, -6.02, .46), (.05, .03, .58), "#33231a", 0)
    for i in range(9): p.box((-.5+i*.125, -6.35, 1.47), (.05, .44, .03), "#4c2e1a", 16)
    p.box((0, -6.61, 1.17), (.5, .015, .22), "#c79a3a", 3); p.box((0, -6.62, 1.17), (.42, .01, .15), "#4c2e1a", 16)
    r = random.Random(6)      # 雨落ち: 縁石と玉石
    for s in (-1, 1): p.box((0, s*8.5, .02), (25.0, .5, .1), "#5f5c52", 10); p.box((s*12.6, 0, .02), (.5, 17.4, .1), "#5f5c52", 10); [p.box((x, s*8.82, .05), (.88, .14, .16), r.choice(("#8f8b7c", "#7d796c")), 10, .02) for x in np.arange(-12.6, 12.7, .92)]
    stones(p, [(x+r.uniform(-.1, .1), s*8.5+r.uniform(-.18, .18), .07) for s in (-1, 1) for x in np.arange(-12.2, 12.3, .27)], .085, hi, ("#8b8a86", "#a19f98", "#6f6e6b", "#b5b2a8")); return p
def eave_tiles(p, a, b, z, n, col="#4c4f52"):
    """軒先の丸瓦の小口"""
    for s in (-1, 1): [p.cyl((x, s*(b+.03), z), (x, s*(b-.06), z+.01), .062, col, 3, 8) for x in np.arange(-a+n/2, a, n)]
def tgate_fine(hi):
    p = Part()
    if not hi: return p
    eave_tiles(p, 3.5, 2.25, 3.26, .27)
    for s in (-1, 1):
        for z in (.5, 1.35, 2.2): p.box((s*1.375, .95, z), (.03, 1.46, .1), "#4a3527", 16, .006); [p.lathe([(.028, 0), (.024, .012), (0, .02)], "#2b2b2c", 4, 8, Matrix.Translation((s*1.36, y, z)) @ Matrix.Rotation(-s*math.pi/2, 4, "Y")) for y in np.arange(.35, 1.6, .24)]
        p.box((s*2.55, -.07, 2.28), (1.3, .06, .1), "#2e1f17", 16); p.box((s*3.16, 0, 1.25), (.14, .16, 2.2), "#2e1f17", 16, .012); p.lathe([(.0, 0), (.2, .02), (.2, .06), (.12, .09), (0, .1)], "#46484b", 3, 14, Matrix.Translation((s*3.6, 0, 4.86)) @ Matrix.Rotation(s*math.pi/2, 4, "Y"))
    for x in (-1.0, 0, 1.0): p.box((x, 0, 2.72), (.3, .2, .22), "#3a271c", 16, .03)      # 蟇股
    p.box((0, -.13, .1), (3.2, .16, .12), "#5a4334", 16, .01); return p
def bell_fine(hi):
    """梵鐘の帯と乳、撞木の縄、石段"""
    p = Part(); C = "#35504a"
    for i in range(3): p.box((0, -2.75-.28*i, .57-.2*i), (1.3, .34, .22), "#857f70", 10, .025 if hi else 0)
    if not hi: return p
    for z, r in ((2.42, .372), (2.72, .357), (3.02, .336)): p.lathe([(r, z), (r+.012, z+.012), (r, z+.03)], C, 3, 24)
    for k in range(4):
        a = k*math.pi/2+.3; p.box((.352*math.cos(a), .352*math.sin(a), 2.72), (.02, .05, .8), C, 3, 0, 1, RZ(a))
        for i in range(4):
            for j in range(3): b = a+.28+i*.24; p.lathe([(.017, 0), (.015, .018), (0, .026)], C, 3, 6, Matrix.Translation(((.345-.02*j)*math.cos(b), (.345-.02*j)*math.sin(b), 2.8+.085*j)) @ RZ(b) @ Matrix.Rotation(math.pi/2, 4, "Y"))
    p.lathe([(.075, 0), (.075, .012), (0, .018)], "#4d6b62", 3, 14, Matrix.Translation((.375, 0, 2.52)) @ Matrix.Rotation(math.pi/2, 4, "Y"))
    for x in (1.4, 2.15): [p.cyl((x, s*.02, 2.8), (x, s*.35, 3.7), .012, "#a8946a", 0, 5) for s in (-1, 1)]
    p.cyl((1.28, 0, 2.72), (1.28, 0, 1.75), .014, "#a8946a", 0, 5); p.cyl((1.2, 0, 2.75), (1.3, 0, 2.75), .09, "#6f5238", 16, 10); return p
def wall_tiles(p, P, W, gz):
    P = [np.array(q, float) for q in P]
    for a, b in zip(P, P[1:]):
        L = np.hypot(*(b-a)); n = max(1, int(L/4)); u = (b-a)/L; m = np.array([-u[1], u[0]])
        for i in range(n):
            q, r = a+(b-a)*i/n, a+(b-a)*(i+1)/n; z1 = max(gz(*q), gz(*r))
            for t in np.arange(.14, L/n, .28):
                for s in (-1, 1): p.cyl(W(*(q+u*t+m*s*.45), z1+1.8), W(*(q+u*t+m*s*.36), z1+1.82), .052, "#4c4f52", 3, 7)
            for s in (-1, 1): beam(p, W(*(q+m*s*.155), z1+1.62), W(*(r+m*s*.155), z1+1.62), .05, .1, "#3a271c", 16)
def leaves(p, pts, W, gz, n, seed=1):
    """落ち葉"""
    r = random.Random(seed); C = ("#8a5a24", "#a87a2e", "#6f4a22", "#94401f", "#7d7a33")
    for _ in range(n):
        x, y, s = r.choice(pts); x += r.gauss(0, s); y += r.gauss(0, s); a = r.uniform(0, 6.28); l = r.uniform(.035, .075); c, d = l*math.cos(a), l*math.sin(a); z = gz(x, y)+.055
        p.quad([W(x-c, y-d, z), W(x+d*.5, y-c*.5, z+.012), W(x+c, y+d, z+.004), W(x-d*.5, y+c*.5, z+.016)], r.choice(C), 3)
def garden(p, W, gz, hi):
    """本堂裏の枯山水: 砂紋の庭と苔の島(石の数と形は推定)"""
    zc = max(gz(x, y) for x in (-17, -10.8, -4) for y in (-319, -316.6, -314.5))+.05; n = 28 if hi else 14; E = [(-10.8+7.6*math.cos(a), -316.7+2.5*math.sin(a)) for a in np.linspace(0, 2*math.pi, n, endpoint=False)]
    c = W(-10.8, -316.7, zc)
    for q, r in zip(E, E[1:]+E[:1]): p.quad([c, W(*q, zc), W(*r, zc)], "#b9b4a4", 21); beam(p, W(*q, zc-.06), W(*r, zc-.06), .16, .26, "#7b776a", 10)
    for x, y, rx, ry, h in ((-14.4, -316.4, 1.5, .9, .32), (-9.2, -316.0, 1.2, .75, .26), (-6.2, -317.3, .9, .6, .2)):
        p.lathe([(1, 0), (.86, h*.6), (.5, h*.95), (0, h)], "#5f6b34", 20, 18 if hi else 9, Matrix.Translation(W(x, y, zc-.01)) @ Matrix.Diagonal((rx, ry, 1, 1))); stones(p, [W(x-rx*.25, y, zc+h+.1), W(x+rx*.35, y+.15, zc+h*.8)], .55*ry+.12, hi)
def tomb(p, x, y, W, gz, r, hi):
    """墓1基: 外柵・砂利・台石・竿石(文字の彫り)・花立て・香炉・卒塔婆"""
    z = gz(x, y); C = r.choice(("#8f8f8c", "#a3a29c", "#6d6e71", "#a9a79f", "#55575b", "#9a968a")); b = .015 if hi else 0; q = lambda dx, dy, dz: W(x+dx, y+dy, z+dz); K = "#8b897f"; pol = 14 if r.random() < .35 else 10
    if hi:
        p.box(q(0, 0, .02), (1.3, 1.55, .16), "#9d9a90", 10)
        for s in (-1, 1): p.box(q(s*.66, 0, .12), (.13, 1.68, .34), K, 10)
        p.box(q(0, .78, .12), (1.45, .13, .34), K, 10); [p.box(q(s*.46, -.78, .12), (.5, .13, .34), K, 10) for s in (-1, 1)]
    else: p.box(q(0, 0, .1), (1.45, 1.7, .36), K, 10)
    k = r.random()
    if k < .08: p.merge(stupa(hi), Matrix.Translation(q(0, .28, .1))); return
    p.box(q(0, .3, .3), (.8, .76, .26), C, pol, b, 1); p.box(q(0, .3, .53), (.58, .56, .22), C, pol, b, 1)
    if k < .2: p.box(q(0, .3, .88), (.78, .24, .5), C, pol, .03 if hi else 0); g = (.44, .3, .175, .9)      # 洋型
    else: h = r.uniform(.62, .88); p.box(q(0, .3, .64+h/2), (.31, .31, h), C, pol, .02 if hi else 0, 1); g = (.075, h*.72, .152, .64+h*.52)
    if hi:
        v_ = k >= .2; n_ = 5 if v_ else 4; D_ = "#5d5c58" if C[1] > "7" else "#a8a59b"; Y = y+.3-g[2]-.004      # 彫り文字: 1字を数本の線で
        for i in range(n_):
            cx_, cz_, h_ = (x, g[3]+(2-i)*g[1]/5, g[1]*.075) if v_ else (x+(i-1.5)*.13, g[3], .042)
            for a_, b_, c_, d_ in [(-1, 1, t-.09, t+.09) for t in r.sample((-.9, -.45, 0, .45, .9), 3)]+[(t-.1, t+.1, -1, 1) for t in r.sample((-.8, -.3, .3, .8), 1)]: p.quad([W(cx_+a_*h_, Y, z+cz_+c_*h_), W(cx_+b_*h_, Y, z+cz_+c_*h_), W(cx_+b_*h_, Y, z+cz_+d_*h_), W(cx_+a_*h_, Y, z+cz_+d_*h_)], D_, 3)
        for s in (-1, 1):
            p.cyl(q(s*.29, -.16, .42), q(s*.29, -.16, .62), .04, C, 10, 7); f = r.random() < .55
            if f: [p.cyl(q(s*.29, -.16, .6), q(s*.29+r.uniform(-.1, .1), -.16+r.uniform(-.08, .08), r.uniform(.78, .92)), .009, "#4f7a34", 0, 3) for _ in range(3)]; [p.box(q(s*.29+r.uniform(-.07, .07), -.16+r.uniform(-.06, .06), .82+r.uniform(0, .08)), (.05, .05, .045), r.choice(("#e8d14a", "#e9e6ee", "#8a5fb0", "#d77a9a")), 0) for _ in range(3)]
        p.box(q(0, -.2, .42), (.26, .18, .16), C, 10)
    if r.random() < .3:
        for i in range(r.randint(1, 4)): p.box(q(-.3+.14*i, .86, 1.0), (.09, .014, 1.7), r.choice(("#a8946c", "#8f8068", "#b8a478")), 15)
