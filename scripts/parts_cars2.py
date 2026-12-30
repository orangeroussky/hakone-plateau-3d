"""乗用車: 制御点の粗い殻を Blender の Catmull-Clark 細分割で曲面にし、窓・灯火・ドアの隙間・グリルを彫り込む(特定の車種・メーカーの意匠や紋章は使わない)
 +x が前、y が左、z が上 (m)"""
from parts_lib import *
from parts_cars import wheel, CARS as OLD
BLK, GB, CHR, GLS, RUB = "#0c0d0f", "#08090a", "#c6cacc", "#10181c", "#0a0a0b"
def pchip(P):
    P = np.array(P, float); P = P[np.argsort(P[:, 0])]; x, y = P.T; h = np.diff(x); d = np.diff(y)/h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x)-1):
        if d[i-1]*d[i] > 0: w1, w2 = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (w1+w2)/(w1/d[i-1]+w2/d[i])
    def f(q):
        q = np.clip(q, x[0], x[-1]); i = np.clip(np.searchsorted(x, q)-1, 0, len(h)-1); t = (q-x[i])/h[i]; return (2*t**3-3*t*t+1)*y[i]+(t**3-2*t*t+t)*h[i]*m[i]+(-2*t**3+3*t*t)*y[i+1]+(t**3-t*t)*h[i]*m[i+1]
    return f
class Body:
    def __init__(b, S):
        b.S = S; b.hl, b.hw = S["L"]/2, S["W"]/2; b.top = pchip(S["top"]); b.belt = pchip(S["belt"]); b.plan = pchip(S["plan"]); b.H = max(z for _, z in S["top"]); b.sill = pchip(S.get("sill", [(-b.hl, .30), (-b.hl+.5, .2), (0, .19), (b.hl-.5, .19), (b.hl, .24)]))
    def rows(b, x):
        S = b.S; w = b.hw*float(b.plan(x)); zs, zb, zt = float(b.sill(x)), float(b.belt(x)), float(b.top(x)); zt = max(zt, zb+.012); h = min(1, max(0, (zt-zb)/(b.H-zb))); g = min(1, h*4); yb = w*S.get("ybelt", .955); yr = yb*.86*(1-h)+b.hw*S["roof"]*h; hood = 1-g
        y5 = yb*.80*hood+yr*g; z5 = (zb+(zt-zb)*.80)*hood+(zt-.075*min(1, h*2.2)-.02)*g
        return [(w*.93, zs), (w*.985, zs+.09), (w*.982, zs+(zb-zs)*.48), (w*1.0, zb-.085-.02*g), (yb+.012*(1-g), zb), (y5, z5), (y5*.70, zt-.022*g-.012*hood), (0, zt)]
    def y_side(b, x, z): R = b.rows(x); return float(np.interp(z, [r[1] for r in R[:6]], [r[0] for r in R[:6]]))
def shell(S, lv):
    b = Body(S); X = S["st"]; cut = [b.hl-F["round"]-max(F["dx"])-.07 for F in (S["nose"], S["back"])]; X = [X[0]]+[x for x in X[1:-1] if -cut[1] < x < cut[0]]+[X[-1]]; nx = len(X); G = [[(x, *r) for r in b.rows(x)] for x in X]
    for e, sg, F in ((0, 1, S["nose"]), (-1, -1, S["back"])):      # 両端: 平面で丸く、側面で寝かせる
        R = b.rows(X[e]); hw = R[2][0]
        for j in range(8): y = R[j][0]; dz = F["dx"][min(j, 4)]; G[e][j] = (sg*(b.hl-dz-F["round"]*(abs(y)/hw)**2.4), y, R[j][1])
    V, idx = [], {}
    def add(q):
        k = tuple(round(v, 5) for v in q)
        if k not in idx: idx[k] = len(V); V.append(q)
        return idx[k]
    F_, CR = [], {}
    def face(q, tag=0):
        i = [add(p) for p in q]; j = [v for n, v in enumerate(i) if v not in i[:n]]
        if len(j) > 2: F_.append(j)
    cr = lambda a, c, w: CR.__setitem__(frozenset((add(a), add(c))), w)
    for s in (1, -1):
        m = lambda q: (q[0], q[1]*s, q[2])
        for i in range(nx-1):
            for j in range(7): q = [m(G[i][j]), m(G[i+1][j]), m(G[i+1][j+1]), m(G[i][j+1])]; face(q if s < 0 else q[::-1])
            cr(m(G[i][3]), m(G[i+1][3]), S.get("crease", .45)); cr(m(G[i][4]), m(G[i+1][4]), .5); cr(m(G[i][0]), m(G[i+1][0]), .8)
        for e, sg, F in ((0, 1, S["nose"]), (-1, -1, S["back"])):      # 顔と後ろ姿
            T = [G[e][j] for j in (4, 5, 6, 7)]; C = [[None]*4 for _ in range(5)]; hw = b.rows(X[e])[2][0]
            for r in range(5):
                for k in range(4):
                    if k == 0: C[r][k] = G[e][r]
                    elif r == 4: C[r][k] = T[k]
                    else: y = T[k][1]; C[r][k] = (sg*(b.hl-F["dx"][r]-F["round"]*(abs(y)/hw)**2.4), y, G[e][r][2]+F.get("dz", (0,)*5)[r]*(1-abs(y)/hw))
            for r in range(4):
                for k in range(3): q = [m(C[r][k]), m(C[r][k+1]), m(C[r+1][k+1]), m(C[r+1][k])]; face(q if (s*sg) < 0 else q[::-1])
            for k in range(3): cr(m(C[4][k]), m(C[4][k+1]), F.get("edge", .5)); cr(m(C[0][k]), m(C[0][k+1]), .7); cr(m(C[2][k]), m(C[2][k+1]), F.get("bump", .35))
    for i in range(nx-1): a, c = G[i][0], G[i+1][0]; face([(a[0], a[1], a[2]), (c[0], c[1], c[2]), (c[0], -c[1], c[2]), (a[0], -a[1], a[2])][::-1])
    me = bpy.data.meshes.new("cage"); me.from_pydata(V, [], F_); me.update(); at = me.attributes.new("crease_edge", "FLOAT", "EDGE")
    for e in me.edges:
        w = CR.get(frozenset(e.vertices))
        if w: at.data[e.index].value = w
    o = bpy.data.objects.new("cage", me); bpy.context.scene.collection.objects.link(o); md = o.modifiers.new("s", "SUBSURF"); md.levels = md.render_levels = lv; md.subdivision_type = "CATMULL_CLARK"; ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = ev.to_mesh()
    p = Part(); p.bm.from_mesh(m2); p.L = p.bm.faces.layers.int.new("m") if not p.bm.faces.layers.int.get("m") else p.bm.faces.layers.int.get("m"); ev.to_mesh_clear(); bpy.data.objects.remove(o)
    bmesh.ops.recalc_face_normals(p.bm, faces=p.bm.faces); p.paint(p.bm.faces, "#ffffff", 2); p.bm.normal_update(); return b, p
def car(S, hi):
    b, p = shell(S, 2 if hi else 1); bm = p.bm; hl, hw, r = b.hl, b.hw, S["r"]
    for v in bm.verts:      # フェンダーの張り出し
        if abs(v.co.y) > hw*.8 and v.co.z < 1:
            for x in S["wx"]: d = math.hypot(v.co.x-x, v.co.z-r)-(r+.05); v.co.y += math.copysign(S.get("flare", .012)*math.exp(-(d/.085)**2), v.co.y)
    p.paint([f for f in bm.faces if f.normal.z < -.75 and f.calc_center_median().z < .36], "#0b0b0c", 3); bm.normal_update()
    rim = (RUB, 3) if hi else None; SD = lambda sg: (lambda c, n: n.y*sg > .3); FR = lambda sg, z0=0: (lambda c, n: n.x*sg > .12 and c.z > z0)
    zb = lambda x: float(b.belt(x)); z5 = lambda x: b.rows(x)[5][1]
    a0, a1 = S["dlo"]      # 側面ガラスの前端・後端
    def pane(x0, x1, m=.0):
        xs = np.linspace(x0, x1, 9 if hi else 5); lo_ = [(x, zb(x)+.028+m) for x in (x0, x1)]; up_ = [(x, max(z5(x)-S.get("rail", .03)-m, zb(x)+.03+m)) for x in xs[::-1]]; return lo_+up_
    for sg in (1, -1):
        F = SD(sg)
        for x in S["wx"]:
            R = r+.052; n = 28 if hi else 10; p.region([(x+R*math.cos(a), r+.012+R*math.sin(a)) for a in np.linspace(0, 2*math.pi, n, endpoint=False)], (0, 2), F, BLK, 3, delete=True); ys = b.y_side(x, r+.3); y = sg*(ys-.004); A = np.linspace(-.05, math.pi+.05, 22 if hi else 9)
            yy = lambda q, a, d: sg*(b.y_side(x+q*math.cos(a), max(r+q*math.sin(a), .25))+S.get("flare", .012)*math.exp(-((q-r-.05)/.085)**2)-d)
            G = [[(x+q*math.cos(a), yy(q, a, d), r+.012+q*math.sin(a)) for a in A] for q, d in ((R+.004, .0), (R-.010, .004), (R-.012, .03), (R-.012, .36))]; f = p.grid(G if sg < 0 else [g[::-1] for g in G], S.get("lipc", "#ffffff"), 3 if "lipc" in S else 2); p.paint(f[2*(len(A)-1):], "#060607", 3)
            wheel2(p, x, sg*(ys-.105), r, hi, S["wheel"])
        if "clad" in S:      # SUVの樹脂の縁取り
            for x in S["wx"]:
                A = np.linspace(-.02, math.pi+.02, 24 if hi else 9); G = [[(x+q*math.cos(a), sg*(b.y_side(x+q*math.cos(a), max(r+q*math.sin(a), .25))+o), r+.012+q*math.sin(a)) for a in A] for q, o in ((R+.075, .004), (R+.065, .016), (R-.0, .022), (R-.012, .0))]; p.grid(G if sg < 0 else [g[::-1] for g in G], "#1b1c1d", 0)
        P = pane(a0, a1); p.region(P, (0, 2), lambda c, n, sg=sg: n.y*sg > .3 and c.z > .7, GB, 14, rim, .006, -.003)
        for x0, x1 in S["panes"]: p.region(pane(x0, x1, .016), (0, 2), lambda c, n, sg=sg: n.y*sg > .3 and c.z > .7, GLS, 4, None)
        if S.get("chrome") and hi: p.region([(a0-.02, zb(a0)+.012), (a1+.02, zb(a1)+.012), (a1+.02, zb(a1)+.03), (a0-.02, zb(a0)+.03)], (0, 2), F, CHR, 4)
        if hi:
            for q in S["seam"]:
                q = [(x, zb(x)+.02 if z == "b" else z) for x, z in q]
                for (x0, z0), (x1, z1) in zip(q, q[1:]):
                    d = np.array([x1-x0, z1-z0]); l = np.hypot(*d); k = np.array([-d[1], d[0]])/l*.0042; u, v = np.array([x0, z0]), np.array([x1, z1]); p.region([u-k, v-k, v+k, u+k], (0, 2), F, "#040405", 3)
        for x, z in S["handle"]:
            y = b.y_side(x, z); p.box((x, sg*(y+.012), z), (.19, .024, .03), "#ffffff" if not S.get("hchr") else CHR, 2 if not S.get("hchr") else 4, .010 if hi else 0, 2)
            if hi: p.region([(x-.075, z-.03), (x+.075, z-.03), (x+.075, z+.03), (x-.075, z+.03)], (0, 2), F, "#121314", 3)
        x, z = S["mirror"]; y = b.y_side(x-.05, z-.05); p.box((x, sg*(y+.10), z+.02), (.10, .20, .135), "#ffffff", 2, .04 if hi else 0, 3); p.box((x-.048, sg*(y+.10), z+.022), (.012, .165, .102), "#93a5ad", 4, .003 if hi else 0); p.box((x+.02, sg*(y+.01), z-.03), (.07, .07, .035), BLK, 3)
        hi and p.box((x+.045, sg*(y+.12), z+.01), (.02, .1, .014), "#c96a17", 4)
        x0, x1 = S["wx"][1]+r+.1, S["wx"][0]-r-.1; zs = float(b.sill(0)); p.region([(x0-.05, zs-.05), (x1+.05, zs-.05), (x1+.05, zs+.055), (x0-.05, zs+.055)], (0, 2), F, "#131415", 3)
        if hi: xq = S["wx"][1]+.05; p.region(rounded([(xq-.09, zb(xq)-.27), (xq+.09, zb(xq)-.27), (xq+.09, zb(xq)-.12), (xq-.09, zb(xq)-.12)], .03), (0, 2), F, "#ffffff", 2, ("#0a0a0a", 3), .004, -.002)
    # 前後のガラス (黒い縁取り+ガラス)
    for sg, (z0, z1, w0, w1) in ((1, S["wind"]), (-1, S["rear"])):
        q = lambda m: rounded([(-w0+m, z0+m), (w0-m, z0+m), (w1-m, z1-m), (-w1+m, z1-m)], .07, 3 if hi else 1); f = lambda c, n, sg=sg: n.x*sg > .1 and c.z > z0-.05 and c.x*sg > -.3
        p.region(q(0), (1, 2), f, GB, 14, rim, .006, -.003); p.region(q(.035), (1, 2), f, GLS, 4)
    # 顔: グリル・開口・前照灯・尾灯
    for z0, z1, w0, w1, n in S["grille"]:
        p.region(rounded([(-w0, z0), (w0, z0), (w1, z1), (-w1, z1)], .03, 2 if hi else 1), (1, 2), FR(1), "#0a0b0c", 14, (S.get("gc", CHR), 4) if hi and n else rim, .012, -.02)
        if hi and n:
            for i in range(n): z = z0+(z1-z0)*(i+.5)/n; w = w0+(w1-w0)*(i+.5)/n-.03; [p.box((b.hl-xn(S, y, z)-.004, y, z), (.022, w/5+.004, (z1-z0)/n*.34), S.get("gb", CHR), 4, .003, 1, Matrix.Rotation(-yaw(S, y), 4, "Z")) for y in np.linspace(-w+w/10, w-w/10, 10)]
    for sg in (1, -1):
        for Q, col, e, rm in S["lamps"]:
            q = [(sg*y, z) for y, z in Q]; p.region(q, (1, 2), lambda c, n: n.x > .05 and c.x > hl-.75, col, e, rm if hi else None, .007, -.006)
        for cy, cz, R in S["beam"] if hi else []: p.region([(sg*cy+R*math.cos(t), cz+R*math.sin(t)) for t in np.linspace(0, 2*math.pi, 14 if hi else 6, endpoint=False)], (1, 2), lambda c, n: n.x > .05 and c.x > hl-.75, "#f2f6f7", 8, ("#7d868a", 4) if hi else None, R*.28, -.014)
        for Q, col, e, rm in S["tails"]: p.region([(sg*y, z) for y, z in Q], (1, 2), lambda c, n: n.x < -.05 and c.x < -hl+.6, col, e, rm if hi else None, .007, -.005)
    for sg, z in ((1, S["plate"][0]), (-1, S["plate"][1])):
        x = sg*(hl-xn(S, 0, z, sg)+.012); p.box((x, 0, z), (.014, .335, .168), S.get("pc", "#e4e6e0"), 3, .003 if hi else 0); p.box((x+sg*.008, 0, z-.018), (.004, .22, .06), S.get("pt", "#2f5d43"), 3); hi and p.box((x+sg*.008, 0, z+.052), (.004, .13, .026), S.get("pt", "#2f5d43"), 3)
    if hi:
        z0, z1, w0, w1 = S["wind"]; xw = max((x for x in np.linspace(-hl, hl, 400) if float(b.top(x)) >= z0), default=1.)
        for y in (-.5, .08): p.cyl((xw+.03, y, z0+.012), (xw-.10, y+.5, z0+.085), .008, RUB, 3, 6)
        p.box((-hl*.05, 0, .2), (S["L"]*.55, hw*1.2, .1), "#0a0a0a", 3)
        xr = S.get("fin", -hl*.45); zt = float(b.top(xr)); p.box((xr, 0, zt+.02), (.14, .03, .05), "#ffffff", 2, .012, 2); p.cyl((-hl+.4, -hw*.6, .25), (-hl+.15, -hw*.6, .245), .026, "#6e7274", 4, 10)
        if "hoodline" in S: 
            y0, xh0, xh1 = S["hoodline"]; [p.region([(xh1, sg*y0-.004), (xh0, sg*(y0-.03)-.004), (xh0, sg*(y0-.03)+.004), (xh1, sg*y0+.004)], (0, 1), lambda c, n: n.z > .5 and c.x > xh1-.05, "#050506", 3) for sg in (1, -1)]
    if S.get("taxi"):
        x, z = S["sign"]; z = float(b.top(x)) if z is None else z; p.box((x, 0, z+.085), (.13, .40, .12), "#f0ead0", 9, .035 if hi else 0, 3); p.box((x, 0, z+.018), (.17, .44, .03), BLK, 3); p.box((x+.067, 0, z+.085), (.006, .26, .05), "#27408a", 3)
    for z0, z1, c, e in S.get("band", []): [p.region([(-hl+.1, z0), (hl-.1, z0), (hl-.1, z1), (-hl+.1, z1)], (0, 2), SD(sg), c, e) for sg in (1, -1)]
    if S.get("rails"):
        for sg in (1, -1): X = np.linspace(-1.35, .45, 7 if hi else 3); [p.cyl((u, sg*(hw*S["roof"]*.86), float(b.top(u))-.035), (v, sg*(hw*S["roof"]*.86), float(b.top(v))-.035), .016, "#1a1b1c", 14, 8 if hi else 4) for u, v in zip(X, X[1:])]
    return p
def xn(S, y, z, sg=1):
    """鼻先からの引っ込み量"""
    F = S["nose"] if sg > 0 else S["back"]; b = Body(S); R = b.rows(S["st"][0 if sg > 0 else -1]); hw = R[2][0]; return float(np.interp(z, [R[j][1] for j in range(5)], F["dx"]))+F["round"]*(abs(y)/hw)**2.4+.012
def yaw(S, y): F = S["nose"]; hw = S["W"]/2; return -math.copysign(math.atan(2.4*F["round"]*(abs(y)/hw)**1.4/hw), y) if y else 0
def wheel2(p, x, y, r, hi, kind):
    """タイヤ+リム。kind: cap=鉄+カバー a5=5本 a10=細い10本"""
    sg = 1 if y > 0 else -1; M = Matrix.Translation((x, y, r)) @ Matrix.Rotation(-sg*math.pi/2, 4, "X"); R3 = M.to_3x3().to_4x4(); n = 36 if hi else 12; w = .2; rr = r*.70
    p.lathe([(rr*.96, -w/2), (r*.93, -w/2), (r*.985, -w*.38), (r, -w*.25), (r, w*.25), (r*.985, w*.38), (r*.95, w*.47), (r*.84, w/2+.006), (rr*1.04, w/2-.002), (rr, w/2-.010)] if hi else [(r*.93, -w/2), (r, -w*.3), (r, w*.3), (r*.94, w/2), (rr, w/2-.006)], "#131314", 3, n, M)
    if not hi: p.lathe([(rr, w/2-.006), (rr*.9, w/2-.03), (rr*.3, w/2-.02), (0, w/2-.012)], "#777b7e" if kind != "cap" else "#a4a8aa", 4, n, M); return
    p.lathe([(rr, w/2-.010), (rr*.985, w/2-.004), (rr*.955, w/2-.006), (rr*.93, w/2-.03), (rr*.90, w/2-.085)], "#b4b8ba", 4, n, M); p.lathe([(rr*.90, w/2-.085), (0, w/2-.095)], "#101112", 3, n, M); p.lathe([(rr*.62, w/2-.082), (rr*.60, w/2-.075), (rr*.25, w/2-.075)], "#6b6d6e", 4, 24, M)
    if kind == "cap":
        p.lathe([(rr*.95, w/2-.012), (rr*.8, w/2-.002), (rr*.55, w/2-.012), (rr*.45, w/2-.002), (rr*.2, w/2+.008), (0, w/2+.010)], "#a9adb0", 4, n, M)
        for k in range(12): a = k*math.pi/6; p.box(M @ Matrix.Rotation(a, 4, "Z") @ Vector((rr*.68, 0, w/2-.006)), (rr*.2, rr*.09, .008), "#202122", 3, 0, 1, R3 @ Matrix.Rotation(a, 4, "Z"))
        return
    N, tw, sp = (5, .17, .115) if kind == "a5" else (5, .10, .30)
    for k in range(N):
        for d in (-sp, sp):
            a = k*2*math.pi/N+d; q0, q1 = Vector((rr*.16*math.cos(k*2*math.pi/N+d*2), rr*.16*math.sin(k*2*math.pi/N+d*2), w/2-.028)), Vector((rr*.945*math.cos(a), rr*.945*math.sin(a), w/2-.012)); dv = q1-q0; ang = math.atan2(dv.y, dv.x); p.box(M @ ((q0+q1)/2), (dv.length, rr*tw, .03), "#b7bbbe" if kind == "a5" else "#8d9194", 4, .007, 1, R3 @ Matrix.Rotation(ang, 4, "Z"))
    p.lathe([(rr*.23, w/2-.05), (rr*.22, w/2-.016), (rr*.12, w/2-.008), (0, w/2-.006)], "#a9adb0", 4, 20, M); [p.cyl(M @ Vector((rr*.165*math.cos(a), rr*.165*math.sin(a), w/2-.02)), M @ Vector((rr*.165*math.cos(a), rr*.165*math.sin(a), w/2-.009)), .009, "#2b2d2e", 3, 6) for a in np.arange(5)*2*math.pi/5+.6]
HD, TR = "#2a3136", "#8e100f"
def st(hl, *m): return [hl, hl-.10, hl-.30, *m, -hl+.30, -hl+.10, -hl]
# --- ミニバン(箱形・3列) ---
_h = 2.36
minivan = dict(L=2*_h, W=1.76, r=.325, wx=(1.45, -1.42), wheel="a10", roof=.80, crease=.4, ybelt=.965, st=st(_h, 1.95, 1.6, 1.42, 1.2, .95, .72, .35, -.3, -1.0, -1.6, -1.95),
  top=[(_h, .93), (2.0, 1.02), (1.62, 1.10), (1.42, 1.16), (.95, 1.50), (.55, 1.74), (.2, 1.83), (-.5, 1.865), (-1.4, 1.85), (-1.95, 1.80), (-2.16, 1.70), (-_h, 1.12)], belt=[(_h, .84), (2.0, .93), (1.42, 1.0), (0, 1.02), (-1.9, 1.05), (-_h, 1.05)], plan=[(_h, .93), (2.05, .985), (1.5, 1), (-1.8, 1), (-2.1, .985), (-_h, .95)],
  nose=dict(dx=(.09, .03, .0, .02, .07), round=.17, edge=.5, bump=.3), back=dict(dx=(.07, .02, .0, .03, .06), round=.07, edge=.2, bump=.4), dlo=(1.12, -2.02), panes=[(.98, .16), (.07, -.98), (-1.07, -1.95)], rail=.045,
  seam=[[(1.02, .27), (1.05, .7), (1.13, "b")], [(.115, .25), (.115, 1.75)], [(-1.02, .3), (-1.02, 1.76)], [(1.02, .27), (.115, .25), (-1.0, .27)], [(-1.02, .90), (-2.05, .92)]], handle=[(.27, .90), (-.06, .90)], hchr=1, chrome=1, mirror=(1.05, 1.06),
  wind=(1.17, 1.72, .73, .62), rear=(1.14, 1.68, .70, .62), grille=[(.42, .80, .50, .62, 7), (.24, .36, .62, .56, 0)], beam=[(.60, .765, .036), (.71, .775, .036)],
  lamps=[([(.52, .70), (.95, .74), (.95, .86), (.60, .81)], HD, 4, (CHR, 4)), ([(.55, .705), (.93, .745), (.93, .757), (.55, .717)], "#eef3f5", 8, None), ([(.66, .32), (.80, .34), (.80, .50), (.70, .48)], "#141618", 14, None)],
  tails=[([(.66, .86), (.95, .86), (.95, 1.40), (.76, 1.40)], TR, 5, ("#3b0807", 4)), ([(.72, .90), (.90, .90), (.90, .98), (.72, .98)], "#cfcac0", 4, None), ([(-.6, .96), (.6, .96), (.6, 1.0), (-.6, 1.0)], CHR, 4, None)], plate=(.33, .78), hoodline=(.70, 1.95, 1.42), fin=-1.7)
# --- 軽トールワゴン ---
_h = 1.695
kei = dict(L=2*_h, W=1.475, r=.28, wx=(1.21, -1.21), wheel="cap", roof=.835, crease=.35, ybelt=.97, flare=.008, st=st(_h, 1.30, 1.12, .98, .78, .55, .3, -.2, -.7, -1.1, -1.34),
  top=[(_h, .90), (1.4, .985), (1.12, 1.05), (.95, 1.15), (.72, 1.46), (.5, 1.66), (.2, 1.745), (-.5, 1.775), (-1.2, 1.755), (-1.48, 1.68), (-_h, 1.10)], belt=[(_h, .83), (1.4, .91), (1.0, .98), (0, 1.0), (-1.4, 1.02), (-_h, 1.02)], plan=[(_h, .93), (1.42, .985), (1.1, 1), (-1.3, 1), (-1.5, .985), (-_h, .95)],
  nose=dict(dx=(.06, .015, .0, .015, .055), round=.13, edge=.5, bump=.3), back=dict(dx=(.05, .01, .0, .02, .035), round=.06, edge=.2, bump=.4), dlo=(.84, -1.46), panes=[(.72, -.10), (-.18, -.86), (-.94, -1.41)], rail=.045, sill=[(-_h, .27), (-1.3, .19), (0, .18), (1.3, .18), (_h, .22)],
  seam=[[(.80, .24), (.82, .7), (.86, "b")], [(-.14, .23), (-.14, 1.66)], [(-.90, .3), (-.90, 1.66)], [(.80, .24), (-.14, .23), (-.88, .25)]], handle=[(-.02, .87), (-.30, .87)], mirror=(.80, 1.05),
  wind=(1.13, 1.64, .60, .52), rear=(1.09, 1.60, .58, .53), grille=[(.62, .74, .36, .40, 3), (.24, .42, .48, .42, 0)], beam=[(.555, .72, .052)],
  lamps=[([(.44, .62), (.80, .62), (.80, .82), (.47, .82)], HD, 4, (CHR, 4)), ([(.46, .63), (.78, .63), (.78, .645), (.46, .645)], "#eef3f5", 8, None), ([(.50, .33), (.62, .33), (.62, .42), (.50, .42)], "#33383b", 4, None)],
  tails=[([(.58, .70), (.80, .70), (.80, 1.12), (.61, 1.12)], TR, 5, ("#3b0807", 4)), ([(.62, .80), (.78, .80), (.78, .88), (.62, .88)], "#cfcac0", 4, None)], plate=(.50, .62), pc="#d9b52a", pt="#1c1c1c", fin=-1.3)
# --- コンパクトハッチバック ---
_h = 2.02
hatch = dict(L=2*_h, W=1.695, r=.31, wx=(1.27, -1.26), wheel="a5", roof=.70, crease=.55, ybelt=.945, st=st(_h, 1.58, 1.27, 1.0, .82, .55, .28, -.15, -.7, -1.15, -1.5),
  top=[(_h, .74), (1.75, .84), (1.27, .94), (.98, 1.0), (.55, 1.26), (.2, 1.43), (-.15, 1.505), (-.6, 1.52), (-1.1, 1.48), (-1.5, 1.36), (-1.72, 1.20), (-_h, .98)], belt=[(_h, .69), (1.7, .78), (1.0, .90), (0, .95), (-1.2, 1.0), (-1.7, 1.0), (-_h, .95)], plan=[(_h, .90), (1.7, .97), (1.2, 1), (-1.2, 1), (-1.7, .97), (-_h, .93)],
  nose=dict(dx=(.09, .03, .0, .03, .10), round=.24, edge=.45, bump=.35), back=dict(dx=(.07, .02, .0, .04, .07), round=.13, edge=.3, bump=.45), dlo=(.90, -1.50), panes=[(.70, -.10), (-.17, -.88), (-.96, -1.36)], rail=.04,
  seam=[[(.84, .25), (.90, .6), (.93, "b")], [(-.135, .24), (-.135, 1.44)], [(-.80, .32), (-.92, .62), (-.92, 1.42)], [(.84, .25), (-.135, .24), (-.78, .28)]], handle=[(.0, .80), (-.72, .83)], mirror=(.78, .99),
  wind=(1.02, 1.42, .70, .55), rear=(1.10, 1.40, .62, .52), grille=[(.56, .63, .46, .50, 1), (.24, .44, .52, .60, 0)], gc="#2b2d2f", beam=[(.60, .665, .040), (.70, .68, .034)],
  lamps=[([(.46, .62), (.92, .66), (.92, .80), (.62, .735)], HD, 4, ("#8b9296", 4)), ([(.48, .622), (.88, .660), (.88, .672), (.48, .634)], "#eef3f5", 8, None), ([(.64, .30), (.76, .32), (.76, .44), (.66, .42)], "#33383b", 4, None)],
  tails=[([(.52, .80), (.92, .84), (.92, 1.03), (.58, .96)], TR, 5, ("#3b0807", 4)), ([(.56, .83), (.66, .84), (.66, .90), (.56, .89)], "#cfcac0", 4, None), ([(-.42, .24), (.42, .24), (.42, .36), (-.42, .36)], "#141516", 3, None)], plate=(.40, .72), hoodline=(.66, 1.72, 1.0), fin=-1.05)
# --- SUV ---
_h = 2.18
suv = dict(L=2*_h, W=1.82, r=.355, wx=(1.36, -1.30), wheel="a5", roof=.72, crease=.55, ybelt=.94, flare=.016, clad=1, st=st(_h, 1.75, 1.36, 1.02, .82, .52, .2, -.3, -.85, -1.35, -1.68),
  top=[(_h, .93), (1.85, 1.02), (1.36, 1.08), (1.0, 1.13), (.58, 1.40), (.2, 1.58), (-.2, 1.635), (-.8, 1.64), (-1.4, 1.58), (-1.72, 1.45), (-1.95, 1.22), (-_h, 1.08)], belt=[(_h, .86), (1.85, .95), (1.0, 1.03), (0, 1.07), (-1.3, 1.12), (-1.9, 1.12), (-_h, 1.04)], plan=[(_h, .91), (1.85, .975), (1.3, 1), (-1.3, 1), (-1.85, .975), (-_h, .94)], sill=[(-_h, .38), (-1.6, .27), (0, .25), (1.6, .25), (_h, .32)],
  nose=dict(dx=(.10, .03, .0, .02, .08), round=.20, edge=.5, bump=.35), back=dict(dx=(.08, .02, .0, .05, .08), round=.12, edge=.3, bump=.45), dlo=(.94, -1.72), panes=[(.74, -.12), (-.20, -.96), (-1.04, -1.56)], rail=.045, rails=1,
  seam=[[(.88, .31), (.94, .7), (.97, "b")], [(-.16, .30), (-.16, 1.56)], [(-.84, .38), (-1.0, .72), (-1.0, 1.52)], [(.88, .31), (-.16, .30), (-.82, .33)]], handle=[(.0, .93), (-.80, .96)], mirror=(.80, 1.13), chrome=1,
  wind=(1.15, 1.55, .74, .60), rear=(1.24, 1.54, .66, .56), grille=[(.60, .86, .44, .52, 4), (.33, .52, .62, .56, 0)], gc="#9da2a5", gb="#2c2f31", beam=[(.62, .82, .034), (.71, .83, .034)],
  lamps=[([(.55, .77), (.95, .79), (.95, .89), (.60, .87)], HD, 4, ("#8b9296", 4)), ([(.57, .775), (.92, .795), (.92, .806), (.57, .786)], "#eef3f5", 8, None), ([(.66, .42), (.80, .43), (.80, .55), (.68, .54)], "#33383b", 4, None)],
  tails=[([(.50, .93), (.96, .95), (.96, 1.09), (.56, 1.06)], TR, 5, ("#3b0807", 4)), ([(.56, .955), (.68, .96), (.68, 1.01), (.56, 1.0)], "#cfcac0", 4, None), ([(-.62, .34), (.62, .34), (.62, .55), (-.62, .55)], "#17181a", 0, None)], plate=(.48, .82), band=[(.25, .37, "#1b1c1d", 0)], hoodline=(.70, 1.85, 1.02), fin=-1.3)
# --- セダン(タクシー) ---
_h = 2.35
sedan = dict(L=2*_h, W=1.72, r=.315, wx=(1.42, -1.32), wheel="cap", roof=.70, crease=.55, ybelt=.945, st=st(_h, 1.9, 1.42, 1.08, .92, .62, .38, -.1, -.55, -.95, -1.25, -1.45, -1.62, -1.95),
  top=[(_h, .80), (2.1, .87), (1.42, .945), (1.06, .985), (.62, 1.28), (.32, 1.44), (0, 1.505), (-.45, 1.51), (-.85, 1.45), (-1.2, 1.26), (-1.5, 1.06), (-1.66, 1.02), (-2.1, 1.0), (-_h, .95)], belt=[(_h, .74), (2.05, .82), (1.1, .91), (0, .94), (-1.3, .97), (-2.0, .955), (-_h, .90)], plan=[(_h, .93), (2.05, .98), (1.4, 1), (-1.4, 1), (-2.0, .98), (-_h, .94)],
  nose=dict(dx=(.07, .02, .0, .015, .05), round=.14, edge=.6, bump=.4), back=dict(dx=(.06, .01, .0, .02, .04), round=.11, edge=.6, bump=.4), dlo=(.97, -1.38), panes=[(.76, -.02), (-.10, -.88), (-.96, -1.24)], rail=.035,
  seam=[[(.95, .25), (.98, .6), (1.0, "b")], [(-.06, .24), (-.06, 1.44)], [(-.84, .34), (-.93, .62), (-.93, 1.36)], [(.95, .25), (-.06, .24), (-.82, .27)]], handle=[(.08, .80), (-.72, .82)], hchr=1, chrome=1, mirror=(.84, .99),
  wind=(1.02, 1.42, .70, .56), rear=(1.06, 1.41, .66, .55), grille=[(.56, .74, .40, .42, 5), (.26, .40, .56, .52, 0)], beam=[(.555, .665, .050), (.685, .665, .044)],
  lamps=[([(.46, .58), (.92, .60), (.92, .76), (.47, .75)], HD, 4, (CHR, 4)), ([(.72, .44), (.90, .44), (.90, .49), (.72, .49)], "#c96a17", 4, None)],
  tails=[([(.46, .70), (.92, .70), (.92, .89), (.46, .89)], TR, 5, (CHR, 4)), ([(.50, .72), (.62, .72), (.62, .78), (.50, .78)], "#cfcac0", 4, None), ([(-.44, .70), (.44, .70), (.44, .72), (-.44, .72)], CHR, 4, None)], plate=(.42, .62), pc="#1d6b3a", pt="#e8eae4", taxi=1, sign=(-.05, None), hoodline=(.68, 2.05, 1.06), fin=-1.0)
for _S in (minivan, kei, hatch, suv, sedan): _S["st"] = sorted(set(round(x, 3) for x in _S["st"]), reverse=True)
CARS = {"car0": sedan, "car1": minivan, "car2": kei, "car4": hatch, "car5": {**minivan, "taxi": 1, "sign": (.0, None), "pc": "#1d6b3a", "pt": "#e8eae4"}, "car6": suv}
def slim(p, ang):
    """同じ色の平らな面をまとめて軽くする"""
    bm = p.bm; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); sm = {}
    for f in bm.faces: f.material_index = f[p.L]
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(ang), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
    for f in bm.faces: f[p.L] = f.material_index; f.material_index = 0; f.smooth = True
    return p
JOBS = {n: (lambda hi, S=S: slim(car(S, hi), 1.2 if hi else 9)) for n, S in CARS.items()}
