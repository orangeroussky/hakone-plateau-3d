"""滝の庭の地面 gdn: 苔・土・砂利の起伏、敷石、石橋、小石、草、落ち葉、ツワブキ。配置は garden.py。numpyで直接三角形を組む"""
import numpy as np, json, pathlib
_D = pathlib.Path(__file__).resolve().parent.parent/"data"
hexc = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)])
class Raw:
    """位置・法線・色・材質種別の三角形をためる (Part と同じ arrays() を持つ)"""
    def __init__(s, o): s.o = np.asarray(o, float); s.P, s.N, s.C, s.E = [], [], [], []
    def add(s, P, N, C, e):
        P = np.asarray(P, float).reshape(-1, 3); s.P.append(P-s.o); N = np.asarray(N, float); s.N.append(np.broadcast_to(N if N.ndim == 1 else N.reshape(-1, 3), P.shape)); s.C.append(np.broadcast_to(np.asarray(C, float), P.shape)); s.E.append(np.full(len(P), e))
    def arrays(s, name):
        P, N, C, E = (np.concatenate(q) for q in (s.P, s.N, s.C, s.E)); N = N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); sw = lambda a: np.column_stack([a[:, 0], a[:, 2], -a[:, 1]]); return sw(P), sw(N), np.clip(C, 0, 1), E.astype(float), None
def inst(R, V, F, N, pos, yaw, scl, col, e):
    """小さな形(V頂点,F三角形,N頂点法線)をまとめて複製"""
    c, s = np.cos(yaw)[:, None], np.sin(yaw)[:, None]; T = V[F].reshape(-1, 3); M = N[F].reshape(-1, 3); scl = np.asarray(scl, float); X = T[None]*scl[:, None]; U = M[None]/scl[:, None]; r = lambda a: np.stack([a[..., 0]*c-a[..., 1]*s, a[..., 0]*s+a[..., 1]*c, a[..., 2]], -1); R.add(r(X)+pos[:, None], r(U), np.repeat(col, len(T), 0), e)
def ico(n):
    """上半分だけの丸石 (n段)"""
    if n < 1: V = np.array([[0, 0, 1], *[[np.cos(a), np.sin(a), -.1] for a in np.arange(5)*1.2566]]); F = np.array([[0, i+1, (i+1) % 5+1] for i in range(5)]); return V, F, V
    k = 7; V = [[0, 0, 1]]+[[r*np.cos(a+o), r*np.sin(a+o), z] for r, z, o in ((.72, .70, 0), (1, .05, .45)) for a in np.arange(k)*2*np.pi/k]; F = [[0, i+1, (i+1) % k+1] for i in range(k)]
    for i in range(k): a, b, c, d = i+1, (i+1) % k+1, i+1+k, (i+1) % k+1+k; F += [[a, c, b], [b, c, d]]
    V = np.array(V); return V, np.array(F), V+np.array([0, 0, .15])
def slab(R, q, z, thick, bev, col, rng, hi, e=30):
    """角を面取りした石1枚。q=反時計回りの輪郭"""
    n = len(q); c = q.mean(0); zc = float(np.mean(z)); tl = rng.normal(0, .010, 2); dz = rng.uniform(-.008, .008); zz = z+dz+(q-c)@tl; d = q-c; L = np.linalg.norm(d, axis=1, keepdims=True); inn = q-d/np.maximum(L, 1e-6)*bev; out = d/np.maximum(L, 1e-6); up = np.array([-tl[0], -tl[1], 1.])+np.r_[rng.normal(0, .03, 2), 0]
    A = np.column_stack([inn, zz]); B = np.column_stack([q, zz-bev*.7]); D = np.column_stack([q, zz-thick]); C0 = np.array([*c, float(np.mean(zz))+.004]); j = np.roll(np.arange(n), -1); m = np.column_stack([out, np.full(n, .9)]); h = np.column_stack([out, np.full(n, .15)])
    T = np.stack([np.repeat(C0[None], n, 0), A, A[j]], 1); R.add(T, up, col, e)
    if hi:
        nr = np.stack([np.repeat(up[None], n, 0), m, m[j], np.repeat(up[None], n, 0), m[j], np.repeat(up[None], n, 0)], 1); R.add(np.stack([A, B, B[j], A, B[j], A[j]], 1), nr.reshape(-1, 3), col*.96, e)
    B = B if hi else A; R.add(np.stack([B, D, D[j], B, D[j], B[j]], 1), np.stack([h, h, h[j], h, h[j], h[j]], 1).reshape(-1, 3), col*.92, e)
def blades(R, pos, h, sp, n, cols, rng, w=.006, droop=.6):
    """草の株: 細い葉を放射状に"""
    m = len(pos); a = rng.uniform(0, 6.283, (m, n)); H = h[:, None]*rng.uniform(.55, 1.15, (m, n)); L = H*rng.uniform(.25, droop+.35, (m, n)); o = rng.normal(0, 1, (m, n, 2))*sp[:, None, None]; d = np.stack([np.cos(a), np.sin(a)], -1); s = np.stack([-d[..., 1], d[..., 0]], -1)*w; b = pos[:, None, :2]+o; z = np.broadcast_to(pos[:, None, 2], a.shape)
    p = lambda k, u, v: np.concatenate([b+d*(L*k)[..., None]+s*u, (z+H*v)[..., None]], -1); A, B, C, D, E = p(0, -1, 0), p(0, 1, 0), p(.38, .8, .72), p(.38, -.8, .72), p(1, 0, 1-.35*droop); T = np.stack([A, B, C, A, C, D, D, C, E], 2).reshape(-1, 3); K = cols[rng.integers(0, len(cols), (m, n))]*rng.uniform(.8, 1.15, (m, n, 1)); g = np.array([.7, .7, .95, .7, .95, .95, .95, .95, 1.15]); R.add(T, np.stack([d[..., 0]*.35, d[..., 1]*.35, np.ones((m, n))], -1).repeat(9, 1).reshape(-1, 3), (K[:, :, None]*g[None, None, :, None]).reshape(-1, 3), 0)
def garden(hi):
    Z = np.load(_D/"garden.npz"); J = json.load(open(_D/"garden.json")); g = {k: Z[k] for k in Z.files}; S = float(g["s"]); rng = np.random.default_rng(8); R = Raw(J["o"]); st = 1 if hi else 3
    X, Y = np.meshgrid(g["x"], g["y"]); H = g["z"]; gy, gx = np.gradient(H, S); V = np.stack([X, Y, H], -1)[::st, ::st]; N = np.stack([-gx, -gy, np.ones_like(H)], -1)[::st, ::st]; W = np.stack([g["moss"], g["grav"], g["wet"]], -1)[::st, ::st]; k = g["ok"][::st, ::st]; f = k[:-1, :-1]&k[1:, :-1]&k[:-1, 1:]&k[1:, 1:]
    q = lambda a: np.stack([a[:-1, :-1][f], a[:-1, 1:][f], a[1:, 1:][f], a[:-1, :-1][f], a[1:, 1:][f], a[1:, :-1][f]], 1).reshape(-1, 3); R.add(q(V), q(N), q(W), 29)
    SC = [hexc(c) for c in ("#8f8b82", "#7d7a74", "#9b958a", "#86807a", "#a09a8c", "#76746f", "#918a7c")]
    for s in J["st"]: slab(R, np.array(s["p"]), np.array(s["z"]), .09, .018, SC[rng.integers(7)]*rng.uniform(.85, 1.1), rng, hi)
    for s in J["br"]: slab(R, np.array(s["p"]), np.array(s["z"]), .24, .03, SC[rng.integers(7)]*rng.uniform(.9, 1.05), rng, hi)
    ok, ds, dp, moss, grav, wet = (g[k_].ravel() for k_ in ("ok", "ds", "dp", "moss", "grav", "wet")); ok = ok.astype(bool); xy = np.column_stack([X.ravel(), Y.ravel()]); hz = H.ravel()
    def pick(w, n, z=0.): w = np.where(ok, w, 0); i = rng.choice(len(w), n, p=w/w.sum()); o = rng.uniform(-S/2, S/2, (n, 2)); return np.column_stack([xy[i]+o, hz[i]+o[:, 0]*gx.ravel()[i]+o[:, 1]*gy.ravel()[i]+z]), i
    off = (dp > 1.12)&(ds > -.9); V0, F0, N0 = ico(0); V1, F1, N1 = ico(1); G = np.array([hexc(c) for c in ("#8a867d", "#6d6a64", "#a39d90", "#5b5853", "#7c7063", "#b3ab9b", "#4c4a47")])
    p, _ = pick(off*(grav**1.5+.03+(ds < .5)*.8), 4200 if hi else 260, -.004); r = rng.uniform(.012, .034, len(p))*np.where(rng.random(len(p)) < .1, 1.7, 1)*(1 if hi else 1.8); inst(R, V0, F0, N0, p, rng.uniform(0, 6.28, len(p)), np.column_stack([r*rng.uniform(.8, 1.5, len(p)), r, r*rng.uniform(.5, .85, len(p))]), G[rng.integers(0, 7, len(p))]*rng.uniform(.75, 1.1, (len(p), 1)), 30)      # 小石
    p, _ = pick(off*(((dp > 1.12)&(dp < 1.5))*1.2+(np.abs(ds) < .6)*1.3+.02), 620 if hi else 130, -.02); r = rng.uniform(.05, .15, len(p)); a = (V1, F1, N1) if hi else (V0, F0, N0); inst(R, *a, p, rng.uniform(0, 6.28, len(p)), np.column_stack([r*rng.uniform(.9, 1.5, len(p)), r, r*rng.uniform(.5, .9, len(p))]), G[rng.integers(0, 7, len(p))]*rng.uniform(.7, 1.05, (len(p), 1)), 30)      # 握りこぶし大の石
    p, _ = pick((dp > 1.0)*(ds > .1)*(moss**2+.02), 360 if hi else 50, -.03); r = rng.uniform(.10, .34, len(p)); inst(R, *a, p, rng.uniform(0, 6.28, len(p)), np.column_stack([r*rng.uniform(.9, 1.4, len(p)), r, r*rng.uniform(.16, .30, len(p))]), np.tile([.72, 0, 0], (len(p), 1)), 29)      # 苔の盛り上がり
    GR = np.array([hexc(c) for c in ("#4d6b2a", "#5e7a32", "#3f5a25", "#77833c", "#8a8648")]); RY = np.array([hexc(c) for c in ("#6f9450", "#7ba35c", "#628646", "#8cab66")])
    p, _ = pick((dp > 1.1)*(ds > .15)*(.25+moss), 1100 if hi else 200, -.01); blades(R, p, rng.uniform(.05, .16, len(p)), rng.uniform(.02, .06, len(p)), 12 if hi else 5, GR, rng, .003 if hi else .009)      # 草
    p, _ = pick(((dp > 1.12)&(dp < 1.55)&(ds > .1))*1.+(ds > .05)*(ds < .7)*(dp > 1.2)*.8, 300 if hi else 110, -.02); blades(R, p, rng.uniform(.10, .19, len(p)), rng.uniform(.015, .04, len(p)), 34 if hi else 9, RY, rng, .0028 if hi else .011, 1.3)      # 竜の髭
    n = 1500 if hi else 160; p, _ = pick((ds > -.2)*(.35+.65*(dp < 1.8)), n, .012); p[:, 2] = np.where(dp[_] < 1.0, p[:, 2]+.045, p[:, 2]); a = rng.uniform(0, 6.28, n); l = rng.uniform(.022, .05, n)*(1 if hi else 1.6); u = np.column_stack([np.cos(a), np.sin(a), rng.normal(0, .25, n)])*l[:, None]; v = np.column_stack([-np.sin(a), np.cos(a), rng.normal(0, .3, n)])*l[:, None]*.55; lift = np.array([0, 0, 1.])*(l*.35)[:, None]
    LC = np.array([hexc(c) for c in ("#7a4a22", "#96602c", "#5e3a1e", "#a8792f", "#8c3a1e", "#6b5230")]); R.add(np.stack([p-u, p-v+lift, p+u, p-u, p+u, p+v+lift], 1), (0, 0, 1), (LC[rng.integers(0, 6, n)]*rng.uniform(.8, 1.1, (n, 1))).repeat(6, 0), 3)      # 落ち葉
    # ツワブキ: 丸い照り葉と黄色い花
    p, _ = pick((dp > 1.5)*(ds > .2)*((ds < 1.6)+.25*(ds < 4)), 34 if hi else 20, 0); TW = [hexc(c) for c in ("#2a4a26", "#32552b", "#234323", "#3a5c32")]; K = 9 if hi else 5
    for c in p:
        for i in range(rng.integers(11, 18) if hi else 5):
            t = rng.uniform(0, 6.28); d = np.array([np.cos(t), np.sin(t), 0]); r = rng.uniform(.045, .085)*(1 if hi else 1.4); q0 = c+d*rng.uniform(.05, .26)+np.array([0, 0, rng.uniform(.10, .26)]); s = np.array([-d[1], d[0], 0]); nn = np.array([d[0]*.45, d[1]*.45, 1]); ang = np.linspace(.35, 6.283-.35, K+1)+np.pi; e = np.array([q0+d*r*np.cos(x)+s*r*np.sin(x)+np.array([0, 0, -.40*r*np.cos(x)-.12*r*np.sin(x)**2]) for x in ang]); col = TW[rng.integers(4)]*rng.uniform(.8, 1.15); R.add(np.stack([np.repeat(q0[None], K, 0), e[:-1], e[1:]], 1), nn, col, 0)
            if hi: w = s*.004; R.add([c-w, c+w, q0+w, c-w, q0+w, q0-w], (0, 0, 1), col*.7, 0)
        if hi and rng.random() < .55:
            for i in range(rng.integers(2, 5)):
                b = c+np.array([*rng.normal(0, .07, 2), 0]); t = b+np.array([*rng.normal(0, .06, 2), rng.uniform(.34, .5)]); w = np.array([.003, 0, 0]); R.add([b-w, b+w, t+w, b-w, t+w, t-w], (0, .3, 1), hexc("#5c7a3a"), 0); x = np.arange(9)*.698; o = np.column_stack([np.cos(x), np.sin(x), 0*x+.1]); T = [[t, t+o[k_]*.024+np.array([-o[k_][1], o[k_][0], 0])*.005, t+o[k_]*.024-np.array([-o[k_][1], o[k_][0], 0])*.005] for k_ in range(9)]; R.add(T, (0, 0, 1), hexc("#e2bd2c"), 3); inst(R, V0, F0, N0, t[None], np.zeros(1), np.full((1, 3), .007), hexc("#b07a1c")[None], 3)
    return R
JOBS = {"gdn": garden}
