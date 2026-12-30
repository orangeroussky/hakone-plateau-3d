"""天成園の庭の部品: fl0=玉簾の滝と飛烟の滝の岩壁・しめ縄 / ash=足湯の東屋 / shr=玉簾神社(社殿と鳥居は簡略) / fern=シダ / toro=石灯籠"""
from parts_lib import *
import pathlib
_FS = open(pathlib.Path(__file__).resolve().parent/"falls.py", encoding="utf-8").read().split("#==SHAPE\n")[1].split("#==TERRAIN")[0]; exec(_FS)
from parts_sounji import gable
def rope(p, pts, r, hi, col="#c9ab6a"):
    """ねじれた太い縄"""
    P = [Vector(q) for q in pts]; N = 10 if hi else 5
    for s in range(3 if hi else 1):
        R = []
        for i, q in enumerate(P):
            t = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); a = t.cross(Vector((0, 0, 1))); a = (a if a.length > .1 else t.cross(Vector((1, 0, 0)))).normalized(); b = t.cross(a); ph = i*.55+s*2.094; o = (a*math.cos(ph)+b*math.sin(ph))*r*.52*(1 if hi else 0); k = r*(.62 if hi else 1); R.append([q+o+(a*math.cos(x)+b*math.sin(x))*k for x in np.arange(N+1)*2*math.pi/N])
        p.grid(R, (col, *(("#bd9d5a", "#d4b878") if col[1] == "c" else ("#f3f0e6", "#d9d4c4")))[s], 0)
def shide(p, q, w, d, hi):
    """白い紙垂。w=幅方向 d=前"""
    q, w, d = Vector(q), Vector(w), Vector(d); z = Vector((0, 0, -1))
    for i in range(4): o = q+w*(.07*(i % 2)-.035+.035*i)+z*(.13*i)+d*.02*(i % 2); p.quad([o-w*.07, o+w*.07, o+w*.07+z*.17, o-w*.07+z*.17], "#f6f5f0", 3)
def cliffs(hi):
    p = Part(); K = lambda C, N, T, n, t, z: (*(f2w(C, N, T, n, t)-FT_C), z-FGZ)
    ts = np.linspace(-12.5, 10.5, 128 if hi else 40); vs = np.r_[np.linspace(0, .7, 58 if hi else 18), np.linspace(.72, 1, 14 if hi else 6)]; T, V = np.meshgrid(ts, vs, indexing="ij"); n, z = rockT(T, V); X = f2w(FT_C, FT_N, FT_T, n, T)-FT_C
    F = p.grid([[(X[i, j, 0], X[i, j, 1], z[i, j]-FGZ) for j in range(len(vs))] for i in range(len(ts))], "#2b2320", 28)
    ts = np.linspace(-8.2, 8.2, 82 if hi else 28); vs = np.linspace(-.9, 18.5, 98 if hi else 34); T, V = np.meshgrid(ts, vs, indexing="ij"); s, z = rockH(T, V); X = f2w(FH_C, FH_N, FH_T, -s, T)-FT_C
    p.grid([[(X[i, j, 0], X[i, j, 1], z[i, j]-FGZ) for j in range(len(vs))] for i in range(len(ts))], "#5a554b", 22)
    A, B = np.array(K(FT_C, FT_N, FT_T, .7, -8.3, FGZ+3.4)), np.array(K(FT_C, FT_N, FT_T, -1.2, 4.6, FGZ+7.7)); u = np.linspace(0, 1, 46 if hi else 14); pts = [A+(B-A)*k-np.array([0, 0, 1.05*4*k*(1-k)*.6]) for k in u]; rope(p, pts, .10, hi)      # しめ縄: 左の木から右上へ
    for k in (.14, .32, .5, .68, .86):
        q = Vector(A+(B-A)*k-np.array([0, 0, 1.05*4*k*(1-k)*.6])); p.lathe([(.045, 0), (.075, -.08), (.05, -.13), (.12, -.62), (.02, -.6)], "#cdb072", 0, 14 if hi else 6, Matrix.Translation(q)); shide(p, q+Vector((*(FT_N*.12), -.05))+Vector((*(FT_T*.55), 0)), (*FT_T, 0), (*FT_N, 0), hi)
    c = np.array(K(FT_C, FT_N, FT_T, float(rockT(1.75, .7*(4.35+1.1)/9.45)[0])-.28, 1.75, FGZ+4.35)); R = [c+np.array([*(FT_T*math.cos(a)*.98), math.sin(a)*.80])+np.array([*(FT_N*(.10-.16*math.sin(a))), 0]) for a in np.linspace(0, 2*math.pi, 40 if hi else 14)]; rope(p, R, .12, hi, "#e9e4d4")
    for a in (-2.2, -1.57, -.94): shide(p, Vector(c)+Vector((*(FT_T*math.cos(a)*.98), math.sin(a)*.80))+Vector((*(FT_N*.38), 0)), (*FT_T, 0), (*FT_N, 0), hi)
    a = np.array(K(FT_C, FT_N, FT_T, .55, -8.6, FGZ-.4)); p.cyl(a, a+np.array([-.1, .1, 7.2]), .26, "#4a3b2e", 15, 14 if hi else 6, .15)      # 縄を結ぶ木の幹
    for C, N, T, n_, t_ in ((FT_C, FT_N, FT_T, 2.0, -7.6), (FH_C, FH_N, FH_T, 1.2, 5.4)): q = np.array(K(C, N, T, n_, t_, FGZ)); [p.box(q+np.array([*(T*s*.42), .55]), (.08, .08, 1.5), "#5d4530", 15) for s in (-1, 1)]; p.box(q+np.array([0, 0, 1.15]), (1.05, .06, .42), "#5d4530", 16, 0, 1, Matrix.Rotation(math.atan2(T[1], T[0]), 4, "Z"))
    q = np.array([-808.6, -423.9])-FT_C; [p.box((*(q+np.array([.86, .5])*s*.42), .7), (.08, .08, 1.7), "#5d4530", 15) for s in (-1, 1)]
    return p
def ashi(hi):
    """足湯の東屋: 4.4m角。湯船・木の縁台・板葺き屋根"""
    p = Part(); b = .02 if hi else 0; p.box((0, 0, .06), (4.7, 4.7, .16), "#8c887e", 10)
    for x in (-2, 2):
        for y in (-2, 2): p.box((x, y, 1.3), (.16, .16, 2.5), "#5f4631", 16, b); p.box((x, y, .12), (.3, .3, .2), "#807b70", 10, b)
    for y in (-2, 2): p.box((0, y, 2.5), (4.6, .14, .2), "#5f4631", 16); p.box((y, 0, 2.5), (.14, 4.6, .2), "#5f4631", 16)
    gable(p, 2.7, 2.7, 2.62, 1.15, 14 if hi else 4, "#5d5145", "#3b2f26", e=18) if False else None
    for s in (-1, 1): p.grid([[(x, s*y, 2.6+1.15*(1-y/2.8)+.06*(1-abs(y/2.8*2-1))) for y in np.linspace(0, 2.8, 9 if hi else 3)] for x in np.linspace(-2.8, 2.8, 7 if hi else 2)], "#5d5145", 18); p.grid([[(x, s*y, 2.5+1.13*(1-y/2.8)) for y in np.linspace(0, 2.8, 4 if hi else 2)] for x in (-2.75, 2.75)], "#7a5c40", 16)
    p.box((0, 0, 3.8), (5.7, .24, .14), "#3b2f26", 0)
    if hi: [p.box((x, s*1.4, 3.08), (.07, 2.9, .09), "#6b4e35", 16, 0, 1, Matrix.Rotation(-s*math.atan2(1.15, 2.8), 4, "X")) for x in np.arange(-2.5, 2.6, .5) for s in (-1, 1)]
    for x, y, w, d in ((0, -1.0, 3.2, .34), (0, 1.0, 3.2, .34), (-1.6, 0, .34, 2.3), (1.6, 0, .34, 2.3)): p.box((x, y, .32), (w, d, .42), "#6d6a63", 10, .04 if hi else 0); p.box((x, y, .56), (w+.04, d+.08, .06), "#b48a5a", 16, b)
    p.box((0, 0, .44), (2.9, 1.7, .01), "#7fa7a0", 14); p.cyl((1.2, .5, .5), (1.2, .5, .95), .06, "#8a6a44", 16, 10); p.cyl((1.25, .5, .92), (.8, .35, .86), .045, "#8a6a44", 16, 10)
    for x, y in ((0, -1.75), (-.9, 1.75)): p.box((x, y, .42), (2.2, .4, .05), "#a2271f", 3, b); [p.box((x+s*.95, y, .2), (.06, .36, .4), "#5f4631", 16) for s in (-1, 1)]
    for k in range(4): p.box((-1.5+1.0*k, -2.02, 2.1), (.92, .02, .62), "#24406e", 0)
    return p
def shrine(hi):
    """玉簾神社の小さな社殿(簡略)。正面は南(-y)"""
    p = Part(); b = .02 if hi else 0; R = "#8f2a1e"; p.box((0, 0, .22), (4.4, 4.4, .5), "#7f7b72", 10, .03 if hi else 0); p.box((0, .5, .9), (2.5, 2.2, .12), "#7a5537", 16, b)
    for x in (-1.05, 1.05):
        for y in (-.4, 1.45): p.box((x, y, 1.6), (.16, .16, 2.5), R, 0, b)
    p.box((0, .55, 1.75), (2.0, 1.75, 1.6), "#d9d2c1", 17); p.box((0, -.36, 1.7), (1.3, .06, 1.5), "#4b3222", 16); [p.box((x, -.41, 1.7), (.04, .03, 1.45), "#2c1d14", 0) for x in np.linspace(-.6, .6, 9 if hi else 3)]
    for s in (-1, 1): p.grid([[(s*x, y, 2.75+1.15*(1-x/2.1)**1.25) for x in np.linspace(0, 2.1, 9 if hi else 3)] for y in np.linspace(-1.75, 2.1, 5 if hi else 2)], "#4c5a4e", 18); p.box((s*1.05, .2, 2.72), (.14, 3.5, .16), R, 0)
    p.box((0, .2, 3.95), (.26, 4.0, .2), "#3a3f3a", 0); [p.box((s*.22, y, 4.25), (.07, .08, .9), "#3a3f3a", 0, 0, 1, Matrix.Rotation(-s*.62, 4, "Y")) for s in (-1, 1) for y in (-1.6, 1.95)]
    for i in range(4): p.box((0, -.95-.28*i, .8-.19*i), (1.6, .3, .14), "#8b867b", 10)
    p.box((0, -1.55, .72), (.9, .5, .5), "#6b4a31", 16, b); rope(p, [Vector((-1.0+2*u, -.58, 2.55-.22*4*u*(1-u))) for u in np.linspace(0, 1, 22 if hi else 8)], .07, hi); [shide(p, (x, -.66, 2.38), (1, 0, 0), (0, -1, 0), hi) for x in (-.5, 0, .5)]
    for s in (-1, 1): p.cyl((s*1.25, -2.9, -.3), (s*1.1, -2.9, 3.0), .11, "#b5372a", 0, 14 if hi else 6)      # 鳥居
    p.box((0, -2.9, 2.45), (2.9, .13, .17), "#b5372a", 0, b); p.box((0, -2.9, 3.02), (3.4, .2, .16), "#b5372a", 0, b); p.box((0, -2.9, 3.14), (3.6, .28, .09), "#22201f", 0, b); p.box((0, -2.9, 2.74), (.3, .1, .42), "#3b2a1e", 0)
    return p
def fern(hi):
    import random; R = random.Random(4); p = Part()
    for i in range(11 if hi else 6):
        a = i*2.4; l = R.uniform(.35, .6); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); pt = lambda t: d*(l*t)+Vector((0, 0, .34*t-.42*t*t+.03)); c = R.choice(("#3f6a2c", "#557f36", "#345a27", "#6a8f3f"))
        if hi:
            for k in range(8):
                t = .1+.11*k; w = .15*math.sin(min(1, t*1.15)*math.pi)**.7+.02
                for g in (-1, 1): q = pt(t); p.quad([q, pt(t+.075), pt(t+.09)+s*g*w+Vector((0, 0, -.02)), pt(t+.03)+s*g*w*.96+Vector((0, 0, -.02))], c, 0)
        else: p.quad([pt(0), pt(.5)+s*.12, pt(1), pt(.5)-s*.12], c, 0)
    if hi:
        for i in range(5): a = R.uniform(0, 6.28); q = Vector((math.cos(a)*.22, math.sin(a)*.22, R.uniform(.22, .36))); [p.quad([q, q+Vector((math.cos(b)*.035-.01, math.sin(b)*.035, .012)), q+Vector((math.cos(b+.6)*.05, math.sin(b+.6)*.05, .016)), q+Vector((math.cos(b+1.1)*.035, math.sin(b+1.1)*.035, .012))], "#e4c22e", 3) for b in np.arange(5)*1.256]
    return p
def toro(hi):
    """石灯籠"""
    p = Part(); C = "#8a867b"; n = 6; p.lathe([(0, -.2), (.34, -.2), (.34, .1), (.26, .18), (.13, .22), (.11, .9), (.14, .95), (.3, 1.05), (.3, 1.13), (.19, 1.16), (.19, 1.2)], C, 10, n if not hi else 12); [p.box((sx*.13, sy*.13, 1.32), (.08, .08, .26), C, 10) for sx in (-1, 1) for sy in (-1, 1)]; p.box((0, 0, 1.32), (.18, .18, .22), "#ffe2a8", 1)
    p.lathe([(.2, 1.44), (.46, 1.42), (.44, 1.5), (.2, 1.66), (.07, 1.72), (.1, 1.8), (.06, 1.9), (0, 1.94)], C, 10, n); return p
JOBS = {"fl0": cliffs, "ash": ashi, "shr": shrine, "fern": fern, "toro": toro}
