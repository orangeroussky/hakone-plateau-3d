# details.py から読み込まれる。道の細部: 車線・歩道・縁石・柵・電柱・車・店先の小物・川の石
from scipy.ndimage import gaussian_filter1d, median_filter
RDB = ROAD.buffer(.2); DKB = dk.buffer(.3); WB = WATER.boundary; [shapely.prepare(g_) for g_ in (ROAD, RDB, DKB, WATER, FOOT, dk, WB)]; PR = {}; paint, paintc, walk, walkuv = [], [], [], []; rs_ = np.random.default_rng(21); RL = R; RX = unary_union([R, LOOPL])
_surf0 = surface
def surface(x, y):      # 頭上の歩道橋は無視し、川の橋だけ考慮
    global DECKS
    _dk, DECKS = DECKS, [q for q in DECKS if q[4] not in ('steps', 'footway', 'pedestrian')]
    try: z, g_ = _surf0(x, y), ground(x, y)
    finally: DECKS = _dk
    return np.where(z > g_+3, g_, z)
def prop(k, p, z, th, *a): PR.setdefault(k, []).append([*v3(p[0], p[1], z), round(float(th), 3), *a])
face_ = lambda n: float(np.arctan2(n[0], -n[1])); along = lambda d: float(np.arctan2(d[1], d[0])); sz_ = lambda p: float(surface(np.array([p[0]]), np.array([p[1]]))[0])
def section(l, sm=4):
    """1mごとの中心線・法線・左右の道幅・建物までの距離"""
    n = max(4, int(l.length)); c = np.array([l.interpolate(q).coords[0] for q in np.linspace(0, l.length, n)]); c = np.column_stack([gaussian_filter1d(c[:, k], sm, mode="nearest") for k in (0, 1)]); d = np.gradient(c, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1); ex = np.zeros((n, 2)); fd = np.zeros((n, 2))
    for s, sg in ((0, 1), (1, -1)):
        ray = shapely.linestrings(np.stack([c, c+nn*sg*16], 1))
        for k in range(n):
            q = shapely.get_parts(ray[k].intersection(ROAD)); q = [g for g in q if g.distance(Point(c[k])) < .3]; ex[k, s] = q[0].length if q else 0
            f = ray[k].intersection(FOOT); fd[k, s] = f.distance(Point(c[k])) if not f.is_empty else 16
        ex[:, s] = gaussian_filter1d(median_filter(ex[:, s], 7), 2); fd[:, s] = median_filter(fd[:, s], 3)
    return c, d, nn, ex, fd
def ribbon(a, b, za, zb, ok, out, meta, val):
    for k in range(len(a)-1):
        if ok[k] and ok[k+1]:
            A_, B_, C_, D_ = [*a[k], za[k]], [*b[k], zb[k]], [*b[k+1], zb[k+1]], [*a[k+1], za[k+1]]; t = np.array([[A_, B_, C_], [A_, C_, D_]])
            if np.cross(t[0, 1]-t[0, 0], t[0, 2]-t[0, 0])[2] < 0: t = t[:, ::-1]; fl = True
            else: fl = False
            out.append(t)
            if meta is not None: u = val(k); u = np.array(u); meta.append(u[:, ::-1] if fl else u)
def stripe(c, nn, o, w, ok, col):
    a, b = c+nn*(o-w/2)[:, None], c+nn*(o+w/2)[:, None]; up_ = lambda v: np.maximum(v, (np.roll(v, 1)+np.roll(v, -1))/2); ribbon(a, b, up_(surface(*a.T))+.045, up_(surface(*b.T))+.045, ok, paint, paintc, lambda k: np.full((2, 3, 2), [col, .5]))
def sidewalk(c, d, nn, sg, i0_, i1_, ok, kind):
    a, b = c+nn*(sg*i0_)[:, None], c+nn*(sg*i1_)[:, None]; m = (a+b)/2; sf = lambda q: gaussian_filter1d(surface(*q.T), 1.5); za = sf(a)+.17; zm = np.maximum(sf(m)+.15, za-.05); zb = np.maximum(sf(b)+.15, za-.05); L = np.arange(len(c))*1.%(480 if kind == 0 else 1e9); w_ = i1_-i0_
    uv = lambda x0, x1: (lambda k: [[[kind*2000+L[k]*2, x0(k)], [kind*2000+L[k]*2, x1(k)], [kind*2000+(L[k]+1)*2, x1(k+1)]], [[kind*2000+L[k]*2, x0(k)], [kind*2000+(L[k]+1)*2, x1(k+1)], [kind*2000+(L[k]+1)*2, x0(k+1)]]])
    ribbon(a, m, za, zm, ok, walk, walkuv, uv(lambda k: 0, lambda k: w_[k]/2)); ribbon(m, b, zm, zb, ok, walk, walkuv, uv(lambda k: w_[k]/2, lambda k: w_[k]))
    a2 = a-nn*sg*.03; ribbon(a, a2, za, za-.32, ok, walk, walkuv, lambda k: np.full((2, 3, 2), [5000, 0.]))
    if kind: return a, b, za, zb      # 滝通りの川側に側溝はない
    g2 = a-nn*sg*.48; up_ = lambda v: np.maximum(v, (np.roll(v, 1)+np.roll(v, -1))/2); ribbon(a2, g2, np.minimum(up_(surface(*a2.T))+.065, za-.06), up_(surface(*g2.T))+.05, ok, walk, walkuv, lambda k: [[[7000+L[k]*2, .9], [7000+L[k]*2, .1], [7002+L[k]*2, .1]], [[7000+L[k]*2, .9], [7002+L[k]*2, .1], [7002+L[k]*2, .9]]]); return a, b, za, zb
# ---- 国道1号 ----
TRL = [l for l in shapely.get_parts(linemerge(TR) if TR.geom_type != "LineString" else TR) if l.length > 25 and l.distance(RL) < 60]; SEC = []; hc = 3.1; poles = []; _T = unary_union(TRL); _off = [RL.interpolate(q) for q in np.arange(60, RL.length, 1)]; _tu = [p_ for p_, q_ in zip(_off[1:], _off[:-1]) if (p_.distance(_T) > 4) != (q_.distance(_T) > 4)]; TURN = unary_union(_tu).buffer(13) if _tu else Point(9e9, 9e9)
for l in TRL:
    c, d, nn, ex, fd = section(l); sh = np.where(ex.sum(1) < 14, np.clip((ex[:, 0]-ex[:, 1])/2, -1.8, 1.8), 0); sh = gaussian_filter1d(sh, 8); c = c+nn*sh[:, None]; ex = ex+np.stack([-sh, sh], 1); fd = fd+np.stack([-sh, sh], 1); n = len(c)
    nearR = shapely.distance(shapely.points(c), RX) < 230; on_ = nearR & (ex.sum(1) > 5) & ~shapely.contains_xy(unary_union([q[1] for q in DECKS if q[4] not in ("footway", "pedestrian", "steps", "rail")] or [Point(9e9, 9e9)]), *c.T)
    stripe(c, nn, np.zeros(n), .16, on_, .9)
    for s, sg in ((0, 1), (1, -1)):
        stripe(c, nn, np.full(n, sg*(hc-.12)), .14, on_ & (ex[:, s] < 9), .1); shp = fd[:, s] < 10.6; out = np.minimum(np.where(shp, fd[:, s]-.02, ex[:, s]), hc+.35+np.where(shp, 7.2, 3.6)); ok = on_ & ((ex[:, s] < 9.5) | shp) & (out-hc-.35 > .8); shapely.prepare(RL); ok &= shapely.distance(shapely.points(c+nn*sg*(hc+1.2)), RL) > 2.4; ok &= ~((c[:, 0] > 131)&(c[:, 0] < 447)&(nn[:, 1]*sg < 0)); ok &= ~((c[:, 0] > 150)&(c[:, 0] < 425)&(nn[:, 1]*sg > 0))
        a, b, za, zb = sidewalk(c, d, nn, sg, np.full(n, hc+.32), np.maximum(out, hc+.4), ok, 0 if (c[:, 0].mean() > -1e9) else 1)
        for k in range(1, n-2, 2):      # ガードパイプ(店の出入口は切れ目)
            if ok[k] and ok[k+1] and ok[k-1] and (k//2) % 9 not in (0, 1) and out[k]-hc > 1.5 and not TURN.contains(Point(a[k])): q = a[k]+nn[k]*sg*.14; prop("pipe", q, za[k], along(d[k]), 1 if sg*nn[k][1] < 0 and c[k][0] > -78 else 0)
        last = None
        for k in range(6, n-3):         # 電柱
            q = a[k]+nn[k]*sg*.34
            if s == (0 if nn[len(nn)//2][1] > 0 else 1) and ok[k] and FOOT.distance(Point(q)) > .45 and (last is None or k-last >= 27) and not (-75 < q[0] < 45 and q[1] > -60) and dk.distance(Point(q)) > 2 and GL.distance(Point(q)) > 4.5: poles.append((len(SEC), q, za[k])); last = k
    SEC.append((c, d, nn, ex, fd, on_))
def zebra(p):
    j = min(((np.hypot(*(s[0]-p).T).min(), k) for k, s in enumerate(SEC)))[1]; c, d, nn = SEC[j][:3]; k = int(np.hypot(*(c-p).T).argmin())
    for o in np.arange(-2.7, 2.8, .9):
        for t_ in (-1.5, -.5, .5):
            q = c[k]+nn[k]*o; A_ = [q+d[k]*t_-nn[k]*.23, q+d[k]*t_+nn[k]*.23, q+d[k]*(t_+1)+nn[k]*.23, q+d[k]*(t_+1)-nn[k]*.23]; z_ = [sz_(r)+.04 for r in A_]; t = np.array([[[*A_[i], z_[i]] for i in f] for f in ((0, 2, 1), (0, 3, 2))]); t = t if np.cross(t[0, 1]-t[0, 0], t[0, 2]-t[0, 0])[2] > 0 else t[:, ::-1]; paint.append(t); paintc.append(np.full((2, 3, 2), [.1, .5]))
def mark(c_, d_, n_, q):      # 進行方向x・左yの四角形を路面に貼る(長い線は路面の起伏に沿うよう短く分ける)
    if len(q) == 4 and q[1][0]-q[0][0] > 1.2 and q[0][0] == q[3][0] and q[1][0] == q[2][0]:
        e_ = np.linspace(q[0][0], q[1][0], int((q[1][0]-q[0][0])/.6)+1)
        for a, b in zip(e_, e_[1:]): mark(c_, d_, n_, [(a, q[0][1]), (b, q[1][1]), (b, q[2][1]), (a, q[3][1])])
        return
    A_ = [c_+d_*x+n_*y for x, y in q]; t = np.array([[[*A_[i], sz_(A_[i])+.04] for i in f] for f in ((0, 2, 1), (0, 3, 2))]); t = t if np.cross(t[0, 1]-t[0, 0], t[0, 2]-t[0, 0])[2] > 0 else t[:, ::-1]; paint.append(t); paintc.append(np.full((2, 3, 2), [.1, .5]))
def approach(p):      # 横断歩道の手前: ひし形と減速の破線(Mapillaryの写真で確認)
    j = min(((np.hypot(*(s[0]-p).T).min(), k) for k, s in enumerate(SEC)))[1]; c, d, nn = SEC[j][:3]; on_ = SEC[j][5]; k = int(np.hypot(*(c-p).T).argmin())
    for sg in (1, -1):      # 左側通行: 進む向きの左の車線
        for m_ in range(6, 44, 2):
            i_ = k-sg*m_
            if 0 <= i_ < len(c) and on_[i_]:
                for o in (.42, 2.62): mark(c[i_], d[i_]*sg, nn[i_]*sg, [(-.5, o-.11), (.5, o-.11), (.5, o+.11), (-.5, o+.11)])
        for m_ in (30, 48):
            i_ = k-sg*m_
            if 3 <= i_ < len(c)-3 and on_[i_]:
                P_ = [(-2.5, 0), (0, .75), (2.5, 0), (0, -.75)]
                for (x0, y0), (x1, y1) in zip(P_, P_[1:]+P_[:1]): f_ = .62; mark(c[i_]+nn[i_]*sg*1.52, d[i_]*sg, nn[i_]*sg, [(x0, y0), (x1, y1), (x1*f_, y1*f_), (x0*f_, y0*f_)])
for p in ((-68, -50), (-165, -92), (-262, -152)): zebra(np.array(p, float)); approach(np.array(p, float))
# ---- 滝通りなど宿までの道 ----
s0 = next(q for q in np.arange(0, RL.length) if q > 300 and TR.distance(RL.interpolate(q)) > 9); RT = shapely.ops.substring(RL, s0, RL.length); c, d, nn, ex, fd = section(RT, 3); n = len(c); offr = ~shapely.contains_xy(dk, *c.T); wd = np.stack([shapely.distance(shapely.points(c+nn*sg*5), WATER) for sg in (1, -1)], 1); rail_last = -9; LAN2 = []; RIVT = []
for s, sg in ((0, 1), (1, -1)):
    riv = (wd[:, s] < 9) & (wd[:, s] < wd[:, 1-s]) & offr & (ex[:, s] > 1.6) & (ex[:, s] < 7); riv = median_filter(riv.astype(int), 9) > 0; e_ = np.minimum(ex[:, s], 5.2); okl = offr & (ex[:, s] > 1.5) & (ex[:, s] < 7); ek_ = np.flatnonzero(np.diff(np.r_[0, okl.astype(int), 0]))
    for i0_, i1_ in zip(ek_[::2], ek_[1::2]):
        if i1_-i0_ < 12: okl[i0_:i1_] = False
    stripe(c, nn, sg*np.where(riv, e_-2.0, e_-.45), .13, okl & (c[:, 1] > -325), .1)      # 滝通りに白線はない(Mapillaryの写真で確認)
    ed_ = np.flatnonzero(np.diff(np.r_[0, riv.astype(int), 0]))
    for i0_, i1_ in zip(ed_[::2], ed_[1::2]):
        if i1_-i0_ < 12: riv[i0_:i1_] = False
    a, b, za, zb = sidewalk(c, d, nn, sg, e_-1.85, e_, riv, 1)
    for k in range(0, n-2, 2):
        if riv[k] and riv[k+1]: k2_ = min(k+2, n-1); u_, w_ = (k, k2_) if sg < 0 else (k2_, k); prop("rrail", b[u_]-nn[u_]*sg*.1, zb[u_], along(b[w_]-b[u_]), round(float(np.arctan2(zb[w_]-zb[u_], np.hypot(*(b[w_]-b[u_])))), 3), round(float(np.linalg.norm([*(b[w_]-b[u_]), zb[w_]-zb[u_]])/2), 3))      # 川がいつも右(-y)になる向き
    for k in range(1, n-1, 3):
        if riv[k] and rs_.random() < .8: RIVT.append((b[k]+nn[k]*sg*rs_.uniform(2.3, 4.2), float(zb[k])))
    for k in range(5, n, 24):
        if riv[k]: q = b[k]-nn[k]*sg*.35; LAN2.append([*q, zb[k], np.arctan2(nn[k][1]*sg, nn[k][0]*sg)+np.pi])
    last = -99
    for k in range(4, n):
        q = c[k]+nn[k]*sg*(ex[k, s]+.35)
        if s == int(np.median(wd[:, 0]) > np.median(wd[:, 1])) ^ 1 and offr[k] and not riv[k] and k-last > 29 and ROAD.distance(Point(q)) > .2 and FOOT.distance(Point(q)) > .4 and ex[k, s] < 7 and GL.distance(Point(q)) > 4.5: poles.append((90, q, sz_(q))); last = k
WIRES = []
for (g0, p, z), (g1, q, z2) in zip(poles[:-1], poles[1:]):
    if g0 == g1 and np.hypot(*(q-p)) < 48:
        t = (q-p)/np.hypot(*(q-p)); m = np.array([-t[1], t[0]])
        for o, h_ in ((-.75, 9.3), (0, 9.3), (.75, 9.3), (.1, 7.6), (.16, 6.4), (.1, 6.1)): WIRES.append([v3(*(p+m*o), z+h_), v3(*(q+m*o), z2+h_)])
for g0, p, z in poles:
    prop("pole", p, z, 0 if g0 != 90 else 1.2); cand = sorted((np.hypot(*(w[1]-p)), w) for w in [(i, (front[i][1]+front[i][2])/2, front[i][5]) for i in front] if 4 < np.hypot(*(w[1]-p)) < 24)[:3] if True else []
    for dd_, (i, m_, zt) in cand: WIRES.append([v3(*p, z+6.6), v3(*m_, min(zt-.4, z+6.2))])
log("poles", len(poles), "wires", len(WIRES), "river lamps", len(LAN2), "sec", len(SEC))
# ---- 建物まわり ----
nR = lambda p: RX.distance(Point(p)); flags = 0; nac = 0
for w_ in WP:
    i, p0, p1, n_, zl, zh, Lw, lev = flat(w_)
    if np.isnan(zh) or Lw < 1.6 or style[i][0] in (2, 3, 9): continue
    m_ = (p0+p1)/2; dr = nR(m_)
    if dr > 75 or zh-zl < 3: continue
    t_ = (p1-p0)/Lw; isf = i in front and front[i][1] is p0; zg_ = max(float(ground(*(m_+n_*.8))[0]), zl); h_ = zlib.crc32(b"%d%d" % (i, int(m_[0]*10)))
    if Lw > 2.6 and style[i][0] != 5: q = p0+t_*.22; prism(q-t_*.045, q+t_*.045, n_, .03, .13, zg_-.2, zh-.1, [3, 10, 4][h_ % 3])                                       # 雨樋
    if shapely.contains_xy(FOOT, *(m_+n_*.7)): continue
    nf_ = int(nF[i]); side_ = not isf
    if style[i][0] in (0, 6, 8, 10, 7) and Lw > 2.4:
        for f_ in range(nf_):
            if rs_.random() < (.3 if side_ else .1) and dr < 55 and not (f_ == 0 and SHOPW(i, p0, p1, n_)):
                q = p0+t_*(rs_.uniform(.8, max(.9, Lw-.8))); z_ = max(B0[i]+f_*FH[i]+.12, zg_+.05) if f_ else zg_+.05
                if z_+.8 < zh: prop("ac", q+n_*.22, z_, face_(n_)); nac += 1
    if style[i][0] in (0, 8) and nf_ >= 3 and Lw > 5 and h_ % 3 == 0:        # 実物に多いバルコニーと鉄柵
        for f_ in range(1, nf_):
            z_ = B0[i]+f_*FH[i]; a_, b_ = p0+t_*Lw*.12, p0+t_*Lw*.88; prism(a_, b_, n_, 0, .85, z_-.12, z_+.02, 10); prism(a_, b_, n_, .80, .84, z_+1.0, z_+1.06, 1); prism(a_, b_, n_, .80, .83, z_+.12, z_+.16, 1)
            for u_ in np.arange(0, Lw*.76, .5): q = a_+t_*u_; prism(q-t_*.012, q+t_*.012, n_, .80, .83, z_, z_+1.0, 1)
    if isf and shop[i]:
        zf = zg_; k_ = np.arange(.7, Lw-.5, 1.0); rs_.shuffle(k_)
        for u_ in k_[:max(1, int(Lw/2.6))]:
            q = p0+t_*u_; r = rs_.random(); z_ = sz_(q+n_*.6)+.13; col_ = int(rs_.integers(0, 6))
            if r < .24: prop("flag", q+n_*1.0, z_, face_(t_), col_)
            elif r < .42: prop("plant", q+n_*.45, z_, rs_.uniform(0, 6))
            elif r < .60: prop("board", q+n_*.8, z_, face_(n_)+rs_.uniform(-.3, .3), col_)
            elif r < .74: prop("vend", q+n_*.42, z_, face_(n_), col_)
            elif r < .92: prop("stall", q+n_*.55, z_, face_(n_), col_)
            else: prop("bench", q+n_*.5, z_, face_(n_))
        for u_ in np.arange(.6, Lw-.4, 1.15 if style[i][0] == 7 else 2.3):
            if rs_.random() < .7: prop("lantern", p0+t_*u_+n_*.55, sz_(p0+t_*u_+n_*.6)+2.62, 0, int(rs_.integers(0, 3)))
    elif isf and dr < 60 and rs_.random() < .6: prop("plant", p0+t_*rs_.uniform(.5, max(.6, Lw-.5))+n_*.45, zg_+.02, rs_.uniform(0, 6))
for i in range(nb):              # 屋上の設備
    if style[i][0] in (0, 1, 6) and area[i] > 45 and nR(cen[i]) < 260 and foot[i].contains(Point(cen[i])):
        x, y = cen[i]; z_ = bl[i, 3]-.1; h_ = zlib.crc32(b"r%d" % i)
        if h_ % 3 < 2: post(x, y, z_, z_+2.3, min(3.0, area[i]**.5*.3), 10); post(x+.3, y+.2, z_+2.3, z_+3.5, 1.3, 3)
        for u_ in range(h_ % 4): q = cen[i]+np.array([2.2+u_*1.1, -1.8]); foot[i].buffer(-.6).contains(Point(q)) and prop("ac", q, z_, 0)
# ---- 車・小物 ----
for (c, d, nn, ex, fd, on_) in SEC:      # 視線誘導標と消火栓標識
    for k in range(10, len(c)-6):
        if on_[k] and k % 97 == 40: q = c[k]+nn[k]*3.75; FOOT.distance(Point(q)) > .5 and RL.distance(Point(q)) > .5 and prop("hydrant", q, sz_(q)+.1, along(d[k])+np.pi/2)
for u_ in np.linspace(0, 1, 9): q = np.array([20., 21.5])*(1-u_)+np.array([44., 37.5])*u_; DKB.contains(Point(q)) or prop("guide", q, sz_(q)+.03, 0)
for q in ((-70., -61.), (-150., -97.)):
    i_ = int(np.argmin([f.distance(Point(q)) for f in foot])); w_ = front.get(i_)
    if w_: q = w_[1]+(w_[2]-w_[1])*.12+w_[3]*.35; prop("postbox", q, sz_(q)+.02, face_(w_[3]))
exec(_LS['MESH'])
cars = [((27, 27), 'plaza', 1), ((31, 23.5), 'plaza', 1), ((36, 21), 'plaza', 1), ((14, 13), 'plaza', 2)]; far_ = lambda p, m=2.3: RL.distance(Point(p)) > m and TOWER.distance(Point(p)) > 5.5
for c, d, nn, ex, fd, on_ in SEC:
    for k in range(12, len(c)-8, 1):
        if on_[k] and k % 31 == 9:
            sg = 1 if (k//31) % 2 else -1; e_ = float(ex[k, 0 if sg > 0 else 1]); q = c[k]+nn[k]*sg*min(2.15, max(1.35, e_-1.65))      # 左側通行
            if far_(q, 1.9) and FOOT.distance(Point(q)) > 1.3: prop("car", q, sz_(q)+.02, along(d[k])+(np.pi if sg < 0 else 0), int(rs_.choice([4, 1, 2, 6])), int(rs_.integers(0, 7)))
for (x, y), _, k in [((27, 27), 0, 0), ((31, 23.5), 0, 5), ((36, 21), 0, 0), ((14, 13), 0, 4), ((47, 27), 0, 3), ((53.5, 33), 0, 3)]:
    q = np.array([x, y], float)
    if TOWER.distance(Point(q)) > 5.5 and FOOT.distance(Point(q)) > 1.3 and not DKB.contains(Point(q)): prop("car", q, sz_(q)+.02, .75, k, 3)
for (x, y) in [(-478, -404), (-440, -403), (-398, -392), (-372, -381), (-352, -262), (-347, -240), (-330, -300)]:
    q = np.array(shapely.ops.nearest_points(ROAD.buffer(-1.4), Point(x, y))[0].coords[0]); s_ = RL.project(Point(q)); t_ = np.array(RL.interpolate(s_+2).coords[0])-np.array(RL.interpolate(max(0, s_-2)).coords[0])
    if y < -375: t_ /= np.hypot(*t_); q = np.array(shapely.ops.nearest_points(ROAD.buffer(-1.25), Point(np.array(RL.interpolate(s_).coords[0])+np.array([-t_[1], t_[0]])*7))[0].coords[0])      # 川側は歩道なので山側へ寄せる
    if far_(q, 1.7) and FOOT.distance(Point(q)) > .9: prop("car", q, sz_(q)+.02, along(t_), int(rs_.choice([4, 1, 2, 6])), int(rs_.integers(0, 7)))
for (x0, y0), (x1, y1), n_c in (((-187.5, -112), (-183.6, -131), 9), ((-196.6, -120), (-194.4, -136.5), 7), ((-206.8, -132), (-205, -139.5), 3), ((-162.3, -151), (-153.6, -168), 8), ((-174.6, -157), (-167.4, -168.5), 5), ((-232, -135.5), (-222.5, -143.5), 4), ((-326, -250.5), (-314.5, -242.5), 4),
        ((-323.5, -257.5), (-313.8, -265), 5), ((-481.3, -431.5), (-478.4, -446), 6), ((-566.5, -406), (-558, -409.3), 4), ((-593, -414.5), (-588, -415.5), 2)):      # 駐車場の車: 空中写真に写っている列
    a_, b_ = np.array([x0, y0], float), np.array([x1, y1], float); u_ = (b_-a_)/np.hypot(*(b_-a_)); m_ = np.array([-u_[1], u_[0]])
    for k in range(n_c):
        q = a_+(b_-a_)*(k/max(1, n_c-1))
        if rs_.random() < .93 and FOOT.distance(Point(q)) > 1.25 and far_(q, 2.6): prop("car", q, sz_(q)+.02, along(m_)+(np.pi if rs_.random() < .5 else 0), int(rs_.choice([4, 1, 2, 2, 6])), int(rs_.choice([0, 0, 0, 1, 2, 3, 4, 5, 6]))); n_park = globals().get("n_park", 0)+1
log("parked cars", n_park)
for p_, sg in (((-112, -73), 1), ((-215, -122), -1)):      # 路面の「40」(橙)
    c, d, nn = min(SEC, key=lambda s_: np.hypot(*(s_[0]-np.array(p_)).T).min())[:3]; i_ = int(np.hypot(*(c-np.array(p_)).T).argmin()); log('mark40', c[i_].round(1), d[i_].round(2), sg)
    for cx_, Q_ in ((.55, [[(-1.6, -.05), (1.6, -.05), (1.6, -.2), (-1.6, -.2)], [(-.7, .38), (-.35, .38), (-.35, -.36), (-.7, -.36)], [(-.7, .38), (-.35, .38), (1.6, -.05), (1.6, -.2)]]), (-.55, [[(-1.6, .36), (1.6, .36), (1.6, .2), (-1.6, .2)], [(-1.6, -.2), (1.6, -.2), (1.6, -.36), (-1.6, -.36)], [(1.25, .2), (1.6, .2), (1.6, -.2), (1.25, -.2)], [(-1.6, .2), (-1.25, .2), (-1.25, -.2), (-1.6, -.2)]])):
        for q in Q_: mark(c[i_]+nn[i_]*sg*1.52, d[i_]*sg, nn[i_]*sg, [(x, y+cx_) for x, y in q]); paintc[-1] = np.full_like(np.asarray(paintc[-1], float), .9)
for p in ((-58, -44), (-59.5, -45.2), (-61, -46.4), (-62.5, -47.6), (18, 3), (19.5, 4.2)): q = np.array(p, float); FOOT.contains(Point(q)) or prop("cone", q, sz_(q)+.02, 0)
for q in np.linspace(12, RL.length-12, 34):       # マンホール
    p = np.array(RL.interpolate(q).coords[0])+rs_.uniform(-1.6, 1.6, 2); dk.contains(Point(p)) or not ROAD.buffer(-.6).contains(Point(p)) or prop('manhole', p, *(lambda gx, gy: (sz_(p)+.022, np.arctan2(gy, gx), round(float(np.arctan(np.hypot(gx, gy))), 3), 1.))((sz_(p+[.4, 0])-sz_(p-[.4, 0]))/.8, (sz_(p+[0, .4])-sz_(p-[0, .4]))/.8))
for q in ():
    p = np.array(RL.interpolate(q).coords[0])+rs_.uniform(-1.2, 1.2, 2); z_ = sz_(p)+.03; an = np.linspace(0, 2*np.pi, 13)
    if not dk.contains(Point(p)): paint.append(np.array([[[*p, z_], [p[0]+.33*np.cos(u), p[1]+.33*np.sin(u), z_], [p[0]+.33*np.cos(v_), p[1]+.33*np.sin(v_), z_]] for u, v_ in zip(an[:-1], an[1:])])); paintc.append(np.full((12, 3, 2), [.5, .5]))
for x, y in ((-172, -88), (-268, -158), (-318, -215), (-345, -262), (-300, -312)): q = np.array(shapely.ops.nearest_points(ROAD.boundary, Point(x, y))[0].coords[0]); FOOT.distance(Point(q)) > .3 and prop("mirror", q, sz_(q), face_(np.array(RL.interpolate(RL.project(Point(q))).coords[0])-q))
# ---- 川の石と草 ----
hwz = RegularGridInterpolator((cy, cx), WZ, bounds_error=False, fill_value=None); WN_ = WATER.intersection(RL.buffer(120)); rocks = []; grass = []
for l in shapely.get_parts(WN_.boundary):
    for q in np.arange(0, l.length, 1.5):
        p = np.array(l.interpolate(q).coords[0])
        if WB.distance(Point(p)) > .5 or dk.contains(Point(p)): continue
        for _ in range(1 if rs_.random() < .75 else 2):
            r = p+rs_.normal(0, 1.0, 2); s_ = float(np.clip(rs_.lognormal(-.75, .45), .18, 1.3)); rocks.append([*v3(*r, max(float(hwz((r[1], r[0]))), float(ground(*r)[0]))-.05), round(s_, 2)])
        if rs_.random() < .8:
            r = p+rs_.normal(0, 2.2, 2)
            if not WATER.contains(Point(r)) and not ROAD.contains(Point(r)) and not FOOT.contains(Point(r)): grass.append([*v3(*r, float(ground(*r)[0])-.05), round(float(rs_.uniform(.45, 1.15)), 2)])
gb = WN_.bounds
for _ in range(500):
    r = np.array([rs_.uniform(gb[0], gb[2]), rs_.uniform(gb[1], gb[3])])
    if WN_.contains(Point(r)): rocks.append([*v3(*r, float(hwz((r[1], r[0])))-.1), round(float(np.clip(rs_.lognormal(-.5, .4), .3, 1.5)), 2)])
rs_.shuffle(rocks); rs_.shuffle(grass); PR["rock"] = rocks[:1700]; PR["grass"] = grass[:1700]
# ---- 植え込みと街路樹 (trees.bin に追記) ----
extra = []
for (x, y, h_, col_) in [(-319, -210, 7.5, (70, 96, 40)), (-300, -209, 5.5, (96, 104, 44)), (-309, -228, 4.6, (120, 78, 46)), (-340, -238, 4.5, (84, 110, 50)), (-324, -262, 5.5, (66, 92, 42)), (-330, -276, 4.5, (60, 90, 40))]:
    if FOOT.distance(Point(x, y)) > .8 and far_((x, y), 2.4): extra.append([x*10, float(ground(x, y)[0])*10, -y*10, h_*10, 60, *col_])
for w_ in WP:
    i, p0, p1, n_, zl, zh, Lw, lev = flat(w_)
    if style[i][0] in (1, 7, 10, 2) and Lw > 4 and 4 < nR((p0+p1)/2) < 45:
        for u_ in np.arange(.8, Lw-.6, 1.5):
            q = p0+(p1-p0)*u_/Lw+n_*1.05
            if rs_.random() < .45 and not RDB.contains(Point(q)) and FOOT.distance(Point(q)) > .5 and not WATER.contains(Point(q)) and far_(q, 2.5): extra.append([q[0]*10, float(ground(*q)[0])*10, -q[1]*10, rs_.uniform(10, 22), rs_.uniform(40, 100), 62, 92, 40])
for q, z_ in RIVT:      # 川岸の木立
    if not WATER.buffer(.7).contains(Point(q)) and not RDB.contains(Point(q)) and FOOT.distance(Point(q)) > 1: g_ = float(ground(*q)[0]); extra.append([q[0]*10, g_*10, -q[1]*10, (z_-g_)*10+rs_.uniform(14, 48), rs_.uniform(60, 100), *[int(v_*rs_.uniform(.85, 1.15)) for v_ in (72, 104, 44)]])
for u_ in np.linspace(0, 1, 11):      # 紗らの脇の竹
    q = np.array([-482.6, -447.])*(1-u_)+np.array([-483.6, -424.])*u_+rs_.uniform(-.5, .5, 2)
    if FOOT.distance(Point(q)) > .4 and not RDB.contains(Point(q)): extra.append([q[0]*10, float(ground(*q)[0])*10, -q[1]*10, rs_.uniform(55, 88), 34, 84, 108, 50])
exec(_KT['PROP']); _fz = unary_union([FCLEAR, TKC]); trees = trees[~shapely.contains_xy(_fz, trees[:, 0]/10, -trees[:, 2]/10)]; extra = [e for e in extra if not _fz.contains(Point(e[0]/10, -e[2]/10))]
# 川の土手と建物のすぐ横には木を置かず、背の高い草にする(境内・天成園の庭・宿の脇の竹は別に作っているので除く)
_kp = Point(-10, -318).buffer(110); _tw = unary_union([RX, LOOPL]); _far = FOOT.buffer(70).union(_tw.buffer(70)); [shapely.prepare(v) for v in (_kp, _far, WATER, FOOT)]; TUFT = []
def notree(T):
    T = np.asarray(T, float); p = np.column_stack([T[:, 0], -T[:, 2]])/10; g = shapely.points(p); H = T[:, 3]/10; r = (shapely.distance(g, FOOT) < np.clip(H*.7, 5, 9))|((shapely.distance(g, WATER) < 27)|(shapely.distance(g, LOOPL) < 14))&shapely.contains(_far, g); bam = (T[:, 4] == 34)&(T[:, 5] == 84); return r&~shapely.contains(_kp, g)&~bam&(p[:, 0] > -700)
_n0 = len(trees)+len(extra); _m = notree(trees); _me = notree(extra); _gone = np.concatenate([np.asarray(trees, float)[_m], np.asarray(extra, float)[_me]]); trees = trees[~_m]; extra = [e for e, k in zip(extra, _me) if not k]
for x_, _y, z_, *_r in _gone:
    if _tw.distance(Point(x_/10, -z_/10)) > 90: continue
    for _ in range(2):
        q = np.array([x_/10, -z_/10])+rs_.normal(0, 1.5, 2)
        if FOOT.distance(Point(q)) > .5 and ROAD.distance(Point(q)) > .5 and _tw.distance(Point(q)) > 1.3 and WATER.distance(Point(q)) > .4: TUFT.append([*v3(*q, float(ground(*q)[0])-.02), round(float(rs_.uniform(.32, .6)), 2)])
log("trees to grass", len(_gone), "/", _n0, "tufts", len(TUFT)); extra += HEDGE+FMAPLE+TKTREE; _tr = sj_trees(np.concatenate([trees, np.array(extra).round().astype(np.int16)])); _wt = shapely.contains_xy(WATER.buffer(.3), _tr[:, 0]/10, -_tr[:, 2]/10); log("trees in river removed", int(_wt.sum())); _tr[~_wt].tofile(ROOT/"public/trees.bin"); PR["wire"] = WIRES; PR["twin"] = [[*v3(*q[:2], q[2]), round(float(q[3]), 2)] for q in LAN2]
surface = _surf0; put("paint", np.concatenate(paint), np.concatenate(paintc)); put("walk", np.concatenate(walk), np.concatenate(walkuv)); exec(open(ROOT/"scripts/windows.py", encoding="utf-8").read())
exec(open(ROOT/"scripts/river.py", encoding="utf-8").read()); PR["rock"] += BROCK+FROCK; PR["grass"] += BGRASS+TUFT+FGR
for k_ in ("stall", "flag", "ac", "plant", "pipev", "pipe", "vent", "meter", "lantern", "board", "bench", "vend"): PR[k_] = [a for a in PR.get(k_, []) if not TKS.distance(Point(a[0], -a[2])) < 1.1 or (k_ == "flag" and abs(a[3]-along(_td)-.5) < .01)]; PR[k_] = [a for a in PR[k_] if not FCLEAR.contains(Point(a[0], -a[2]))]
PR["bridge"] = {}
for k_, i_ in bridge_ids().items():
    l_, _p, z_, L_, _k = DECKS[i_]; a_, b_ = np.array(l_.coords[0]), np.array(l_.coords[-1]); m_ = (a_+b_)/2; PR["bridge"][k_] = [round(float(q), 3) for q in (a_[0], z_[0]-Oz if False else z_[0], -a_[1], np.arctan2(*(b_-a_)[::-1]), m_[0], -m_[1])]
for k_, v_ in STATION.items(): PR["bridge"][k_] = v_
exec(open(ROOT/'scripts/backs.py', encoding='utf-8').read()); exec(open(ROOT/'scripts/ways.py', encoding='utf-8').read()); json.dump(PR, open(ROOT/"public/props.json", "w")); log("props", {k: len(v) for k, v in PR.items()}, "shrubs", len(extra))
