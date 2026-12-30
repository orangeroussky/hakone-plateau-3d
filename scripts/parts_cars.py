"""車5種。写真(箱根のタクシー・小型バス・軽ワゴン)の比率に合わせた曲面の車体へ、窓・灯火・ドアの溝を彫り込む"""
from parts_lib import *
BLK, DRK, CHR, GLS, RUB = "#0c0d0f", "#17191b", "#c6cacc", "#0d1417", "#0a0a0b"
def smooth_line(P, it=2):
    P = np.array(P, float)
    for _ in range(it): a, b = P[:-1], P[1:]; P = np.vstack([P[:1], np.stack([a*.8+b*.2, a*.2+b*.8], 1).reshape(-1, 2), P[-1:]])
    return P
def hull(p, S, hi):
    """上側の輪郭線(side)を車幅方向に張った車体"""
    T = smooth_line(S["top"]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(T, axis=0).T))]; n = 92 if hi else 34; u = np.linspace(0, s[-1], n); x, zt = np.interp(u, s, T[:, 0]), np.interp(u, s, T[:, 1]); hl = S["L"]/2; W = S["W"]/2; H = max(zt); belt = S["belt"]; P = []
    for X, Z in zip(x, zt):
        d = max(hl-abs(X), 0); rc = S.get("rc", .2); w = W*(1-S.get("taper", .07)*(abs(X)/hl)**5)-(rc-math.sqrt(max(rc*rc-(rc-d)**2, 0)) if d < rc else 0)*.8; zb = S["bot"]+S.get("up", .06)*max(0, abs(X)/hl-.75)*4; Z = max(Z, zb+.05)
        f = lambda z: w*(1-.035*((z-.62)/.4)**2 if z < belt else (1-.035*((belt-.62)/.4)**2)*(1-S["tum"]*max(0, (z-belt)/(H-belt))**1.25))
        r = min(S.get("rr", .11), (Z-zb)*.45); ns = 15 if hi else 7; nc = 6 if hi else 3; nt = 6 if hi else 3; R = [(0, zb), (f(zb)*.94, zb)]; R += [(f(z), z) for z in np.linspace(zb+.03, Z-r, ns)]; a0 = f(Z-r)
        R += [(a0-r*1.25*(1-math.cos(a)), Z-r+r*.86*math.sin(a)) for a in np.linspace(0, math.pi/2, nc+1)[1:]]; w1 = R[-1][0]; R += [(w1*(1-t), Z-r*.14+r*.14*math.sin(t*math.pi/2)+S.get("crown", .02)*(1-(1-t)**2)*min(1, r/.1)) for t in np.linspace(0, 1, nt+1)[1:]]
        P.append([(X, -y, z) for y, z in R]+[(X, y, z) for y, z in R[-2:0:-1]])
    P = [r+[r[0]] for r in P]; p.grid(P, "#ffffff", 2)
    for r, rev in ((P[0], 1), (P[-1], 0)):
        V = [p.bm.verts.new(q) for q in r[:-1]]; p.paint([p.bm.faces.new(V[::-1] if rev else V)], "#ffffff", 2, False)
    bmesh.ops.remove_doubles(p.bm, verts=p.bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(p.bm, faces=p.bm.faces); p.bm.normal_update()
SIDE = lambda sg: (lambda c, n: n.y*sg > .45)
FRONT = lambda sg, lo=.1: (lambda c, n: n.x*sg > lo)
def wheel(p, x, y, r, hi, kind):
    sg = 1 if y > 0 else -1; M = Matrix.Translation((x, y, r)) @ Matrix.Rotation(-sg*math.pi/2, 4, "X"); seg = 28 if hi else 14; w = .19
    T = [(r*.60, -w/2), (r*.93, -w/2), (r*.985, -w*.36), (r, -w*.2), (r, w*.2), (r*.985, w*.36), (r*.93, w/2), (r*.72, w/2+.008), (r*.64, w/2-.004)]; p.lathe(T, "#121213", 3, seg, M)
    a = [(r*.64, w/2-.004), (r*.62, w/2-.03), (r*.55, w/2-.05)]; p.lathe(a, "#b9bdc0", 4, seg, M)
    if kind == "cap": p.lathe([(r*.60, w/2-.028), (r*.5, w/2-.012), (r*.3, w/2-.016), (r*.27, w/2-.002), (r*.1, w/2+.006), (0, w/2+.006)], "#a9adb0", 4, seg, M)
    else: p.lathe([(r*.56, w/2-.09), (0, w/2-.09)], "#1a1b1c", 3, seg, M); p.lathe([(r*.17, w/2-.05), (r*.15, w/2-.012), (0, w/2-.008)], "#aeb2b5", 4, 12, M)
    if kind != "cap":
        for k in range(5 if hi else 5):
            for d in ((-.13, .13) if hi else (0,)):
                a = k*2*math.pi/5+d; R = Matrix.Rotation(a, 4, "Z"); p.box((M @ R @ Vector((r*.36, 0, w/2-.035))), (r*.46, r*(.1 if hi else .22), .03), "#aeb2b5", 4, .006 if hi else 0, 1, M.to_3x3().to_4x4() @ R)
    elif hi:
        for k in range(12): a = k*math.pi/6; R = Matrix.Rotation(a, 4, "Z"); p.box((M @ R @ Vector((r*.42, 0, w/2-.017))), (r*.13, r*.055, .006), "#222325", 3, 0, 1, M.to_3x3().to_4x4() @ R)
def vehicle(S, hi):
    p = Part(); hull(p, S, hi); hl, W, r = S["L"]/2, S["W"]/2, S["r"]; I = lambda x: float(np.interp(x, *smooth_line(S["top"]).T))
    rim = (RUB, 3) if hi else None
    for sg in (1, -1):
        F = SIDE(sg)
        for x in S["wx"]:
            R = r+.055; n = 18 if hi else 10; p.region([(x+R*math.cos(a), r+.01+R*math.sin(a)) for a in np.linspace(0, 2*math.pi, n, endpoint=False)], (0, 2), F, BLK, 3, delete=True)
            y = sg*(W-.012); A = np.linspace(-.12, math.pi+.12, 16 if hi else 8)
            G = [[(x+q*math.cos(a), yy, r+.01+q*math.sin(a)) for a in A] for q, yy in ((R+.028, y-sg*.02), (R+.018, y+sg*.006), (R-.004, y+sg*.004), (R-.006, y-sg*.34))]; f = p.grid(G if sg < 0 else [g[::-1] for g in G], S.get("lip", "#ffffff"), 2 if "lip" not in S else 3); p.paint(f[2*(len(A)-1):], "#070708", 3)
            wheel(p, x, sg*(W-.115), r, hi, S["wheel"])
        for q in S["win"]: p.region(rounded(q, .05, 3 if hi else 1), (0, 2), F, GLS, 4, rim, .014, -.007)
        for q, c, e in S.get("sideband", []): p.region(q, (0, 2), F, c, e)
        if hi:
            for q in S["seam"]:
                for (x0, z0), (x1, z1) in zip(q, q[1:]):
                    d = np.array([x1-x0, z1-z0]); l = np.hypot(*d); k = np.array([-d[1], d[0]])/l*.0045; a, b = np.array([x0, z0]), np.array([x1, z1]); p.region([a-k, b-k, b+k, a+k], (0, 2), F, "#050506", 3)
        for (x, z) in S["handle"]: p.box((x, sg*(W*.985), z), (.17, .03, .026), S.get("hcol", CHR), 4, .011 if hi else 0, 2)
        if "mirror" in S:
            x, z = S["mirror"]; p.box((x, sg*(W+.085), z), (.11, .2, .145), "#ffffff", 2, .035 if hi else 0, 3); p.box((x-.052, sg*(W+.085), z), (.012, .16, .108), "#9fb0b8", 4); p.box((x+.02, sg*(W-.01), z-.05), (.07, .09, .035), BLK, 3)
        if "fender" in S: x, z = S["fender"]; p.cyl((x, sg*(W-.12), z-.02), (x, sg*(W-.1), z+.13), .011, BLK, 3, 6); p.box((x, sg*(W-.09), z+.17), (.07, .17, .1), "#ffffff", 2, .025 if hi else 0, 3); p.box((x-.034, sg*(W-.09), z+.17), (.01, .14, .075), "#9fb0b8", 4)
        p.box((0, sg*(W-.045), S["bot"]+.05), (S["wx"][0]-S["wx"][1]-2*r-.16, .06, .1), "#131415", 3, .02 if hi else 0)
        if S.get("lamp_side", 1):
            q = S["head"]; p.region([(hl-.28, q[2]), (hl-.0, q[2]), (hl, q[3]), (hl-.2, q[3])], (0, 2), F, "#59646a", 8, rim, .008, -.004)
    zf = S["front"]; p.region(rounded(zf["glass"], .06, 3), (1, 2), lambda c, n: n.x > .12 and c.z > S["belt"]-.05, GLS, 4, rim, .02, -.006); p.region(rounded(S["rear"], .06, 3), (1, 2), lambda c, n: n.x < -.12 and c.z > S["belt"]-.05, GLS, 4, rim, .02, -.006)
    for sg in (1, -1):
        q = S["tail"]; zc = (q[2]+q[3])/2; tp_ = [t_ for t_ in S["top"] if t_[0] < 0][:6]; xr = float(np.interp(q[3], [t_[1] for t_ in tp_], [t_[0] for t_ in tp_]))+.012; p.box((xr+.085, sg*((q[0]+q[1])/2-.02), zc), (.2, q[1]-q[0]+.02, q[3]-q[2]), "#8c1210", 5, .05 if hi else 0, 3); hi and p.box((xr-.013, sg*((q[0]+q[1])/2-.01), q[2]+(q[3]-q[2])*.36), (.012, (q[1]-q[0])*.62, (q[3]-q[2])*.2), "#d9d2c6", 3, .004)
        for fr, q, c, e in ((1, S["head"], "#59646a", 8),):
            y0, y1 = sorted((sg*q[0], sg*q[1])); p.region([(y0, q[2]), (y1, q[2]), (y1, q[3]), (y0, q[3])], (1, 2), FRONT(fr, .35), c, e, (CHR, 4) if hi and fr > 0 else rim, .01, -.012)
        if hi and "turn" in S: q = S["turn"]; y0, y1 = sorted((sg*q[0], sg*q[1])); p.region([(y0, q[2]), (y1, q[2]), (y1, q[3]), (y0, q[3])], (1, 2), FRONT(1, .35), "#c96a17", 3, rim, .006, -.004); p.region([(y0, q[2]), (y1, q[2]), (y1, q[3]), (y0, q[3])], (1, 2), FRONT(-1, .35), "#b9561a", 3, rim, .006, -.004)
    if hi:
        for sg in (1, -1):
            a, b_, z0, z1 = S["head"]; k = max(1, round((b_-a)/(z1-z0)*.8)); R = min((z1-z0)*.42, (b_-a)/k*.44)
            for i in range(k): cy, cz = sg*(a+(b_-a)*(i+.5)/k), (z0+z1)/2; p.region([(cy+R*math.cos(t), cz+R*math.sin(t)) for t in np.linspace(0, 2*math.pi, 12, endpoint=False)], (1, 2), FRONT(1, .35), "#eef4f6", 8, ("#aab4b8", 4), R*.35, -.012)
    for q, c, e in zf["parts"]: p.region([(-q[0], q[1]), (q[0], q[1]), (q[0], q[2]), (-q[0], q[2])], (1, 2), FRONT(1, .3), c, e, rim, .008, -.014)
    xf = lambda z: hl-.01
    if hi and "grille" in S:
        w, z0, z1, k = S["grille"]
        for i in range(k): z = z0+(z1-z0)*(i+.5)/k; p.box((hl-.012, 0, z), (.03, 2*w-.03, (z1-z0)/k*.38), CHR, 4, .003, 1)
        for y in np.linspace(-w+.05, w-.05, 7): p.box((hl-.02, y, (z0+z1)/2), (.02, .008, z1-z0-.01), DRK, 3)
        p.box((hl+.004, 0, (z0+z1)/2), (.02, .09, .055), CHR, 4, .008, 2)
    for sg, b in ((1, S["bump"][0]), (-1, S["bump"][1])):
        z0, z1, c, e = b; n = 14 if hi else 8; rc = .16; Y = W-.03; P = [(hl-.36, Y+.012), (hl-rc-.02, Y+.012)]+[(hl+.045-rc+rc*math.sin(a), Y+.012-rc+rc*math.cos(a)) for a in np.linspace(.15, math.pi/2, 5 if hi else 3)]; P = P+[(x, -y) for x, y in P[::-1]]
        G = [[(sg*(x-o*(.05 if abs(y) < Y-.1 else 0)), y-o*.03*np.sign(y)*(abs(y) > Y-.1), z) for x, y in P] for z, o in ((z0, 1), (z0+.02, .3), (z0+(z1-z0)*.55, 0), (z1-.015, .15), (z1, 1))]; p.grid(G if sg < 0 else [g[::-1] for g in G], c, e)
        p.box((sg*(hl+.05), 0, S["plate"][0 if sg > 0 else 1]), (.012, .335, .168), "#e4e6e0" if not S.get("taxi") else "#1d6b3a", 3, .004 if hi else 0); p.box((sg*(hl+.057), 0, S["plate"][0 if sg > 0 else 1]-.015), (.004, .23, .06), "#2f5d43" if not S.get("taxi") else "#e8eae4", 3)
    if hi:
        for y in (-.42, .12): p.cyl((zf["wx"], y, zf["wz"]), (zf["wx"]-.16, y+.5, zf["wz"]+.15), .008, RUB, 3, 5)
        p.box((-hl*.1, 0, S["bot"]-.03), (S["L"]*.62, W*1.3, .08), "#0a0a0a", 3)
    if S.get("taxi"):
        x, z = S["sign"]; p.box((x, 0, z+.075), (.13, .42, .12), "#f0ead0", 9, .035 if hi else 0, 3); p.box((x, 0, z+.012), (.17, .46, .024), BLK, 3); p.box((x+.067, 0, z+.075), (.006, .26, .055), "#27408a", 3)
        if hi: p.cyl((x-.9, .3, z-.05), (x-1.25, .32, z+.5), .005, BLK, 3, 5)
    for a in S.get("extra", []): a(p, hi)
    return p
sedan = dict(L=4.69, W=1.695, r=.315, bot=.2, belt=.93, tum=.2, wx=(1.42, -1.30), wheel="cap", taxi=1, sign=(.05, 1.5), taper=.05, rc=.16,
  top=[(-2.345, .3), (-2.34, .62), (-2.315, .9), (-2.2, .965), (-1.66, 1.0), (-1.16, 1.40), (-.85, 1.485), (-.2, 1.52), (.3, 1.495), (.5, 1.43), (1.08, .985), (1.25, .955), (2.05, .86), (2.27, .81), (2.325, .62), (2.345, .3)],
  win=[[(-.03, .965), (.93, .965), (.47, 1.375), (-.03, 1.405)], [(-1.02, .965), (-.09, .965), (-.09, 1.405), (-.72, 1.385)], [(-1.36, .965), (-1.08, .965), (-.78, 1.375), (-.93, 1.33)]],
  seam=[[(.98, .3), (1.0, .93)], [(-.06, .28), (-.06, .95)], [(-.92, .48), (-1.02, .7), (-1.05, .95)], [(.98, .3), (-.06, .28), (-.86, .28)]], handle=[(.06, .82), (-.9, .82)], fender=(1.3, .93),
  front=dict(glass=[(-.68, .99), (.68, .99), (.56, 1.42), (-.56, 1.42)], parts=[((.42, .60, .76), BLK, 3), ((.55, .3, .4), BLK, 3)], wx=1.07, wz=1.0), rear=[(-.64, 1.03), (.64, 1.03), (.54, 1.37), (-.54, 1.37)],
  head=(.45, .74, .6, .76), tail=(.42, .76, .62, .8), turn=(.45, .62, .5, .55), grille=(.41, .605, .755, 6), bump=((.33, .56, "#ffffff", 2), (.34, .58, "#ffffff", 2)), plate=(.44, .7),
  sideband=[([(-2.1, .565), (2.1, .565), (2.1, .605), (-2.1, .605)], "#2a2c2e", 3)])
van = dict(L=4.7, W=1.70, r=.325, bot=.2, belt=.98, tum=.17, wx=(1.43, -1.42), wheel="alloy", taper=.06, rc=.2, rr=.13,
  top=[(-2.35, .3), (-2.345, .75), (-2.32, 1.05), (-2.22, 1.6), (-2.08, 1.77), (-1.4, 1.83), (0, 1.835), (.72, 1.77), (1.02, 1.62), (1.72, 1.09), (2.02, .985), (2.24, .86), (2.33, .66), (2.35, .3)],
  win=[[(.12, 1.0), (1.24, 1.03), (.86, 1.55), (.12, 1.6)], [(-1.06, 1.0), (.05, 1.0), (.05, 1.6), (-1.06, 1.6)], [(-2.1, 1.02), (-1.14, 1.0), (-1.14, 1.6), (-1.98, 1.57)], [(1.3, 1.03), (1.5, 1.05), (1.02, 1.46), (1.0, 1.42)]],
  seam=[[(1.02, .3), (1.05, .7), (1.24, .97)], [(.085, .28), (.085, 1.62)], [(-1.1, .4), (-1.1, 1.62)], [(1.02, .3), (.085, .28), (-1.0, .3)], [(-1.1, .93), (-2.2, .95)]], handle=[(.22, .9), (-.08, .9)], mirror=(1.18, 1.08),
  front=dict(glass=[(-.72, 1.14), (.72, 1.14), (.6, 1.66), (-.6, 1.66)], parts=[((.5, .52, .84), BLK, 3), ((.62, .27, .39), BLK, 3)], wx=1.7, wz=1.12), rear=[(-.66, 1.08), (.66, 1.08), (.58, 1.58), (-.58, 1.58)],
  head=(.5, .8, .70, .86), tail=(.62, .84, .8, 1.32), grille=(.5, .5, .83, 9), bump=((.25, .5, "#ffffff", 2), (.28, .56, "#ffffff", 2)), plate=(.42, .74))
kei = dict(L=3.39, W=1.475, r=.275, bot=.18, belt=.95, tum=.13, wx=(1.2, -1.2), wheel="alloy", taper=.05, rc=.17, rr=.1,
  top=[(-1.69, .3), (-1.685, .8), (-1.66, 1.1), (-1.58, 1.52), (-1.46, 1.62), (-.8, 1.65), (.2, 1.645), (.5, 1.58), (.68, 1.47), (1.08, 1.03), (1.25, .98), (1.55, .9), (1.65, .72), (1.695, .3)],
  win=[[(-.1, .98), (.86, 1.0), (.55, 1.44), (-.1, 1.48)], [(-1.0, .98), (-.17, .98), (-.17, 1.48), (-1.0, 1.48)], [(-1.52, 1.0), (-1.07, .98), (-1.07, 1.47), (-1.44, 1.43)]],
  seam=[[(.82, .28), (.86, .95)], [(-.135, .26), (-.135, 1.5)], [(-.9, .5), (-1.035, .8), (-1.035, 1.5)], [(.82, .28), (-.135, .26), (-.84, .28)]], handle=[(.02, .86), (-.86, .86)], mirror=(.78, 1.06),
  front=dict(glass=[(-.62, 1.07), (.62, 1.07), (.54, 1.51), (-.54, 1.51)], parts=[((.36, .68, .80), BLK, 3), ((.5, .3, .42), BLK, 3)], wx=1.06, wz=1.05), rear=[(-.58, 1.0), (.58, 1.0), (.52, 1.46), (-.52, 1.46)],
  head=(.4, .7, .64, .84), tail=(.57, .73, .62, .98), grille=(.35, .69, .79, 3), bump=((.25, .55, "#ffffff", 2), (.26, .55, "#ffffff", 2)), plate=(.47, .72))
hatch = dict(L=4.48, W=1.745, r=.32, bot=.18, belt=.9, tum=.22, wx=(1.36, -1.34), wheel="alloy", taper=.1, rc=.28, rr=.12,
  top=[(-2.24, .3), (-2.235, .7), (-2.2, .98), (-2.1, 1.08), (-1.6, 1.27), (-.8, 1.44), (-.15, 1.49), (.25, 1.46), (.5, 1.37), (1.35, .93), (1.6, .86), (2.0, .74), (2.17, .62), (2.24, .3)],
  win=[[(-.12, .95), (.98, .93), (.46, 1.31), (-.12, 1.37)], [(-1.12, .98), (-.19, .955), (-.19, 1.37), (-.9, 1.31)], [(1.04, .93), (1.2, .92), (.7, 1.2), (.62, 1.24)]],
  seam=[[(.98, .3), (1.08, .7), (1.0, .92)], [(-.155, .27), (-.155, .95)], [(-.86, .42), (-1.1, .75), (-1.16, .97)], [(.98, .3), (-.155, .27), (-.84, .28)]], handle=[(-.02, .83), (-.98, .85)], mirror=(.98, 1.0),
  front=dict(glass=[(-.68, .98), (.68, .98), (.54, 1.38), (-.54, 1.38)], parts=[((.62, .26, .4), BLK, 3), ((.3, .56, .6), BLK, 3)], wx=1.3, wz=.97), rear=[(-.62, 1.12), (.62, 1.12), (.5, 1.36), (-.5, 1.36)],
  head=(.5, .84, .56, .69), tail=(.52, .82, .74, .98), bump=((.22, .5, "#ffffff", 2), (.24, .55, "#ffffff", 2)), plate=(.42, .66))
OR = "#d8571c"
def busx(p, hi):
    for sg in (1, -1): p.cyl((3.3, sg*.98, 2.28), (3.62, sg*1.22, 2.1), .018, BLK, 3, 6); p.box((3.64, sg*1.24, 1.92), (.1, .19, .36), BLK, 3, .03 if hi else 0, 2); p.box((3.585, sg*1.24, 1.92), (.01, .15, .31), "#9fb0b8", 4)
    p.box((-.6, 0, 2.68), (1.7, 1.25, .2), "#eceae4", 3, .07 if hi else 0, 3); p.box((1.7, 0, 2.63), (.6, .6, .1), "#eceae4", 3, .03 if hi else 0)
    p.box((3.47, 0, 2.36), (.03, 1.1, .2), "#0b0c0d", 4); p.box((3.488, 0, 2.36), (.006, .95, .13), "#e8a23a", 9)
bus = dict(L=6.99, W=2.06, r=.39, bot=.3, belt=1.28, tum=.07, wx=(2.05, -1.95), wheel="cap", taper=.02, rc=.2, rr=.2, crown=.05, up=.02,
  top=[(-3.495, .4), (-3.49, 1.3), (-3.45, 2.25), (-3.36, 2.5), (-3.0, 2.59), (0, 2.6), (2.9, 2.59), (3.2, 2.5), (3.34, 2.3), (3.44, 1.4), (3.48, 1.2), (3.495, .4)],
  win=[[(x, 1.36), (x+1.0, 1.36), (x+1.0, 2.14), (x, 2.14)] for x in (-3.2, -2.14, -1.08, -.02)]+[[(1.06, 1.36), (1.75, 1.36), (1.75, 2.14), (1.06, 2.14)], [(1.88, .62), (2.5, .62), (2.5, 2.14), (1.88, 2.14)], [(2.62, 1.2), (3.2, 1.2), (3.12, 2.14), (2.62, 2.14)]],
  sideband=[([(-3.4, .92), (1.8, .92), (1.8, 1.06), (-3.4, 1.06)], OR, 3), ([(-3.4, .5), (1.8, .5), (1.8, .82), (-3.4, .82)], OR, 3), ([(2.56, .5), (3.4, .5), (3.4, 1.0), (2.56, 1.0)], OR, 3), ([(-3.4, 2.24), (3.1, 2.24), (3.1, 2.3), (-3.4, 2.3)], OR, 3)],
  seam=[[(1.82, .4), (1.82, 2.2)], [(2.55, .4), (2.55, 2.2)], [(2.19, .6), (2.19, 2.16)], [(-3.3, .5), (-2.5, .5), (-2.5, 1.0), (-3.3, 1.0), (-3.3, .5)]], handle=[(1.95, 1.05)], extra=[busx],
  front=dict(glass=[(-.93, 1.3), (.93, 1.3), (.88, 2.26), (-.88, 2.26)], parts=[((.5, .86, 1.0), BLK, 3), ((1.0, .5, .62), OR, 3), ((.6, .66, .76), BLK, 3)], wx=3.5, wz=1.32), rear=[(-.8, 1.42), (.8, 1.42), (.76, 2.15), (-.76, 2.15)],
  head=(.62, .9, .74, .98), tail=(.74, .92, .74, 1.2), turn=(.62, .9, 1.02, 1.08), bump=((.36, .6, "#e9e7e0", 3), (.36, .62, "#e9e7e0", 3)), plate=(.5, .82), lamp_side=0)
CARS = {"car0": sedan, "car1": van, "car2": kei, "car3": bus, "car4": hatch, "car5": {**van, "taxi": 1, "sign": (.3, 1.8)}}
