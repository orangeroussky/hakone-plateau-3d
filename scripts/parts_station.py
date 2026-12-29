"""箱根湯本駅のホーム: data/station.json(元データの屋根の折れ目・線路・ホーム形状)に沿って造形する。原点は駅の中央、x:東 y:北 z:標高差
 st0=波形屋根とアーチ壁 / stp=ホーム・線路・柵・石積み / stt=停車中の列車(小田急70000形GSE風の7両と赤い通勤電車4両。ロゴなし)"""
from parts_lib import *
from parts_bridge import beam, stones
import json, pathlib
S = json.load(open(pathlib.Path(__file__).resolve().parent.parent/"data/station.json")); O = np.array(S["o"]); F = np.array(S["F"])-O; B = np.array(S["B"])-O; zx, zv = np.array(S["z"]).T; zt = lambda x: float(np.interp(x+O[0], zx, zv))
PANEL, WHITE, TRIM, ROOF, BROWN, STEEL, CONC = "#c3b7ab", "#dddad2", "#5d4f47", "#7d6c66", "#33251e", "#c9c8c2", "#8d897f"
V0, RISE = 8.4, 1.75; prof = lambda t: V0+RISE*(1-abs(2*t-1)**2.3); vec = lambda p, z: Vector((float(p[0]), float(p[1]), float(z)))
def face_wall(p, a, b, foot, n, hi, inset=0, col=PANEL, open_=True):
    """波形の頂部を持つ壁。アーチの開口・厚み・白い縁を付ける"""
    L = np.hypot(*(b-a)); d = (b-a)/L; nn = np.array([d[1], -d[0]]); T = .34; at = lambda t, off: a+d*L*t+nn*off
    t = (1-np.cos(np.linspace(0, math.pi, n+1)))/2; e = .30/L; q = np.clip((t-e)/(1-2*e), 0, 1); crown = V0-1.0; za = foot(t)+(crown-foot(t))*np.sqrt(np.maximum(0, 1-(2*q-1)**2))
    top = np.array([prof(x) for x in t])
    for off, s in ((0, 1), (-T, -1)): p.grid([[vec(at(x, off), u), vec(at(x, off), v)] for x, u, v in zip(t, za, top)][::s], col, 13)
    p.grid([[vec(at(x, 0), u), vec(at(x, -T), u)] for x, u in zip(t, za)], WHITE, 3)      # 開口の内側
    w = .30; c = np.column_stack([t*L, za]); g = np.gradient(c, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; out = np.column_stack([-g[:, 1], g[:, 0]])
    R = []
    for (x, z), (ox, oz) in zip(c, out):      # 白い縁: 外へ7cm張り出す帯
        x2 = min(max(x+ox*w, .02), L-.02); z2 = z+oz*w; R.append([vec(a+d*x-nn*T*.3, z), vec(a+d*x+nn*.08, z), vec(a+d*x2+nn*.08, z2), vec(a+d*x2-nn*.01, z2)])
    p.grid(R, WHITE, 3)
def shell(p, a, b, c, d, n, hi):
    """かまぼこ屋根: 道路側 a→b, 山側 c→d"""
    u = (b-a)/np.hypot(*(b-a)); nn = np.array([u[1], -u[0]]); t = np.linspace(0, 1, n+1); m = 7 if hi else 2; rows = np.linspace(0, 1, m); pt = lambda x, v: (a+(b-a)*x+nn*.45)*(1-v)+(c+(d-c)*x)*v
    p.grid([[vec(pt(x, v), prof(x)+.16) for v in rows] for x in t], ROOF, 13); p.grid([[vec(pt(x, v), prof(x)) for v in rows] for x in t][::-1], "#6f655c", 13)
    p.grid([[vec(pt(x, 0), prof(x)-.10), vec(pt(x, 0)+nn*.05, prof(x)-.10), vec(pt(x, 0)+nn*.05, prof(x)+.26), vec(pt(x, 0), prof(x)+.26)] for x in t], TRIM, 3)
    p.grid([[vec(pt(x, 1), prof(x)-.10), vec(pt(x, 1), prof(x)+.2)] for x in t], TRIM, 3)
    for v in ((.18, .36, .54, .72, .9) if hi else ()):      # 白いアーチ梁
        P = [vec(pt(x, v), prof(x)-.12) for x in t[::2]]
        for q, r in zip(P, P[1:]): beam(p, q, r, .13, .24, STEEL, 3)
def roof(hi):
    p = Part(); n = 40 if hi else 16; N = len(F)-1; gz = np.array([zt(q[0])+.62 for q in F])
    for i in range(N):
        a, b = F[i], F[i+1]; c, d = B[i]; face_wall(p, a, b, lambda t, i=i: gz[i]+(gz[i+1]-gz[i])*t, n, hi); shell(p, a, b, c, d, n//2, hi)
        L = np.hypot(*(d-c)); t = np.linspace(0, 1, n//2+1); p.grid([[vec(c+(d-c)*x, V0-.35), vec(c+(d-c)*x, prof(x))] for x in t], PANEL, 13)      # 山側の妻
        beam(p, vec(c, V0-.3), vec(d, V0-.3), .3, .45, STEEL, 3)
        if i and np.hypot(*(B[i-1][1]-c)) > .5: p.quad([vec(F[i], V0+.02), vec(c, V0+.02), vec(B[i-1][1], V0+.02)], ROOF, 13)
    for i, q in enumerate(F):      # 谷: 縦樋の白い柱と大梁、足元の石柱
        k = np.array([.296, -.955]); w = q+k*.10; g = S["gf"][i]; p.box(vec(w, (V0+gz[i]+.2)/2), (.26, .26, V0-gz[i]-.2), WHITE, 3, .02 if hi else 0, 1, Matrix.Rotation(.3, 4, "Z")); h = gz[i]-g+.7
        p.box(vec(q-k*.1, g+h/2-.5), (1.0, .85, h), "#5d5850", 10, .04 if hi else 0, 1, Matrix.Rotation(.3, 4, "Z"))
        for e in {tuple(B[min(i, N-1)][0] if i < N else B[-1][1]), tuple(B[i-1][1] if i else B[0][0])}:
            e = np.array(e); beam(p, vec(q, V0-.32), vec(e, V0-.32), .26, .55, STEEL, 3); z = zt(e[0]); p.cyl(vec(e, z-.2), vec(e, V0-.2), .19, STEEL, 3, 12 if hi else 6)
            m = q+(e-q)*.52; p.cyl(vec(m, zt(m[0])+.9), vec(m, V0-.4), .16, STEEL, 3, 14 if hi else 6)
    M = (F[:-1]+F[1:])/2; C = np.array([m+((b[0]+b[1])/2-m)*k for m, b in zip(M, B) for k in (.42,)]); C2 = np.array([m+((b[0]+b[1])/2-m)*.72 for m, b in zip(M, B)])
    for K in (C, C2):      # 蛍光灯の列
        for q, r in zip(K, K[1:]):
            D = r-q; n_ = 5 if hi else 1
            for j in range(n_): beam(p, vec(q+D*(j+.06)/n_, zt(q[0])+4.35), vec(q+D*(j+.94)/n_, zt(r[0])+4.35), .16, .07, "#f4f3ea", 9)
            beam(p, vec(q, zt(q[0])+4.46), vec(r, zt(r[0])+4.46), .22, .1, STEEL, 3)
            if hi: [p.cyl(vec(q+D*u, zt(q[0])+4.5), vec(q+D*u, V0+.9), .018, "#4b4b4b", 3, 5) for u in (.15, .5, .85)]
    return p
def base(hi):
    p = Part(); H = 1.02; W3 = lambda T, h, off=0: [[(x-O[0], y-O[1], zt(x-O[0])+h) for x, y in t] for t in T]
    for T, h, col in ((S["top"], H, "#7c6251"), (S["white"], H+.012, "#b9b5aa"), (S["yellow"], H+.02, "#c79a22")):
        for t in W3(T, h): p.quad(t, col, 0)
    for r in S["edge"]:
        r = np.array(r)-O
        for a, b in zip(r, r[1:]):
            if np.hypot(*(b-a)) > .02: p.quad([vec(a, zt(a[0])-.3), vec(b, zt(b[0])-.3), vec(b, zt(b[0])+H), vec(a, zt(a[0])+H)], CONC, 10)
    for i, (a, b) in enumerate(zip(F, F[1:])):      # 石積みと茶色の柵
        L = np.hypot(*(b-a)); d = (b-a)/L; n = np.array([d[1], -d[0]]); g0, g1 = S["gf"][i], S["gf"][i+1]; z0, z1 = zt(a[0])+.62, zt(b[0])+.62
        A, C, D, E = a+n*.2, b+n*.2, b-n*.25, a-n*.25
        for q in ([vec(A, g0-.6), vec(C, g1-.6), vec(C, z1), vec(A, z0)], [vec(A, z0), vec(C, z1), vec(D, z1), vec(E, z0)], [vec(D, g1-.6), vec(E, g0-.6), vec(E, z0), vec(D, z1)]): p.quad(q, "#4f4b44", 10)
        beam(p, vec(a, z0+.03), vec(b, z1+.03), .52, .1, "#827d72", 10)
        if hi:
            P = []
            for k in range(3):
                for j in range(int(L/.42)):
                    t = (j+.5*(k%2)+.3)*.42/L; h0 = g0+(g1-g0)*t; h1 = z0+(z1-z0)*t
                    if t < 1: P.append(vec(a+d*L*t+n*.13, h0+(h1-h0)*(k+.4)/3))
            stones(p, P, .235, hi)
        for h in ((.22, .40, .58, .76, .94) if hi else (.6,)): beam(p, vec(a, z0+h), vec(b, z1+h), .04, .14 if hi else .8, BROWN, 0)
        for t in np.linspace(.04, .96, 8 if hi else 3): q = a+d*L*t; p.box(vec(q-n*.05, z0+(z1-z0)*t+.55), (.07, .07, 1.05), BROWN, 0)
    lim = lambda x: -88 < x < 86
    for k, l in S["tracks"].items():      # 枕木と締結まわり
        l = np.array(l)-O; s = np.r_[0, np.cumsum(np.hypot(*np.diff(l, axis=0).T))]
        for u in (np.arange(.4, s[-1], .72) if hi else ()):
            q = np.array([np.interp(u, s, l[:, j]) for j in (0, 1)]); r = np.array([np.interp(u+.1, s, l[:, j]) for j in (0, 1)])
            if lim(q[0]): p.box(vec(q, zt(q[0])+.135), (.22, 2.1, .13), "#6f6a62", 10, 0, 1, Matrix.Rotation(math.atan2(*(r-q)[::-1]), 4, "Z"))
        if k == "235600773":      # 車止め
            q, r = l[0], l[1]; e = (q-r)/np.hypot(*(q-r)); R = Matrix.Rotation(math.atan2(e[1], e[0]), 4, "Z"); p.box(vec(q+e*.2, zt(q[0])+.75), (.7, 2.3, 1.5), "#a19d93", 10, .04, 1, R); p.box(vec(q-e*.17, zt(q[0])+1.0), (.06, 1.1, .32), "#b3231d", 3, 0, 1, R)
    w = np.array(S["wall"]); w[:, :2] -= O      # 山側の擁壁
    top = np.clip(w[:, 2], [zt(x)+.6 for x in w[:, 0]], [zt(x)+5.5 for x in w[:, 0]]); p.grid([[vec(q, zt(q[0])-.5), vec(q+np.array([-.12, .35])*(z-zt(q[0]))/5, z), vec(q+np.array([-.2, .7]), z)] for q, z in zip(w[:, :2], top)], "#77776c", 10)
    if hi:      # 売店(赤い庇)・案内板・ベンチ
        c = np.array([33., 57.])-O; z = zt(c[0])+H; R = Matrix.Rotation(.36, 4, "Z"); T = Matrix.Translation(vec(c, z)) @ R; bx = lambda x, y, h, d, col, e=0: p.box(T @ Vector((x, y, h)), d, col, e, 0, 1, R)
        bx(0, 0, .5, (4.6, 2.4, 1.0), "#8c1a16", 3); bx(0, 0, 2.55, (5.2, 3.0, .14), STEEL, 3); bx(1.6, 0, 1.7, (1.2, 2.3, 1.5), "#c2241c", 3); bx(-.8, 0, 1.7, (2.6, 1.5, 1.3), "#d8c49a", 9); r0 = [(-2.3, -1.2), (2.3, -1.2), (2.3, 1.2), (-2.3, 1.2)]
        p.grid([[T @ Vector((x*(1+.2*k), y*(1+.2*k), 2.62+1.1*k)) for k in (0, .5, 1)] for x, y in r0+r0[:1]], "#d2301d", 3)
        for t in range(1, 8):
            m = (F[t]+F[t+1])/2; e = (B[t][0]+B[t][1])/2; c = m+(e-m)*.5; z = zt(c[0])+H; a = math.atan2(*(F[t+1]-F[t])[::-1]); R = Matrix.Rotation(a, 4, "Z")
            p.box(vec(c, z+.42), (1.7, .45, .06), "#6b4a30", 0, 0, 1, R); p.box(vec(c+np.array([-math.sin(a), math.cos(a)])*.2, z+.7), (1.7, .05, .4), "#6b4a30", 0, 0, 1, R); [p.box(vec(c+np.array([math.cos(a), math.sin(a)])*k, z+.2), (.06, .4, .4), "#3a3a3a", 0, 0, 1, R) for k in (-.7, .7)]
    return p
# ---------- 列車 ----------
def section(zs, ws): return lambda z: float(np.interp(z, zs, ws))
def car(L, hi, col, roofc, skirt, wins, doors, wz, w=1.36, top=3.62, stripe=None, nose=None):
    """1両。x:0..L。nose=(勾配関数) があれば x=0 側を先頭形状にする"""
    p = Part(); sh = section([.95, 1.25, 2.3, 2.9, 3.2, 3.42, 3.56, top], [w-.05, w, w, w-.05, w-.16, w-.4, w-.75, 0]); Z = [.95, 1.25, 1.75, 2.3, 2.9, 3.2, 3.42, 3.56, top]
    if nose is None:
        ring = [(-sh(z), z) for z in Z]+[(sh(z), z) for z in Z[-2::-1]]; X = [.12, L-.12]
        g = p.grid([[(x, y, z) for y, z in ring] for x in X][::-1], col, 14)
        for x in X: p.quad([(x, y, z) for y, z in (ring if x < 1 else ring[::-1])], "#3b3d3f", 0)
    else:
        P = []
        for z in Z:
            h = max(sh(z), .02); x0 = nose(z); r = min(.62, h*.8); U = [(L-.12, -h), (L*.5, -h), (x0+1.9, -h)]+[(x0+.10*(1-abs(y)/h)*0+r*.75-r*.75*math.sin(a), y0) for a in np.linspace(0, math.pi/2, 6) for y0 in [-(h-r+r*math.cos(a))] for y in [y0]]; U += [(x0-.06, -(h-r)*.5), (x0-.08, 0)]; P.append([(x, y, z) for x, y in U]+[(x, -y, z) for x, y in U[-2::-1]])
        g = p.grid(P, col, 14); p.quad([(L-.12, y, z) for y, z in [(-sh(z), z) for z in Z]+[(sh(z), z) for z in Z[-2::-1]]][::-1], "#3b3d3f", 0)
    p.bm.normal_update()
    for f in p.bm.faces:
        if f.calc_center_median().z > 3.3 and abs(f.normal.x) < .9: p.paint([f], roofc, 14)
    if stripe:
        for z0, z1, c in stripe: p.region([(-.5, z0), (L+.5, z0), (L+.5, z1), (-.5, z1)], (0, 2), lambda c_, n_: abs(n_.y) > .35, c, 14)
    for s in (1, -1):
        side = lambda c_, n_, s=s: c_.y*s > 0 and abs(n_.y) > .5
        for a, b in wins: p.region(rounded([(a, wz[0]), (b, wz[0]), (b, wz[1]), (a, wz[1])], .09, 1 if not hi else 2), (0, 2), side, "#171d21", 12, ("#23262a", 3) if hi else None, .035, -.012)
        for a in (doors if hi else ()):
            p.region([(a, 1.12), (a+.95, 1.12), (a+.95, 2.98), (a, 2.98)], (0, 2), side, col, 14, ("#4a1512", 3), .015, -.02); p.region(rounded([(a+.25, 1.95), (a+.7, 1.95), (a+.7, 2.75), (a+.25, 2.75)], .07, 1), (0, 2), side, "#171d21", 12)
    x0 = 1.5 if nose else .12
    p.box(((x0+L-.12)/2, 0, .62), (L-.12-x0, 2*w-.16, .68), skirt, 3, 0)
    for x in (3.4, L-3.4):
        p.box((x, 0, .45), (3.1, 2*w-.1, .75), "#1b1b1c", 0)
        if hi:
            for d in (-1.05, 1.05):
                for y in (-.62, .62): p.cyl((x+d, y-.06, .43), (x+d, y+.06, .43), .42, "#4c4b49", 4, 18)
            for y in (w-.02, -w+.02): p.box((x, y, .5), (2.6, .08, .2), "#3b3b3c", 0, .03)
    p.box((L*.52, 0, top+.05), (3.4, 1.7, .24), roofc, 3, .06 if hi else 0)
    if hi: p.box((L*.8, 0, top+.03), (1.2, 1.2, .16), "#5b5f62", 3, .03)
    p.box((L+.0, 0, 2.1), (.3, 1.7, 2.2), "#222325", 0)
    return p
def gse(hi, head):
    RED_, RF, SK = "#cb3b26", "#7a2430", "#a4a6a8"; n = (lambda z: float(np.interp(z, [.95, 1.35, 1.75, 2.9, 3.2, 3.62], [.55, .22, .30, 1.15, 1.45, 2.4]))) if head else None
    p = car(20.2, hi, RED_, RF, SK, [(4.1, 5.0), (7.0, 10.6), (10.75, 14.3), (14.45, 17.4)] if head else [(2.6, 6.2), (6.35, 9.95), (10.1, 13.7), (13.85, 17.4)], [5.6, 18.2] if head else [1.2, 18.2], (1.78, 2.82), nose=n)
    if head:
        F_ = lambda c, nn: nn.x < -.25 and c.x < 3; p.region(rounded([(-1.08, 1.72), (1.08, 1.72), (.98, 2.92), (-.98, 2.92)], .12, 2), (1, 2), F_, "#141b1f", 12, ("#d9dadb", 3), .05, -.01)
        for s in (1, -1):
            p.region([(1.15, 1.78), (3.4, 1.78), (3.4, 2.82), (1.95, 2.82)], (0, 2), lambda c, nn, s=s: c.y*s > 0 and abs(nn.y) > .5, "#141b1f", 12, ("#d9dadb", 3), .05, -.01)
            p.box((1.5, s*.84, 3.17), (.16, .26, .12), "#fff4d8", 8, .02 if hi else 0); p.box((.32, s*.66, 1.2), (.1, .1, .1), "#c21a14", 5)
        k = 16 if hi else 8; M = Matrix.Translation((3.0, 0, 3.34)); G = []      # 運転台のドーム
        for a in np.linspace(0, math.pi/2, k//2+1): G.append([M @ Vector(((-1.75 if math.cos(b) > 0 else -1.9)*math.cos(b)*math.cos(a), .98*math.sin(b)*math.cos(a), .72*math.sin(a))) for b in np.linspace(-math.pi/2, math.pi/2, k+1)])
        p.grid(G, "#1a2126", 4); G = [[M @ Vector((x, .98*math.cos(a)*q, .72*math.sin(a)*q)) for a in np.linspace(0, math.pi, k+1)] for x, q in ((0, 1.0), (1.2, .92), (3.2, .5))]; p.grid(G, RF, 14)
        p.box((.95, 0, .62), (1.5, 2.2, .6), SK, 3, .12 if hi else 0)
    return p
def local(hi, head):
    n = (lambda z: float(np.interp(z, [.95, 2.0, 3.62], [.16, .18, .42]))) if head else None; w = [(a+1.5, a+3.5) for a in (1.2, 6.1, 11.0)]+[(17.6, 18.9)]
    p = car(19.8, hi, "#b51f26", "#6d6f71", "#4b4d4f", w, [1.35, 6.3, 11.2, 16.1], (1.9, 2.75), stripe=[(1.55, 1.64, "#dcdad4"), (2.98, 3.06, "#dcdad4")], nose=n)
    if head: p.region(rounded([(-1.1, 1.95), (1.1, 1.95), (1.02, 2.95), (-1.02, 2.95)], .1, 2), (1, 2), lambda c, nn: nn.x < -.4 and c.x < 2, "#141b1f", 12, ("#23262a", 3), .05, -.01); [p.box((.14, s*.92, 1.42), (.1, .3, .13), "#fff4d8", 8) for s in (1, -1)]
    return p
def trains(hi):
    p = Part()
    for keys, make, L, n, s0 in ((("235600773",), gse, 20.2, 7, 1.8), (("235600772",), local, 19.8, 4, None)):
        l = np.array(S["tracks"][keys[0]])-O; l = l if l[0, 0] < l[-1, 0] else l[::-1]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(l, axis=0).T))]; at = lambda u: np.array([np.interp(u, s, l[:, j]) for j in (0, 1)]); s0 = s0 if s0 is not None else 2.; H_, M_ = make(hi, True), make(hi, False)
        for i in range(n):
            a, b = s0+i*L+3.4, s0+(i+1)*L-3.4
            if b+3.4 > s[-1]: print("track end", keys, i); break
            P, Q = at(a), at(b); zp, zq = zt(P[0])+.24, zt(Q[0])+.24; X = (vec(Q, zq)-vec(P, zp)).normalized(); Y = Vector((0, 0, 1)).cross(X).normalized(); Z = X.cross(Y); c = (vec(P, zp)+vec(Q, zq))/2; R = Matrix((X, Y, Z)).transposed().to_4x4()
            tail = i == n-1; o = Matrix.Translation(c) @ R; o = o @ Matrix.Rotation(math.pi, 4, "Z") if tail else o; p.merge(H_ if i == 0 or tail else M_, o @ Matrix.Translation((-L/2, 0, 0)))
    return p
JOBS = {"st0": roof, "stp": base, "stt": trains}
