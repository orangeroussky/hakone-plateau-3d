# 箱に見えないようにする立体の縁: PLATEAUの屋根面の外周から 軒・けらば・雨樋・棟瓦・パラペット、壁から 基礎・柱型・水切り を起こす (details.py から実行)
#  色番号 24=その建物の壁色 25=その建物の差し色 26=屋根の色 27=棟瓦(屋根の色を暗く) (uvのv=建物番号)
from collections import defaultdict
def q24(a, b, c, d, pal, i):
    a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d)); DT.append(np.array([[a, b, c], [a, c, d]])); DU.append(np.full((2, 3, 2), [(pal+.5)/32, (i+.5)/2048]))
def bar(p0, p1, n, o0, o1, za, zb, pal, i):
    """za=(p0側の下,上) zb=(p1側の下,上) の、壁から o0..o1 張り出す帯"""
    p0, p1, n = (np.asarray(q, float) for q in (p0, p1, n)); P = lambda p, o, z: [*(p+n*o), z]
    q24(P(p0, o1, za[0]), P(p1, o1, zb[0]), P(p1, o1, zb[1]), P(p0, o1, za[1]), pal, i); q24(P(p0, o1, za[1]), P(p1, o1, zb[1]), P(p1, o0, zb[1]), P(p0, o0, za[1]), pal, i); q24(P(p0, o0, za[0]), P(p1, o0, zb[0]), P(p1, o1, zb[0]), P(p0, o1, za[0]), pal, i)
    q24(P(p0, o0, za[0]), P(p0, o1, za[0]), P(p0, o1, za[1]), P(p0, o0, za[1]), pal, i); q24(P(p1, o1, zb[0]), P(p1, o0, zb[0]), P(p1, o0, zb[1]), P(p1, o1, zb[1]), pal, i)
_cnt = defaultdict(int); _G1 = lambda q: float(ground(np.array([q[0]]), np.array([q[1]]))[0]); _ri = defaultdict(list)
for j_, r_ in enumerate(rid): _ri[int(r_)].append(j_)
_wp = defaultdict(list)
for w_ in WP: _wp[w_[0]].append(w_)
for i in sorted(TRN):
    S_ = style[i][0]; T_ = roofs[_ri[i]]; h_ = zlib.crc32(b"t%d" % i) % 1000/1000
    if S_ in (3, 9) or not len(T_): continue
    oth = unary_union([foot[j] for j in FT.query(foot[i].buffer(1.5)) if j != i and bl[j][3] > bl[i][3]-1.5]); othb = unary_union([foot[j] for j in FT.query(foot[i].buffer(1.5)) if j != i]); shapely.prepare(oth); shapely.prepare(othb); me = foot[i].buffer(-.02); shapely.prepare(me)
    E_ = defaultdict(list); K = lambda v: (round(v[0]*10), round(v[1]*10), round(v[2]*5))
    for t in T_:
        nn_ = np.cross(t[1]-t[0], t[2]-t[0]); l_ = np.linalg.norm(nn_)
        if l_ < .02: continue
        nn_ = nn_/l_*np.sign(nn_[2]+1e-9)
        if nn_[2] < .25: continue
        for a, b in ((0, 1), (1, 2), (2, 0)): E_[tuple(sorted((K(t[a]), K(t[b]))))].append((t[a], t[b], nn_, t.mean(0)))
    B_e = []; pit = S_ in (7, 10)
    for k_, L_ in E_.items():
        a, b, nn_, ce = L_[0]; d_ = b[:2]-a[:2]; ln_ = np.hypot(*d_)
        if ln_ < .35: continue
        if len(L_) == 2:      # 棟・隅棟
            n2_, c2_ = L_[1][2], L_[1][3]
            if nn_@n2_ < .975 and (c2_-a)@nn_ < -.02 and nn_[2] < .992 and n2_[2] < .992:
                m_ = np.array([-d_[1], d_[0]])/ln_; f = lambda p, o, z: np.array([p[0]+m_[0]*o, p[1]+m_[1]*o, p[2]+z]); w_ = .13 if pit else .16
                for (o0, z0), (o1, z1) in zip(((-w_, -.03), (-w_*.75, .09), (0, .15), (w_*.75, .09)), ((-w_*.75, .09), (0, .15), (w_*.75, .09), (w_, -.03))): q24(f(a, o0, z0), f(b, o0, z0), f(b, o1, z1), f(a, o1, z1), 27, i)
                for p in (a, b): q24(f(p, -w_, -.03), f(p, w_, -.03), f(p, w_*.6, .13), f(p, -w_*.6, .13), 27, i)
                _cnt["ridge"] += 1
            continue
        if len(L_) > 2: continue
        n_ = np.array([d_[1], -d_[0]])/ln_; n_ = n_ if n_@((a+b)[:2]/2-ce[:2]) > 0 else -n_; mid = (a+b)[:2]/2
        if me.contains(Point(mid+n_*.12)): continue
        B_e.append((a, b, nn_, n_, ln_, mid))
    if not B_e: continue
    V_ = defaultdict(list)
    for a, b, nn_, n_, ln_, mid in B_e: V_[K(a)].append(n_); V_[K(b)].append(n_)
    def off(v, n_, d):
        o = [m for m in V_[K(v)] if abs(m@n_) < .985]
        if len(V_[K(v)]) == 2 and o:
            M = np.array([n_, o[0]]); r = np.linalg.solve(M, [d, d])
            if np.hypot(*r) < 2.6*d: return r
        return n_*d
    for a, b, nn_, n_, ln_, mid in B_e:
        g_ = -nn_[:2]/nn_[2]; sl = g_@n_; tch = oth.contains(Point(mid+n_*.2)); tb = othb.contains(Point(mid+n_*.35))
        if nn_[2] > .988 and not pit:      # 陸屋根: 立ち上がりと笠木
            if tch: continue
            bar(a[:2], b[:2], n_, -.16, .0, (a[2]-.05, a[2]+.36), (b[2]-.05, b[2]+.36), 24, i); bar(a[:2], b[:2], n_, -.2, .06, (a[2]+.36, a[2]+.43), (b[2]+.36, b[2]+.43), 25 if h_ < .3 else 3 if h_ < .7 else 10, i); _cnt["parapet"] += 1; continue
        if tch: continue
        d = .12 if tb else (.55 if S_ == 7 else .42 if pit else .3); th = .13
        A, B = (np.array([*(v[:2]+off(v, n_, d)), 0]) for v in (a, b))
        for v, q in ((a, A), (b, B)): q[2] = v[2]+g_@(q[:2]-v[:2])+.035
        a1, b1 = a+[0, 0, .035], b+[0, 0, .035]; dn = np.array([0, 0, -th]); q24(a1, b1, B, A, 26, i); q24(a1+dn, b1+dn, B+dn, A+dn, 9 if pit else 24, i); q24(A+dn, B+dn, B, A, 4 if h_ < .5 else 10 if h_ < .8 else 9, i); _cnt["eave"] += 1
        q24(A+dn, A, a1, a1+dn, 9, i); q24(B+dn, B, b1, b1+dn, 9, i)
        if sl < -.12 and ln_ > 1.2:      # 雨樋(半丸)
            u_ = (B-A)[:2]/max(np.hypot(*(B-A)[:2]), .1); pr = [(.0, -.05), (.02, -.12), (.07, -.145), (.115, -.12), (.13, -.05)]; f = lambda p, o: [*(p[:2]+n_*o[0]), p[2]+o[1]]
            for o0, o1 in zip(pr, pr[1:]): q24(f(A, o0), f(B, o0), f(B, o1), f(A, o1), 4 if h_ < .45 else 3 if h_ < .7 else 13, i)
            _cnt["gutter"] += 1
    # ---- 壁まわり ----
    WL = _wp[i]
    for w_ in WL:
        _, p0, p1, n, zl, zh, Lw, e0, e1 = w_
        if Lw < .7 or othb.contains(Point((p0+p1)/2+n*.2)): continue
        t_ = (p1-p0)/Lw; ga, gb = max(_G1(p0+n*.15), zl), max(_G1(p1+n*.15), zl); cx_ = []
        if min(e0, e1)-max(ga, gb) < 1.6: continue
        for p, s_ in ((p0, 1), (p1, -1)):      # 出隅か: 隣の壁の法線が進行方向の外を向く
            c_ = [w for w in WL if w is not w_ and min(np.hypot(*(w[1]-p)), np.hypot(*(w[2]-p))) < .12]; cx_.append(any(w[3]@(-t_*s_) > .5 for w in c_))
        if not SHOPW(i, p0, p1, n): e_ = .05; bar(p0-t_*e_*cx_[0], p1+t_*e_*cx_[1], n, 0, e_, (ga-.5, ga+(.42 if S_ in (7, 10) else .22)), (gb-.5, gb+(.42 if S_ in (7, 10) else .22)), 10, i); _cnt["base"] += 1
        if S_ in (0, 1, 5, 6, 8, 10):
            w0 = .1 if S_ in (6, 10) else .22 if h_ < .5 else .0
            for k_, (p, s_, ez, g0) in enumerate(((p0, 1, e0, ga), (p1, -1, e1, gb))):
                if cx_[k_] and w0: o_ = .022 if S_ in (6, 10) else .045; a_ = p-t_*s_*o_; bar(*((a_, p+t_*s_*w0) if s_ > 0 else (p+t_*s_*w0, a_)), n, 0, o_, (g0-.1, ez-.02), (g0-.1, ez-.02), 25 if S_ in (6, 10) and h_ > .4 else 24 if S_ != 10 else 3, i); _cnt["corner"] += 1
        if S_ in (0, 8, 5) and Lw > 1.2:      # 階ごとの水切り
            for k_ in range(1, int(nF[i])):
                z = B0[i]+k_*FH[i]
                if max(ga, gb)+1.8 < z < min(e0, e1)-.6: bar(p0-t_*.03*cx_[0], p1+t_*.03*cx_[1], n, 0, .035, (z-.05, z+.05), (z-.05, z+.05), 24, i); _cnt["string"] += 1
log("trim", len(TRN), dict(_cnt), "quads", len(DT))
