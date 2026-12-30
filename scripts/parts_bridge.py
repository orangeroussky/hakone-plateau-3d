"""橋: data/decks.json の実寸に合わせ、写真で確認した形で造形する(x:進行方向 y:左 z:起点の橋面からの高さ)
 あじさい橋=赤い三段高欄+擬宝珠+白い手すりの歩道+石張りの中島 / 旭橋=下路アーチ+球形灯 / 千歳橋=下路アーチ+洋風灯籠 / 他=桁橋(推定)"""
from parts_lib import *
import json, pathlib, random
D = json.load(open(pathlib.Path(__file__).resolve().parent.parent/"data/decks.json"))
CON, CD, RED, WHT, BRN, MET = "#8d897f", "#6d6a62", "#c3161c", "#d9d8d3", "#43352c", "#8c8f8f"
def beam(p, a, b, w, h, col, e=0, bev=0, seg=1):
    a, b = Vector(a), Vector(b); d = b-a; x = d.normalized(); y = Vector((0, 0, 1)).cross(x); y = y.normalized() if y.length > 1e-4 else Vector((0, 1, 0)); z = x.cross(y); R = Matrix((x, y, z)).transposed().to_4x4(); return p.box((a+b)/2, (d.length, w, h), col, e, bev, seg, R)
def info(i):
    d = D[i]; c = np.array(d["c"]); L = d["L"]; z = lambda x: (d["z"][1]-d["z"][0])*x/L; g = lambda x: float(np.interp(x, np.linspace(0, L, len(c)), d["g"]))-d["z"][0]; w = lambda x: d["w"][int(round(x/L*24))]; return d, L, d["hw"], z, g, w
def girders(p, L, hw, z, h, n, hi, slab=.28, col=CON, y0=0):
    """床版+縦桁+横桁+地覆"""
    k = max(1, int(L/12)) if hi else 1; X = np.linspace(0, L, k+1)
    for a, b in zip(X, X[1:]):
        beam(p, (a, y0, z(a)-slab/2+.04), (b, y0, z(b)-slab/2+.04), hw*2+.12, slab, col, 10)
        for y in np.linspace(-hw*.72, hw*.72, n): beam(p, (a, y0+y, z(a)-slab-h/2+.05), (b, y0+y, z(b)-slab-h/2+.05), .3, h, CD, 10)
    if hi:
        for x in np.arange(3, L-1, 4.5): p.box((x, y0, z(x)-slab-h*.4), (.2, hw*1.44, h*.7), CD, 10)
        for s in (1, -1):
            beam(p, (0, y0+s*(hw+.05), z(0)-slab+.02), (L, y0+s*(hw+.05), z(L)-slab+.02), .05, .05, CD, 10)
            for x in np.arange(2.5, L, 6): p.cyl((x, y0+s*(hw-.12), z(x)-slab), (x, y0+s*(hw-.12), z(x)-slab-h-.25), .035, MET, 3, 7)
def abut(p, x, y, hw, z, g, s): p.box((x-s*.6, y, (z+min(g, z-1)-1.2)/2-.1), (1.3, hw*2+.5, z-min(g, z-1)+1.2), CON, 10, .04); p.box((x+s*.12, y, z-.75), (.5, hw*2+.2, .35), CD, 10)
def pier(p, x, y, top, bot, rx, ry, hi, rnd=True, ped=True):
    n = 28 if hi else 12; M = Matrix.Translation((x, y, 0)) @ Matrix.Diagonal((1, ry/rx, 1, 1)); k = lambda q, z: (q*rx, z)
    if ped: P = [k(1.75, bot-1.5), k(1.75, bot+.35), k(1.68, bot+.42), k(1.42, bot+.42), k(1.42, bot+.85), k(1.36, bot+.92), k(1.2, bot+.92)]
    else: P = [k(1.2, bot-1.5)]
    p.lathe(P+[k(1.08, bot+(top-bot)*.55), k(1.0, top-.62), k(1.16, top-.56), k(1.2, top-.5), k(1.2, top-.06), k(1.14, top), (0, top)], "#%02x0000" % int(np.clip(round((bot+(.92 if ped else 0)-.92+26)/.16), 0, 255)), 33, n*2 if hi else n, M)
def stones(p, pts, r, hi, col=("#8a867c", "#79756b", "#98948a", "#6b685f")):
    rnd = random.Random(4)
    for q in pts:
        s = r*rnd.uniform(.7, 1.25); R = bmesh.ops.create_icosphere(p.bm, subdivisions=1, radius=1, matrix=Matrix.Translation(q) @ Matrix.Rotation(rnd.uniform(0, 6.3), 4, "Z") @ Matrix.Diagonal((s, s*rnd.uniform(.7, 1), s*rnd.uniform(.5, .75), 1)))
        for v in R["verts"]: v.co += Vector([rnd.uniform(-.12, .12)*s for _ in range(3)])
        p._new(R, rnd.choice(col), 10)
def island(p, x, y, g, rx, ry, h, hi):
    """石張りの中島"""
    p.lathe([(1.0, g-1.2), (.86, g+h*.8), (.8, g+h), (0, g+h+.06)], CD, 10, 40 if hi else 16, Matrix.Translation((x, y, 0)) @ Matrix.Diagonal((rx, ry, 1, 1)))
    if hi:
        P = []
        for j in range(6):
            t = (j+.4)/6; q = 1.0-.16*t; C = 2*math.pi*math.sqrt((rx*rx+ry*ry)/2)*q; n = int(C/.42)
            for i in range(n): a = (i+.5*(j%2))*2*math.pi/n; P.append((x+rx*q*math.cos(a), y+ry*q*math.sin(a), g-.15+(h+.12)*t))
        stones(p, P, .25, hi)
def giboshi(p, x, y, z, r, hi): p.lathe([(r, z), (r*1.12, z+.02), (r*1.12, z+.07), (r*.8, z+.1), (r*.72, z+.14), (r*1.02, z+.2), (r*1.05, z+.26), (r*.7, z+.33), (r*.16, z+.38), (0, z+.41)], "#2f5a4a", 3, 14 if hi else 7, Matrix.Translation((x, y, 0)))
def red_rail(p, L, y, z, hi):
    b = .02 if hi else 0; N = max(1, int(L/10)); X = np.linspace(0, L, N+1)
    for a, c in zip(X, X[1:]):
        beam(p, (a, y, z(a)+.17), (c, y, z(c)+.17), .24, .24, RED, 11, b); beam(p, (a, y, z(a)+.60), (c, y, z(c)+.60), .11, .13, RED, 11, b); beam(p, (a, y, z(a)+1.0), (c, y, z(c)+1.0), .15, .13, RED, 11, .05 if hi else 0, 3)
    n = int(L/2); 
    for i in range(n+1):
        x = L*i/n
        if i%5 == 0 or i == n: p.lathe([(.125, z(x)+.04), (.125, z(x)+1.16), (.1, z(x)+1.18)], RED, 11, 14 if hi else 7, Matrix.Translation((x, y, 0))); giboshi(p, x, y, z(x)+1.17, .1, hi)
        else: p.box((x, y, z(x)+.62), (.15, .13, .68), RED, 11, b)
        if i < n and hi: p.box((x+L/n/2, y, z(x)+.42), (.12, .1, .26), RED, 11, b)
def tube_rail(p, L, y, z, hi, col, rows=(.3, .55, .8, 1.05), step=2, r=.022, base=True):
    for h in rows: p.cyl((0, y, z(0)+h), (L, y, z(L)+h), r if h < max(rows) else r*1.6, col, 3, 8 if hi else 5)
    for x in np.linspace(.05, L-.05, int(L/step)+1): p.box((x, y, z(x)+max(rows)/2), (.05, .07, max(rows)), col, 3, .008 if hi else 0)
    if base: beam(p, (0, y, z(0)+.09), (L, y, z(L)+.09), .26, .2, CON, 10, .02 if hi else 0)
def baluster(p, L, y, z, hi, col=CON):
    """コンクリートの透かし高欄"""
    beam(p, (0, y, z(0)+.12), (L, y, z(L)+.12), .34, .3, col, 10, .02 if hi else 0); beam(p, (0, y, z(0)+.92), (L, y, z(L)+.92), .34, .16, col, 10, .03 if hi else 0, 2)
    n = max(2, int(L/3.2))
    for x in np.linspace(0, L, n+1): p.box((x, y, z(x)+.52), (.42, .38, 1.02), col, 10, .02 if hi else 0)
    if hi:
        for x in np.arange(.4, L, .27): p.box((x, y, z(x)+.55), (.11, .16, .62), col, 10)
    else: beam(p, (0, y, z(0)+.55), (L, y, z(L)+.55), .08, .6, CD, 10)
def lamp(p, x, y, z, kind, hi):
    """親柱と灯り"""
    b = .025 if hi else 0; p.box((x, y, z+.42), (.95, .8, .95), CON, 10, b); p.box((x, y, z+1.45), (.62, .56, 1.15), CON, 10, b); p.box((x, y, z+2.05), (.74, .68, .1), CON, 10, b); p.box((x, y, z+1.45), (.66, .24, .8), "#4a3a2c", 3, 0); p.box((x, y, z+1.45), (.675, .16, .66), "#a08c62", 3, 0)
    s = 18 if hi else 9; M = Matrix.Translation((x, y, z+2.1))
    if kind == "globe": p.lathe([(.12, 0), (.12, .05), (.07, .08), (.07, .14), (.13, .17)], "#3a3c3a", 3, s, M); p.lathe([(.21*math.sin(a), .37-.21*math.cos(a)) for a in np.linspace(.3, math.pi, 10 if hi else 5)], "#e9e8e0", 9, s, M)
    else: p.lathe([(.18, 0), (.18, .06), (.1, .1), (.1, .2), (.2, .24), (.2, .27)], "#1d211f", 3, 6, M); p.lathe([(.17, .27), (.25, .66)], "#eee4c4", 9, 6, M); p.lathe([(.36, .64), (.35, .69), (.1, .86), (.07, .95), (0, 1.0)], "#1d211f", 3, 6, M); [p.cyl(M @ Vector((.175*math.cos(a), .175*math.sin(a), .27)), M @ Vector((.258*math.cos(a), .258*math.sin(a), .66)), .014, "#1d211f", 3, 5) for a in np.arange(6)*math.pi/3]
def arch(p, L, hw, z, hi, rise, kind):
    """下路アーチ: 両側のアーチ肋・吊材・頂部の横梁・親柱"""
    m = .9; n = 30 if hi else 14; X = np.linspace(m, L-m, n+1); f = lambda x: z(x)+.1+rise*(1-abs(2*(x-L/2)/(L-2*m))**2.15); dep = lambda x: .75+.55*abs(2*(x-L/2)/(L-2*m))**2; w = .62
    for s in (1, -1):
        y = s*(hw+.18); G = []
        for i, x in enumerate(X):
            dx = .01; t = Vector((dx, 0, f(min(x+dx, L-m))-f(max(x-dx, m)))); t.x = min(x+dx, L-m)-max(x-dx, m); t.normalize(); nn = Vector((-t.z, 0, t.x)); c = Vector((x, y, f(x))); o, u = c, c-nn*dep(x); u.z = max(u.z, z(x)-.4); k = .06
            G.append([o+Vector((0, -w/2+k, 0)), o+Vector((0, w/2-k, 0)), o-nn*k+Vector((0, w/2, 0)), u+nn*k+Vector((0, w/2, 0)), u+Vector((0, w/2-k, 0)), u+Vector((0, -w/2+k, 0)), u+nn*k+Vector((0, -w/2, 0)), o-nn*k+Vector((0, -w/2, 0))]); G[-1].append(G[-1][0])
        p.grid([g[::-1] for g in G], CON, 10)
        for x in np.linspace(m, L-m, int((L-2*m)/2.35)+1)[1:-1]:
            t = f(x)-dep(x)*.9; b = z(x)-.1
            if t-b > .5: p.box((x, y, (t+b)/2), (.5, .4, t-b), CON, 10, .05 if hi else 0)
        beam(p, (0, y, z(0)+.1), (L, y, z(L)+.1), .95, .36, CON, 10, .03 if hi else 0)
        for x in (.25, L-.25): lamp(p, x, s*(hw+.25), z(x), kind, hi)
    for x in np.linspace(L*.36, L*.64, 4):
        p.box((x, 0, f(x)-.38), (.42, 2*hw+.2, .62), CON, 10, .05 if hi else 0)
        for s in (1, -1): beam(p, (x, s*(hw-.05), f(x)-1.25), (x, s*(hw-1.15), f(x)-.62), .36, .3, CON, 10)
def build(i, style):
    def go(hi):
        random.seed(i); p = Part(); d, L, hw, z, g, wt = info(i)
        if style == "ajisai":
            girders(p, L, hw, z, .55, 4, hi, .3); red_rail(p, L, hw-.12, z, hi); red_rail(p, L, -hw+1.62, z, hi); tube_rail(p, L, -hw+.06, z, hi, WHT, (.28, .52, .76, 1.0)); [abut(p, x, 0, hw, z(x), g(x), s) for x, s in ((0, 1), (L, -1))]
            for x in (L/3, L*2/3):
                b = g(x); h = .9; island(p, x, -.6, b, 3.0, 7.2, h, hi); pier(p, x, 0, z(x)-.78, b+h, .85, 2.3, hi)
            p.box((L*.04, .9, z(0)+.3), (.42, .42, .5), CD, 10, .05 if hi else 0); p.cyl((L*.04, .9, z(0)+.5), (L*.04, .9, z(0)+1.7), .035, WHT, 3, 10)
            for k in (1, -1): p.lathe([(0, k*.012), (.24, k*.012)], "#b5161b", 3, 24, Matrix.Translation((L*.04-.02, .9, z(0)+1.7)) @ Matrix.Rotation(math.pi/2, 4, "Y")); p.lathe([(0, k*.016), (.17, k*.016)], "#ecebe6", 3, 24, Matrix.Translation((L*.04-.02, .9, z(0)+1.7)) @ Matrix.Rotation(math.pi/2, 4, "Y"))
        elif style in ("sanmai", "sanmaif"):      # 三枚橋: 桁橋+焦茶の縦格子の高欄(Mapillaryの写真で確認)
            f = style == "sanmaif"; h = .7 if f else 1.1; girders(p, L, hw, z, h, 2 if f else 5, hi); [abut(p, x, 0, hw, z(x), g(x), s) for x, s in ((0, 1), (L, -1))]; C, E_ = "#39291f", "#2e211a"; sl = lambda y, h_, w_, t_, c_: beam(p, (0, y, z(0)+h_), (L, y, z(L)+h_), w_, t_, c_, 14)
            for s in (1, -1):
                y = s*(hw-.11); H_ = 1.12 if f else .98; beam(p, (0, y, z(0)+.12), (L, y, z(L)+.12), .26, .22, CON, 10, .02 if hi else 0); sl(y, H_, .09, .07, C); sl(y, .32, .045, .045, E_); sl(y, H_-.16, .04, .04, E_)
                for x in np.linspace(.1, L-.1, int(L/2)+1): p.box((x, y, z(x)+.2+H_/2-.1), (.08, .08, H_-.1), C, 14, .008 if hi else 0)
                if hi:
                    for x in np.arange(.25, L-.1, .14): p.box((x, y, z(x)+H_/2+.13), (.022, .022, H_-.34), E_, 0)
                for x in (0, L): p.box((x, y, z(x)+.62), (.42, .4, 1.3), "#8f8a7c", 10, .04 if hi else 0); p.box((x, y, z(x)+1.31), (.5, .48, .1), "#7c776a", 10, .02 if hi else 0)
            x = L*.5; pier(p, x, 0, z(x)-.24-h, g(x), .8, max(1, hw*.8), hi)
        elif style in ("globe", "lantern"):
            girders(p, L, hw+.4, z, .5, 3, hi, .4); arch(p, L, hw, z, hi, 5.6 if style == "globe" else 4.6, style); [abut(p, x, 0, hw+.5, z(x), g(x), s) for x, s in ((0, 1), (L, -1))]
        else:
            h = .5 if hw < 1.5 else .95; girders(p, L, hw, z, h, 2 if hw < 1.5 else 4 if hw < 3 else 6, hi); [abut(p, x, 0, hw, z(x), g(x), s) for x, s in ((0, 1), (L, -1))]
            for s in (1, -1):
                if style == "yumoto":      # 角柱と横桟の生成り色の高欄(Mapillaryの写真で確認)
                    y = s*(hw-.14); C_ = "#c9c2ae"; bv = .02 if hi else 0; beam(p, (0, y, z(0)+.12), (L, y, z(L)+.12), .42, .26, "#6e5145", 10, bv); beam(p, (0, y, z(0)+1.03), (L, y, z(L)+1.03), .26, .2, C_, 10, bv)
                    for h_ in (.44, .72): beam(p, (0, y, z(0)+h_), (L, y, z(L)+h_), .1, .12, C_, 10, .01 if hi else 0)
                    for x in np.linspace(.15, L-.15, int(L/2.1)+1): p.box((x, y, z(x)+.6), (.2, .22, .8), C_, 10, bv)
                    for x in (0, L): p.box((x, y, z(x)+.66), (.5, .5, 1.3), C_, 10, bv)
                elif style == "bal":
                    baluster(p, L, s*(hw-.12), z, hi)
                    for x in (0, L): p.box((x, s*(hw-.12), z(x)+.7), (.6, .55, 1.4), CON, 10, .04 if hi else 0); p.box((x, s*(hw-.12), z(x)+1.44), (.72, .66, .12), CON, 10, .03 if hi else 0)
                else: tube_rail(p, L, s*(hw-.1), z, hi, BRN if style == "brown" else MET, (.35, .6, .85, 1.1) if style == "brown" else (.45, .75, 1.05), 1.8 if style == "brown" else 2.2, .024 if style == "brown" else .04)
            n = int(L/20)
            for k in range(1, n+1):
                x = L*k/(n+1)-(4.6 if style == "yumoto" and k == 3 else 0); b = g(x)      # 川沿いの小道をふさがない
                if z(x)-b > 2.2: pier(p, x, 0, z(x)-.24-h, b, .7, max(1, hw*.8), hi, ped=z(x)-b > 4)
        if hw > 1.9 and style != "ajisai" and d["kind"] not in ("trunk", "unclassified", "secondary", "service"):      # 取付部のすき間をふさぐ踏掛版
            for x0, x1, zg, ze in ((-3.2, .1, d["ge"][0]-d["z"][0], z(0)), (L+3.2, L-.1, d["ge"][1]-d["z"][0], z(L))): beam(p, (x0, 0, max(zg+.05, ze-.12)-.3), (x1, 0, ze+.062-.3), hw*2+2.2, .6, "#4a4a49", 0)
        return p
    return go
STYLE = {"bra": "yumoto", "brb": "bal", "brc": "metal", "brd": "lantern", "bre": "metal", "brf": "metal", "brg": "metal", "brh": "globe", "bri": "metal", "brj": "metal", "brk": "brown", "brl": "ajisai", "brm": "metal", "brn": "bal", "bro": "sanmai", "brp": "sanmaif"}
JOBS = {d["name"]: build(i, STYLE[d["name"]]) for i, d in enumerate(D) if d.get("name")}
