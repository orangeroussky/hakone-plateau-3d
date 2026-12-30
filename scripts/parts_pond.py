"""池のまわり: koi=鯉(模様はシェーダー) / dkm,dkf=マガモの雄・雌 / dkw=アヒル / tsi=池に面した天成園の1階ロビーと2階の食事処(間取り・家具は推定)
 生き物の座標: +x=進む向き z=上 原点=水面"""
from parts_lib import *
from parts_bridge import beam
import random
lerp = lambda x, xs, ys: float(np.interp(x, xs, ys))
def koi(hi):
    """体長約60cm。色番号e: 0=体 1=ひれ 2=目 3=ひげ"""
    p = Part(); n, m = (22, 16) if hi else (11, 8); X = [.30, .292, .272, .24, .19, .12, .04, -.05, -.13, -.20, -.25, -.28]; H = [.004, .020, .034, .047, .060, .070, .072, .062, .046, .030, .021, .020]; W = [.004, .024, .036, .046, .053, .057, .055, .046, .032, .018, .009, .006]
    xs = np.interp(np.linspace(0, 1, n+1), np.linspace(0, 1, 12), X); h = lambda x: lerp(-x, [-q for q in X], H); w = lambda x: lerp(-x, [-q for q in X], W); G = []
    for x in xs: G.append([(x, w(x)*math.sin(a)*(1-.10*max(0, math.cos(a))), h(x)*math.cos(a)*(1 if math.cos(a) > 0 else .82)-.004) for a in np.linspace(0, 2*math.pi, m+1)])
    p.grid(G, "#ffffff", 0)
    def fin(P): p.grid(P, "#ffffff", 1)
    k = 6 if hi else 3; T = np.linspace(0, 1, k+1)      # 尾びれ(二また)・背びれ・胸びれ・腹びれ・尻びれ
    for s in (1, -1): fin([[(-.272-t*(.05+.115*u**.8), s*.0008, s*(.004+u*(.016+t*.085))) for t in T] for u in T])
    fin([[(.10-.20*u, .0005, h(.10-.20*u)-.008+t*(.052*(1-u)**.7+.012)) if t else (.10-.20*u, 0, h(.10-.20*u)-.010) for t in (0, .5, 1)] for u in T])
    for s in (1, -1):
        fin([[(.165-.03*u-t*(.035+.045*(1-u)), s*(.040+t*(.105-.045*abs(u-.35))), -.030-.022*t) for t in T] for u in T]); fin([[(-.02-.025*u-t*.05, s*(.030+t*.045), -.052-.012*t) for t in (0, .5, 1)] for u in T])
        q = Vector((.262, s*.0335, .012)); p.lathe([(.0072*math.cos(a), .0072*math.sin(a)) for a in np.linspace(-1.2, 1.57, 5)], "#101010", 2, 10 if hi else 6, Matrix.Translation(q) @ Matrix.Rotation(-s*math.pi/2, 4, "X"))
        if hi: p.cyl((.292, s*.014, -.012), (.300, s*.040, -.030), .0016, "#d8c8a8", 3, 5, .0006)
    fin([[(-.13-.035*u-t*.02, .0005, -h(-.13-.035*u)*.8-t*.040) for t in (0, 1)] for u in T]); return p
BC = {"m": dict(body="#8f8b84", flank="#a8a49b", breast="#4d2a1c", neck="#0f3d2b", head="#0d4a33", bill="#c9a92c", back="#5f564b", wing="#786c5f", tail="#e4e1da", rump="#14181a", foot="#d9742a"),
      "f": dict(body="#8a7051", flank="#9b8262", breast="#7d5f42", neck="#a68d6c", head="#8e7454", bill="#b5702c", back="#54422f", wing="#6a5540", tail="#b7a488", rump="#6e573f", foot="#d9742a"),
      "w": dict(body="#f2efe6", flank="#f4f1e9", breast="#f3f0e7", neck="#f5f2ea", head="#f5f2ea", bill="#e79a22", back="#efece2", wing="#e9e5da", tail="#f1eee5", rump="#ece8dd", foot="#e08a26")}
def duck(k, hi):
    """体長約55cm。尾=-x。色の濃淡(羽の模様)はシェーダー。e: 0羽 1つや(頭・目) 2くちばし・脚 3はっきりした斑"""
    C = BC[k]; p = Part(); s = 1.12 if k == "w" else 1; n, m = (26, 22) if hi else (12, 10)
    X = [-.285, -.25, -.20, -.13, -.04, .05, .12, .165, .19, .20]; Zc = [.115, .100, .078, .060, .050, .050, .058, .070, .082, .088]; Hh = [.006, .022, .048, .073, .088, .092, .084, .062, .034, .006]; Ww = [.012, .038, .070, .098, .114, .115, .100, .074, .040, .006]; P = []; xs = np.interp(np.linspace(0, 1, n+1), np.linspace(0, 1, 10), X); f = lambda x, A: lerp(x, X, A)
    for x in xs: P.append([(x, f(x, Ww)*math.sin(a), f(x, Zc)+f(x, Hh)*math.cos(a)*(1 if math.cos(a) > 0 else .9)) for a in np.linspace(0, 2*math.pi, m+1)])
    F = p.grid(P[::-1], C["body"], 0)
    for q in F:
        c = q.calc_center_median(); u = (c.z-f(c.x, Zc))/max(f(c.x, Hh), .01); col = C["breast"] if c.x > .095 else C["rump"] if c.x < -.185 else C["back"] if u > .72 else C["flank"] if u < .35 else C["body"]
        p.paint([q], col, 0)
    #  首と頭
    A = [(.150, .098, .058, .056), (.165, .125, .046, .044), (.172, .155, .036, .035), (.172, .185, .032, .031), (.174, .212, .033, .032), (.182, .236, .040, .036), (.194, .258, .043, .036), (.206, .274, .037, .031), (.216, .286, .022, .020), (.220, .292, .003, .003)]; R = []
    if k == "w": A = [(x+.004*i*.6, z+.007*i, a*1.05, b*1.05) for i, (x, z, a, b) in enumerate(A)]
    t = np.linspace(0, len(A)-1, 20 if hi else 11); A2 = [[float(np.interp(q, range(len(A)), [a[j] for a in A])) for j in range(4)] for q in t]
    for i, (x, z, a, b) in enumerate(A2):
        tl = lerp(i/(len(A2)-1), [0, .3, .6, 1], [.9, .15, .0, -.45]); R.append([(x+a*math.cos(g)*math.cos(tl), b*math.sin(g), z+a*math.cos(g)*math.sin(-tl)*.55) for g in np.linspace(0, 2*math.pi, (18 if hi else 10)+1)])
    for i in range(len(R)-1):
        u = t[i]; c, e = (C["breast"], 0) if u < 1.0 else ("#f2f0ea", 0) if k == "m" and u < 1.55 else (C["neck"], 1 if k == "m" else 0) if u < 4 else (C["head"], 1 if k == "m" else 0); p.grid(R[i:i+2], c, e)
    hz = A2[-1][1]-.036; hx = A2[-1][0]-.012      # くちばし・目
    B = [[(hx+.030+q*.072, (.0165+.007*math.sin(q*2.6))*(1 if q < .95 else .7)*math.cos(g), hz-.004-.020*q+.006*(q-.5)**2+(.013*(1-q)+.0045)*math.sin(g)) for g in np.linspace(0, 2*math.pi, 13 if hi else 7)] for q in np.linspace(0, 1, 8 if hi else 4)]; p.grid(B, C["bill"], 2); p.quad([B[-1][i] for i in range(0, len(B[-1])-1, max(1, len(B[-1])//6))], C["bill"], 2)
    for y in (1, -1):
        p.lathe([(.0058*math.cos(a), .0058*math.sin(a)) for a in np.linspace(-1, 1.57, 5)], "#0b0a09", 1, 10 if hi else 6, Matrix.Translation((hx+.006, y*.0325*(1.05 if k == "w" else 1), hz+.010)) @ Matrix.Rotation(-y*math.pi/2, 4, "X"))
        if hi and k == "f": p.quad([(hx-.025, y*.036, hz+.012), (hx+.028, y*.026, hz+.004), (hx+.028, y*.0265, hz+.009), (hx-.025, y*.0355, hz+.018)], "#3e2f20", 3)
        #  たたんだ翼: 上から重なる3枚の羽の層
        for j, (x0, x1, z0, z1, o, col) in enumerate(((.105, -.235, .040, .118, .006, C["wing"]), (.10, -.15, .068, .130, .0105, C["back"] if k != "w" else C["wing"]), (.095, -.08, .092, .140, .0145, C["wing"] if k != "w" else C["back"]))):
            N = 12 if hi else 6; g = []
            for a in np.linspace(0, 1, N+1):
                x = x0+(x1-x0)*a; r = []
                for b in np.linspace(0, 1, 7 if hi else 4):
                    tp = math.sin(math.pi*min(1, a*1.15+.12)**.7) if a < .82 else math.sin(math.pi*min(1, a*1.15+.12)**.7); hh = max(.06, tp); z = z1-(z1-z0)*b*hh+.010*(a > .7)*(a-.7)*3; zz = min(.99, max(-.99, (z-f(x, Zc))/max(f(x, Hh), .02))); r.append((x-.02*b, y*(f(x, Ww)*math.sqrt(1-zz*zz)+o+(.012*max(0, a-.75)*4)), z))
                g.append(r)
            p.grid(g if y < 0 else g[::-1], col, 0)
        if k != "w" and hi:      # 青い翼鏡(白い縁)
            for z, h, c in ((.066, .013, "#2b4aa0"), (.0735, .003, "#efeee8"), (.0585, .003, "#efeee8")): p.grid([[(x, y*(f(x, Ww)*math.sqrt(max(.05, 1-((z+q-f(x, Zc))/f(x, Hh))**2))+.0125), z+q) for q in (-h/2, h/2)] for x in np.linspace(-.075, -.135, 5)], c, 1)
        for i in range(4 if hi else 2): p.grid([[(-.22-q*.095, y*(.004+.012*i+q*.010*i), .112-.004*i+.018*q+b*.004) for b in (0, 1)]+[(-.22-q*.095, y*(.016+.012*i+q*.010*i), .110-.004*i+.018*q)] for q in (0, .5, 1)], C["tail"], 0)
        p.box((-.04, y*.045, -.05), (.05, .012, .07), C["foot"], 2); p.box((-.07, y*.05, -.085), (.07, .05, .008), C["foot"], 2)
    if k == "m" and hi: [p.cyl((-.225+.006*i, y*.006, .128+.004*i), (-.205+.006*i, y*.008, .146), .004, "#101314", 1, 6) for i in range(2) for y in (1, -1)]
    if s != 1: bmesh.ops.scale(p.bm, vec=(s, s, s), verts=p.bm.verts)
    return p
# ---------- 天成園の池側 ----------
DK, CRM, WD, WM, CARP = "#3a241a", "#d9cbb0", "#6e4629", "#93623a", "#7d3f35"; LEN = 41.0; NB = 8; S0, S1 = 1.1, 39.9; BW = (S1-S0)/NB
def sofa(p, M, w, hi, col):
    R = M.to_3x3().to_4x4(); b = lambda c, d, q, bv=.05: p.box(M @ Vector(c), d, q, 0, bv if hi else 0, 2, R); b((0, 0, .22), (w, .78, .2), col); n = max(1, round(w/.7))
    for i in range(n): b((-w/2+w*(i+.5)/n, .04, .37), (w/n-.03, .66, .14), col); b((-w/2+w*(i+.5)/n, -.31, .60), (w/n-.03, .16, .42), col)
    for s in (1, -1): b((s*(w/2+.05), 0, .36), (.13, .8, .46), col)
    [p.box(M @ Vector((x, y, .06)), (.05, .05, .12), DK, 0, 0, 1, R) for x in (-w/2+.05, w/2-.05) for y in (-.3, .3)]
def table(p, x, y, z, r, h, hi, top="#5a3822"):
    n = 24 if hi else 10; p.cyl((x, y, z+h-.04), (x, y, z+h), r, top, 14, n); p.cyl((x, y, z), (x, y, z+h-.04), .035, "#2a2522", 0, 8); p.cyl((x, y, z), (x, y, z+.02), r*.55, "#2a2522", 0, n)
def pot(p, x, y, z, hi, R, h=1.5):
    p.lathe([(.0, 0), (.16, 0), (.21, .34), (.17, .34)], "#d8d4ca", 14, 16 if hi else 8, Matrix.Translation((x, y, z)))
    for i in range(26 if hi else 9):
        a, t = R.uniform(0, 6.28), R.uniform(.35, 1); u = Vector((math.cos(a), math.sin(a), 0)); b = Vector((x, y, z+.3)); q = b+Vector((0, 0, (h-.3)*t*.8)); e = q+u*R.uniform(.25, .48)+Vector((0, 0, R.uniform(-.05, .3))); v = Vector((-u.y, u.x, 0))*.075; m = (q+e)/2+Vector((0, 0, .06)); c = R.choice(("#2f5a2a", "#3c6b31", "#4a7a3a")); p.quad([q, m-v, e, m+v], c); hi and p.cyl(b, q, .008, "#5d4a30", 0, 4)
def room(hi):
    p = Part(); R = random.Random(4); D = 7.2; F1, C1, F2, C2 = 32.46, 35.62, 36.16, 38.92
    bx = lambda x0, x1, y0, y1, z0, z1, c, e=0, b=0: p.box(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0), c, e, b if hi else 0, 2)
    for f, c, fl, dep in ((F1, C1, "#8d6f50", D), (F2, C2, "#7a5a3c", 5.4)):
        x0, x1 = S0-.3, S1+.3; p.quad([(x0, -dep, f), (x1, -dep, f), (x1, 0, f), (x0, 0, f)], fl, 16 if f == F2 else 0); p.quad([(x0, 0, c), (x1, 0, c), (x1, -dep, c), (x0, -dep, c)], "#e6dcc6", 31); p.quad([(x0, -dep, f), (x0, -dep, c), (x1, -dep, c), (x1, -dep, f)], CRM, 0)
        p.quad([(x0, 0, f), (x0, 0, c), (x0, -dep, c), (x0, -dep, f)], CRM, 0); p.quad([(x1, 0, f), (x1, -dep, f), (x1, -dep, c), (x1, 0, c)], CRM, 0); bx(x0, x1, -dep, -dep+.05, f, f+.12, WD)
        for i in range(NB*2+1): x = S0+BW*i/2; bx(x-.05, x+.05, -dep, -.2, c-.13, c-.002, WM, 16)      # 天井の化粧梁と灯り
        for i in range(NB*2):
            for y in ((-1.4, -3.4, -5.4) if f == F1 else (-1.2, -3.4)): x = S0+BW*(i+.5)/2; p.cyl((x, y, c-.02), (x, y, c-.004), .10, "#fff0cf", 23, 14 if hi else 6)
        for i in range(NB):      # 窓: 濃い茶の枠・縦桟・欄間
            a, b = S0+BW*i, S0+BW*(i+1); lou = f == F1 and i in (0, 7)
            for x in ((a, b) if i == NB-1 else (a,)): bx(x-.21, x+.21, -.32, .07, f-.05, c+.14, "#a98f68" if f == F2 else "#8a7356", 27)
            bx(a+.2, b-.2, -.10, .05, f-.02, f+.10, DK, 16); bx(a+.2, b-.2, -.10, .05, c-.05, c+.12, DK, 16); bx(a+.2, b-.2, -.07, .03, f+2.36, f+2.43, DK, 16)
            for k in range(5): x = a+.23+(BW-.46)*k/4; bx(x-.03, x+.03, -.07, .035, f, c, DK, 16)
            if lou:
                for k in range(22 if hi else 9): z = f+.18+k*(2.1/(22 if hi else 9)); bx(a+.24, b-.24, -.04, .02, z, z+(.055 if hi else .14), WD, 16)
            elif f == F2 or i in (2, 5):      # 束ねた白いカーテン
                for s, q in ((1, a+.26), (-1, b-.26)):
                    N = 14 if hi else 5; wv = lambda t: (q+s*.55*t, -.20-.05*math.sin(t*(34 if hi else 9))); p.grid([[(*wv(t), z) for z in (f+.03, (f+c)/2, c-.1)] for t in np.linspace(0, 1, N*3)], "#efeae0", 0)
        for i in range(NB):      # 奥の壁: 障子・飾り棚・額
            a = S0+BW*i+.35; b = a+BW-.7; y = -dep+.03
            if i % 3 == 1 or f == F2:
                bx(a, b, y, y+.04, f+.12, f+2.3, "#fff6e2", 31)
                for k in range(9): x = a+(b-a)*k/8; bx(x-.014, x+.014, y+.04, y+.06, f+.12, f+2.3, WD)
                for k in range(8): z = f+.12+2.18*k/7; bx(a, b, y+.04, y+.058, z-.011, z+.011, WD)
            elif i % 3 == 2:
                bx(a+.3, b-.3, y, y+.38, f, f+.85, WD, 16); bx(a+.3, b-.3, y, y+.03, f+.85, f+2.35, WM, 25); bx(a+.9, b-.9, y+.03, y+.05, f+1.2, f+2.05, "#e9e2cf", 31); bx(a+1.1, b-1.1, y+.05, y+.06, f+1.35, f+1.9, "#5f7c6a", 14); p.lathe([(.0, 0), (.06, 0), (.11, .14), (.05, .3), (.06, .33)], "#4b6f86", 14, 14 if hi else 8, Matrix.Translation((a+.6, y+.2, f+.85)))
            else:
                bx(a, b, y, y+.04, f+.12, f+1.0, WM, 25); [(bx(x, x+.62, y, y+.03, f+1.3, f+2.1, "#3b2a20", 16), bx(x+.05, x+.57, y+.03, y+.035, f+1.35, f+2.05, c, 14)) for x, c in ((a+.5, "#c8b27a"), (a+1.6, "#8fa6ae"), (a+2.7, "#b98a6a"))]
    #  1階: 池を眺めるソファと丸テーブル
    bx(S0+.5, S1-.5, -4.9, -1.0, F1+.002, F1+.012, CARP); bx(S0+.7, S1-.7, -4.7, -1.2, F1+.012, F1+.016, "#8f5145")
    for i in range(NB):
        x = S0+BW*(i+.5); col = ("#c9b690", "#7e8f7a", "#a8623f")[i % 3]
        if i in (0, 7): pot(p, x, -1.2, F1, hi, R, 1.9); continue
        table(p, x, -1.55, F1, .42, .52, hi)
        for s in (1, -1): sofa(p, Matrix.Translation((x+s*1.25, -1.55, F1)) @ Matrix.Rotation(s*math.pi/2, 4, "Z"), .72, hi, col)
        sofa(p, Matrix.Translation((x, -3.0, F1)), 1.9, hi, col); p.cyl((x+.1, -1.5, F1+.52), (x+.1, -1.5, F1+.60), .035, "#f2efe8", 14, 10); bx(x-.28, x-.05, -1.7, -1.55, F1+.52, F1+.53, "#eeeae0", 3)
        q = x+BW/2-.05
        if i < 6: p.cyl((q, -1.0, F1), (q, -1.0, F1+1.35), .018, "#8a7446", 14, 8); p.cyl((q, -1.0, F1), (q, -1.0, F1+.02), .14, "#8a7446", 14, 12); p.lathe([(.20, 0), (.14, .28)], "#ffe2ab", 23, 18 if hi else 8, Matrix.Translation((q, -1.0, F1+1.28)))
        if i % 2: pot(p, x+BW/2-.6, -4.4, F1, hi, R, 1.6)
        for dy in (-.35, .35): p.cyl((x+dy, -4.1, C1-.7), (x+dy, -4.1, C1), .006, "#2a2522", 0, 4)
        p.lathe([(.05, .22), (.27, .20), (.30, .0), (.26, -.02), (.0, -.02)], "#ffe9c0", 23, 20 if hi else 8, Matrix.Translation((x, -4.1, C1-.72)))
    #  2階: 窓ぎわの食卓とつり下げ灯
    for i in range(NB*2):
        x = S0+BW*(i+.5)/2; y = -1.15; bx(x-.42, x+.42, y-.40, y+.40, F2+.70, F2+.74, "#f3efe6", 14); bx(x-.40, x+.40, y-.38, y+.38, F2+.48, F2+.70, "#efeae0"); bx(x-.04, x+.04, y-.04, y+.04, F2, F2+.5, DK)
        for s in (1, -1): bx(x-.22, x+.22, y+s*.72-.2, y+s*.72+.2, F2+.42, F2+.47, "#8a4a34", 0, .02); bx(x-.22, x+.22, y+s*.90-.02, y+s*.90+.02, F2+.47, F2+.98, WD, 16); [bx(x+u-.02, x+u+.02, y+s*.72+v-.02, y+s*.72+v+.02, F2, F2+.42, WD) for u in (-.19, .19) for v in (-.17, .17)]
        p.cyl((x, y, C2-.62), (x, y, C2), .006, "#2a2522", 0, 4); p.lathe([(.03, .17), (.15, .0), (.0, .0)], "#ffe3ae", 23, 16 if hi else 8, Matrix.Translation((x, y, C2-.78)))
    bx(6, 33, -4.2, -3.5, F2, F2+.88, WD, 16); bx(5.95, 33.05, -4.25, -3.45, F2+.88, F2+.92, "#e8e4d8", 14)
    for i in range(40 if hi else 14): x = 6.4+26.2*i/(40 if hi else 14); bx(x, x+.42, -4.05, -3.7, F2+.92, F2+.98, R.choice(("#c9cccb", "#f1efe8")), 14); bx(x+.04, x+.38, -4.0, -3.75, F2+.98, F2+1.02, R.choice(("#c9843a", "#5f8a3a", "#d9b25a", "#b5402c", "#e8dcc0")), 0)
    return p
JOBS = {"koi": koi, "dkm": lambda hi: duck("m", hi), "dkf": lambda hi: duck("f", hi), "dkw": lambda hi: duck("w", hi), "tsi": room}
