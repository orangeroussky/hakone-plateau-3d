# 駅→あじさい橋→早川の河川敷→石段→三枚橋→国道1号の線路沿い→駅 の散歩道 (build_geometry.py / street.py から #== で分けて実行)
#==TERRAIN
_lp = lambda i: LineString(byid[i][2])
SPATH, NPATH, SDOWN, SSTEP, NSTEP = _lp(1415134300), _lp(558920245), _lp(1415134299), _lp(1415134298), _lp(558920246)
R1E = _lp(252842318); FB3 = _lp(1415134307)
LOOP = unary_union([_lp(k) for k in (130424049, 1415134329, 1415134305, 1415134299, 1415134300, 1415134298, 1415134330, 1415134307, 118554602, 558920247, 558920245, 235917743)]).intersection(box(-60, -120, 520, 150)); LOOPL = LOOP.difference(Point(20, 0).buffer(45))
CZ0 = CZ.copy()      # 擁壁を掘る前の高さ(車道はこちらに敷く)
def _at(Z, q): return RegularGridInterpolator((cy, cx), Z, bounds_error=False, fill_value=None)(np.asarray(q, float)[..., ::-1])
_af = lambda a: float(np.ravel(_at(*a))[0])
def _samp(l, st=1.): return np.array([l.interpolate(q).coords[0] for q in np.linspace(0, l.length, max(3, int(l.length/st)+1))])
def _carve(l, z, w0, w1, dz=0., keep=None, cut=1.2):
    """線lに沿って幅w0まで高さz、w1までに元の地形へすりつける"""
    global CZ
    m = shapely.dwithin(l, shapely.points(CX, CY), w1); j, i = np.nonzero(m); P_ = shapely.points(CX[j, i], CY[j, i]); s = shapely.line_locate_point(l, P_); d = shapely.distance(P_, l); zt = np.interp(s, np.linspace(0, l.length, len(z)), z)+dz; k = np.clip((d-w0)/(w1-w0), 0, 1); v = zt*(1-k)+CZ[j, i]*k; v = np.clip(v, zt-np.maximum(0, d-w0)*cut, zt+np.maximum(0, d-w0)*cut)
    ok = ~shapely.contains_xy(ROAD.buffer(1.4), CX[j, i], CY[j, i]) | (keep is not None); ok &= ~inw[j, i]; CZ[j[ok], i[ok]] = v[ok]
def _prof(l, sm=7, lift_=.9):
    q = _samp(l); n_ = np.gradient(q, axis=0); n_ = np.stack([-n_[:, 1], n_[:, 0]], 1)/(np.hypot(*n_.T)[:, None]+1e-9); z = np.median([_at(CZ, q+n_*o) for o in (-1.5, 0, 1.5)], 0); z = gaussian_filter1d(z, sm, mode="nearest"); return q, np.maximum(z, gaussian_filter1d(_at(WZ, q), 9, mode="nearest")+lift_)
# 国道1号の川側: 切石積みの擁壁の天端の線
_c = _samp(R1E); _t = np.gradient(gaussian_filter1d(_c, 3, axis=0, mode="nearest"), axis=0); _t /= np.hypot(*_t.T)[:, None]; _n = np.stack([-_t[:, 1], _t[:, 0]], 1); _n *= np.where(_n[:, 1] < 0, 1, -1)[:, None]; _e = np.full(len(_c), np.nan)
for i_, (p, n_) in enumerate(zip(_c, _n)):
    r_ = [g_ for g_ in shapely.get_parts(LineString([p, p+n_*16]).intersection(ROAD)) if g_.distance(Point(p)) < .4]
    if r_ and 131 < p[0] < 447: _e[i_] = min(r_[0].length, 6.6)
_k = np.flatnonzero(~np.isnan(_e)); _k = np.arange(_k[0], _k[-1]+1); _e = np.interp(np.arange(len(_e)), np.flatnonzero(~np.isnan(_e)), _e[~np.isnan(_e)]); _e = gaussian_filter1d(shapely.ops.np.median([np.roll(_e, o) for o in range(-4, 5)], 0) if False else _e, 5, mode="nearest")
if _c[_k[0]][0] > _c[_k[-1]][0]: _k = _k[::-1]
WTOP = _c[_k]+_n[_k]*_e[_k][:, None]; WN = _n[_k]; WC = _c[_k]; WE = _e[_k]; WZT = gaussian_filter1d(_at(CZ0, _c[_k]+_n[_k]*2.5), 5, mode="nearest")+.12; WL_ = LineString(WTOP)
NQ, NZ = _prof(NPATH, 9); SQ, SZ_ = _prof(SPATH, 9)
_ns = shapely.line_locate_point(NPATH, shapely.points(WTOP)); _nd = shapely.distance(shapely.points(WTOP), NPATH)
WZB = np.where(_nd < 26, np.interp(_ns, np.linspace(0, NPATH.length, len(NZ)), NZ), np.nan); _w = _at(CZ0, WTOP+WN*8.5); WZB = np.where(np.isnan(WZB), _w, WZB); WZB = gaussian_filter1d(np.minimum(WZB+.25, WZT-2.2), 10, mode="nearest")      # 壁の足元の段の高さ
_wl = Polygon(np.vstack([WTOP-WN*3.0, (WTOP+WN*3.4)[::-1]])).buffer(0); _wo = Polygon(np.vstack([WTOP+WN*1., (WTOP+WN*8.5)[::-1]])).buffer(0)
_m = shapely.contains_xy(_wo, CX, CY)&~inw; _p = shapely.points(CX[_m], CY[_m]); _s = shapely.line_locate_point(WL_, _p); _d = shapely.distance(_p, WL_); _z = np.interp(_s, np.linspace(0, WL_.length, len(WZB)), WZB); CZ[_m] = _z-np.clip(_d-4.5, 0, 9)*.05
_carve(NPATH, NZ, 2.6, 6.5); _carve(SPATH, SZ_, 2.6, 6.5)
_m = shapely.contains_xy(_wl, CX, CY); _p = shapely.points(CX[_m], CY[_m]); CZ[_m] = np.interp(shapely.line_locate_point(WL_, _p), np.linspace(0, WL_.length, len(WZB)), WZB)-.7
# あじさい橋のたもとから河川敷へ下る石段 / 河川敷から三枚橋の通りへ上る石段
def _stair(l, z0, z1): q = _samp(l, .5); return q, np.linspace(z0, z1, len(q))
_a, _b = SDOWN.coords[0], SDOWN.coords[-1]; _fl = _a[1] < _b[1]; SDOWN = SDOWN if _fl else LineString(SDOWN.coords[::-1]); DQ, DZ = _stair(SDOWN, _af((CZ0, SDOWN.coords[0]))+.05, float(np.interp(SPATH.project(Point(SDOWN.coords[-1])), np.linspace(0, SPATH.length, len(SZ_)), SZ_))+.05); _carve(SDOWN, DZ, 3.3, 8.0, -.5, cut=.8)
SSTEP = SSTEP if SSTEP.coords[0][1] < SSTEP.coords[-1][1] else LineString(SSTEP.coords[::-1]); _q = np.array(SSTEP.coords); _u = (_q[0]-_q[-1])/np.hypot(*(_q[0]-_q[-1])); _top = _q[0]+_u*0; TQ, TZ = _stair(LineString([_top, _q[-1]]), _af((CZ0, _top+_u*1.5))+.05, float(np.interp(SPATH.project(Point(_q[-1])), np.linspace(0, SPATH.length, len(SZ_)), SZ_))+.05); _carve(LineString([_top, _q[-1]]), TZ, 3.4, 8.0, -.5, keep=1, cut=.8)
# 国道から北岸の河川敷へ、石垣に沿って下りる石段 (x=313→343)
_i0, _i1 = int(np.abs(WTOP[:, 0]-313).argmin()), int(np.abs(WTOP[:, 0]-342).argmin()); GQ = np.stack([WTOP[k]+WN[k]*1.75 for k in range(_i0, _i1+1)]); GZ = np.linspace(WZT[_i0]+.03, WZB[_i1]+.12, len(GQ))
log("loop", round(LOOP.length), "wall", round(WL_.length), "height", (WZT-WZB).round(1)[::40].tolist(), "stairs", (DZ[0]-DZ[-1]).round(1), (TZ[0]-TZ[-1]).round(1), (GZ[0]-GZ[-1]).round(1), "wall-path", _nd[_nd < 26].min().round(1))
_ov = Polygon(np.vstack([WTOP+WN*.05, (WTOP+WN*12)[::-1]])).buffer(0); ROAD = ROAD.difference(_ov); ROADW = ROAD.intersection(WL_.buffer(6)); shapely.prepare(ROADW)
#==LOTS
# 空中写真に写っている駐車場と、車の並び (x0,y0,x1,y1,台数,車の向き: 0=列に直角)
LOT = [Polygon(p) for p in (((163, -11.5), (222, -13), (221, -39.5), (192, -39), (176, -33), (165.5, -22)), ((258, 2), (283, 2), (284, 15), (290, 17), (289, 27.5), (303, 27.5), (305, 31), (342, 32.5), (342, 20), (340, 0), (334, -14), (338, -32), (256, -37), (254.5, -20), (258, -12.5)),
    ((250, -46), (312, -43), (312.5, -56), (285, -59), (268, -52)), ((91, -56), (100, -47), (124, -48), (128, -59), (140, -65), (138, -82), (121, -81.5), (101, -76), (91, -63)), ((500, -1), (511, -2.5), (539, -14), (540, -25), (520, -26), (503, -19)), ((423, -39), (440, -38.5), (443.5, -60), (426, -60)), ((378, 4), (400, 4), (400, -9), (381, -9)), ((317, -57), (334, -62), (346, -78), (344, -92), (333, -108), (322, -103)), ((561, -101), (586, -100), (586, -82), (562, -83)))]
LOTROW = [(168.5, -14, 213, -16.4, 17), (182, -23, 212, -26, 12), (167, -23.5, 181, -32.5, 6), (184.5, -33.2, 212, -36.8, 11), (287.2, 3, 287.2, 14, 5), (292, 1.5, 292, 21, 8), (303, 1, 303, 12, 4), (308, -31, 308, 24, 20), (318, -18, 318, 24, 16), (321, 21, 340, 21, 7), (321, 29.8, 340, 29.8, 6), (262, -8.5, 293, -8, 11), (256, -18.5, 294, -16.8, 14), (263, -32, 295, -30, 11), (270, -47.5, 304, -46, 12), (121, -80, 137, -77.5, 6), (104, -66, 119, -72, 5), (107, -50.5, 122, -51.5, 5), (97, -61, 101, -50, 4), (512, -7, 535, -17, 9), (505, -15, 502, -4, 4), (425.5, -41.2, 438, -41.2, 5), (429, -55.5, 440, -58, 4), (381, -1, 396, -1, 5), (327, -92, 334, -80, 5), (333, -94, 340, -82, 5), (565, -86, 584, -86, 7), (565, -96, 584, -96, 7)]
LOTU = unary_union(LOT).difference(footc.buffer(.6)).difference(ROAD.buffer(-.05)).difference(WATER.buffer(1))
#==MESH
LA, LU, LK, MA, MU, MK, CO_ = [], [], [], [], [], [], []      # 歩く面 / 石積み / 見えない当たり
def quads(P, S, T, kind, wdt, wall=False, flip=False):
    """P[i][j]=(x,y,z) の格子。S[i]=道のり T[j]=横の位置"""
    A_, U_, K_ = (MA, MU, MK) if wall else (LA, LU, LK); P = np.asarray(P, float); n, m = P.shape[:2]; T = np.broadcast_to(T, (n, m)); w_ = np.broadcast_to(wdt, n)
    for i in range(n-1):
        for j in range(m-1):
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; q = q[::-1] if flip else q
            if not wall:
                e1, e2 = P[q[2]]-P[q[0]], P[q[3]]-P[q[1]]
                if e1[0]*e2[1]-e1[1]*e2[0] < 0: q = q[::-1]
            for f in ((0, 1, 2), (0, 2, 3)): A_.append([P[q[k]] for k in f]); U_.append([[S[q[k][0]], T[q[k]]] for k in f]); K_.append([[kind, w_[q[k][0]]] for k in f])
def nrm(q): t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]+1e-9; return t, np.stack([-t[:, 1], t[:, 0]], 1)
def way(q, z, w0, w1, kind, up=.04, mz=True):
    """中心線qに沿う舗装。w0:左 w1:右(負)"""
    t, n = nrm(gaussian_filter1d(q, 2, axis=0, mode="nearest")); w0, w1 = np.broadcast_to(w0, len(q)), np.broadcast_to(w1, len(q)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; P = []
    for k_ in np.linspace(0, 1, 4): p = q+n*(w1+(w0-w1)*k_)[:, None]; g = z+up if not mz else np.maximum(z, _at(CZ, p))+up; P.append(np.column_stack([p, g]))
    P = np.stack(P, 1); T = np.stack([(w0-w1)*k_ for k_ in np.linspace(0, 1, 4)], 1); quads(P, s, T, kind, w0-w1)
def coll(a, b, z0, z1, h=1.2): CO_.extend([[[*a, z0-.3], [*b, z1-.3], [*b, z1+h]], [[*a, z0-.3], [*b, z1+h], [*a, z0+h]]])
def stairs(q, z, w, kind=2, rise=.165):
    """折れ線に沿う石段"""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; N = max(2, int(round(abs(z[0]-z[-1])/rise))); t, n = nrm(gaussian_filter1d(q, 1, axis=0, mode="nearest")); at = lambda v: (np.array([np.interp(v, s, q[:, k]) for k in (0, 1)]), np.array([np.interp(v, s, n[:, k]) for k in (0, 1)]))
    zz = lambda i: z[0]+(z[-1]-z[0])*(i+1)/N; L = s[-1]
    for i in range(N):
        (a, na), (b, nb) = at(L*i/N-.02), at(L*(i+1)/N+.02); z_ = zz(i); zn = zz(i-1) if i else z[0]; r = [np.r_[a+na*w/2, z_], np.r_[a-na*w/2, z_], np.r_[b-nb*w/2, z_], np.r_[b+nb*w/2, z_]]; quads([[r[1], r[0]], [r[2], r[3]]], [L*i/N, L*(i+1)/N], [0, w], kind, w)
        for A_, n_, z1 in ((b, nb, zz(i+1) if i < N-1 else z[-1]-.3),): quads([[np.r_[A_-n_*w/2, z_], np.r_[A_+n_*w/2, z_]], [np.r_[A_-n_*w/2, z1-.05], np.r_[A_+n_*w/2, z1-.05]]], [0, .16], [0, w], kind+.5, w, True)
        for sg in (1, -1): p_, r_ = a+na*w/2*sg, b+nb*w/2*sg; quads([[np.r_[p_, z_], np.r_[p_, z_-1.4]], [np.r_[r_, z_], np.r_[r_, z_-1.4]]], [L*i/N, L*(i+1)/N], [0, 1.4], 5, 1.4, True, sg < 0)
way(SQ, SZ_, .85, -.85, 0); way(NQ, NZ, .8, -.8, 6)
stairs(DQ, DZ, 1.8); stairs(TQ, TZ, 2.0); stairs(GQ, GZ, 1.5)
# 石垣: 上は布積みの切石、下は玉石積み
_s = np.r_[0, np.cumsum(np.hypot(*np.diff(WTOP, axis=0).T))]; hU = np.maximum(WZT-WZB-1.7, .8); zM = WZT-hU
P_ = [np.column_stack([WTOP+WN*o, z]) for o, z in ((-.42, WZT+.22), (.0, WZT+.22), (.0, WZT))]; quads(np.stack(P_, 1), _s, [0, .42, .64], 3, .64, True)
P_ = [np.column_stack([WTOP+WN*o[:, None], z]) for o, z in ((0*hU, WZT), (hU*.16, zM), (hU*.16+.35, zM))]; quads(np.stack(P_, 1), _s, np.stack([0*hU, hU*1.013, hU*1.013+.35], 1), 4, hU, True)
b0 = hU*.16+.35; P_ = [np.column_stack([WTOP+WN*o[:, None], z]) for o, z in ((b0, zM), (b0+.25, zM-.45), (b0+.85, WZB+.55), (b0+1.15, WZB-.5))]; quads(np.stack(P_, 1), _s, [0, .52, 1.4, 2.5], 5, 2, True)
for i_ in range(0, len(WTOP)-3, 3):
    if not (abs(WTOP[i_][0]-313.5) < 1.6): coll(WTOP[i_]-WN[i_]*.3, WTOP[i_+3]-WN[i_+3]*.3, WZT[i_], WZT[i_+3])
# 国道の川側の歩道(乱張りの石畳)と縁石
_ka, _kb = np.full(len(WC), 3.42), WE-.42; za_ = surface(*(WC+WN*3.42).T)+.17; za_ = gaussian_filter1d(np.maximum(za_, WZT-.12), 2, mode="nearest"); WZS = np.maximum(za_, WZT-.03)
P_ = np.stack([np.column_stack([WC+WN*o[:, None], z]) for o, z in ((_ka-.02, za_-.3), (_ka, za_), (_ka+.16, za_+.005))], 1); quads(P_, _s, [0, .3, .46], 3, .46)
P_ = np.stack([np.column_stack([WC+WN*(_ka+.16+(_kb-_ka-.16)*k_)[:, None], za_+(WZS+.02-za_)*k_]) for k_ in np.linspace(0, 1, 4)], 1); quads(P_, _s, np.stack([(_kb-_ka-.16)*k_ for k_ in np.linspace(0, 1, 4)], 1), 1, _kb-_ka-.16)
for i_ in range(1, len(WTOP)-3, 2):      # 茶色の柵
    a_, b_ = WTOP[i_]-WN[i_]*.2, WTOP[i_+2]-WN[i_+2]*.2
    if 311.9 < (a_[0]+b_[0])/2 < 314.6: continue
    z0_, z1_ = WZT[i_]+.22, WZT[i_+2]+.22; m_ = (a_+b_)/2; L_ = np.hypot(*(b_-a_)); prop("bfence", m_, (z0_+z1_)/2, along(b_-a_), round(float(np.arctan2(z1_-z0_, L_)), 3), round(float(L_/2), 3))
for i_ in range(6, len(WTOP)-6, 7): q = WC[i_]+WN[i_]*3.75; prop("bollard", q, za_[i_], 0)
LAMP3 = []
for i_ in range(14, len(WTOP)-6, 26): q = WTOP[i_]-WN[i_]*.75; LAMP3.append([*v3(q[0], q[1], WZS[i_]), round(float(along(-WN[i_])), 3)])
PR["lamp3"] = LAMP3
def handrail(q, z, off, h=.02):
    t, n = nrm(gaussian_filter1d(q, 1, axis=0, mode="nearest")); k = np.unique(np.r_[np.arange(0, len(q)-1, max(1, int(2/np.hypot(*(q[1]-q[0]))))), len(q)-1])
    for i, j in zip(k[:-1], k[1:]):
        a_, b_ = q[i]+n[i]*off, q[j]+n[j]*off; L_ = np.hypot(*(b_-a_)); prop("redrail", (a_+b_)/2, (z[i]+z[j])/2+h, along(b_-a_), round(float(np.arctan2(z[j]-z[i], L_)), 3), round(float(np.hypot(L_, z[j]-z[i])/2), 3)); coll(a_, b_, z[i], z[j], 1)
_gs = -.8 if nrm(GQ)[1][0]@WN[_i0] < 0 else .8; handrail(GQ, GZ, _gs); handrail(DQ, DZ, 1.0); handrail(TQ, TZ, 1.1); handrail(TQ, TZ, -1.1)
# 三枚橋: 歩道橋の床は乱張りの石畳
for l, pg, ze, L, kind in [DECKS[bridge_ids()["brp"]]]: q = _samp(l); way(q, np.linspace(*ze, len(q))+.07, 1.0, -1.0, 1.25, .03, False); t, n = nrm(q); [coll(q[i]+n[i]*o, q[i+1]+n[i+1]*o, *(ze[0]+(ze[1]-ze[0])*np.array([i, i+1])/len(q))) for o in (1.12, -1.12) for i in range(3, len(q)-4)]
for l, pg, ze, L, kind in [DECKS[bridge_ids()["bro"]]]: q = _samp(l); t, n = nrm(q); [coll(q[i]+n[i]*o, q[i+1]+n[i+1]*o, *(ze[0]+(ze[1]-ze[0])*np.array([i, i+1])/len(q))) for o in (3.85, -3.85) for i in range(3, len(q)-4)]
# 山側: 縁石と丸い植え込み
HEDGE = []
for i_ in range(18, len(WC)-22):
    if i_ % 2 == 0: q = WC[i_]-WN[i_]*5.6; HEDGE.append([q[0]*10, float(ground(*q)[0])*10-6, -q[1]*10, rs_.uniform(13, 21), rs_.uniform(30, 90), int(rs_.integers(48, 70)), int(rs_.integers(78, 96)), 38])
def zeb(p, d_, w, L_=3.):
    """横断歩道: p=中心 d_=歩く向き w=歩く距離"""
    d_ = np.array(d_, float)/np.hypot(*d_); n_ = np.array([-d_[1], d_[0]])
    for o in np.arange(-w/2+.35, w/2-.2, .9):
        for k_ in np.arange(-L_/2, L_/2-.4, 1.): mark(np.array(p, float), n_, -d_, [(k_, o-.22), (k_+1, o-.22), (k_+1, o+.22), (k_, o+.22)])
zeb((117, 60.4), (10, 3.2), 11, 3.4); zeb((163, -26), (6.5, 5), 8, 3); zeb((464, 69.6), (12, -4.5), 12, 3); zeb((453.5, 80.5), (3.2, 7), 9.5, 3.4); zeb((444, -58.7), (1, -.12), 8, 3)
for i_ in (118554609, 1415134330, 118554602, 118554605, 118554613):      # 三枚橋へ続く通りの白線
    if i_ not in byid: continue
    g_ = byid[i_][2]
    if len(g_) < 2: continue
    l_ = LineString(g_); c, d, nn, ex, fd = section(l_, 3); w_ = ex.sum(1); ok_ = (w_ > 4.4)&(w_ < 11)&(ex.min(1) > 1)
    if byid[i_][1].get("bridge"):      # 橋の上は橋面の高さで引く
        k_ = [q for q in DECKS if q[0].distance(l_.interpolate(.5, normalized=True)) < 2 and q[4] != "footway"]
        if not k_: continue
        z_ = lambda v: np.interp(v, [0, 1], k_[0][2] if np.hypot(*(np.array(k_[0][0].coords[0])-g_[0])) < 5 else k_[0][2][::-1])+.11; u_ = np.linspace(0, 1, len(c)); w1_ = 2.95 if i_ == 118554602 else k_[0][1].area/k_[0][3]/2-.75
        for o_, col_ in ((w1_, .1), (-w1_, .1), (0, .1)): ribbon(c+nn*(o_-.065), c+nn*(o_+.065), z_(u_), z_(u_), (np.arange(len(c)) % 10 < 5) if o_ == 0 else np.ones(len(c), bool), paint, paintc, lambda k: np.full((2, 3, 2), [col_, .5]))
        continue
    for s, sg in ((0, 1), (1, -1)): stripe(c, nn, sg*(ex[:, s]-.45), .13, ok_, .1)
    if byid[i_][1].get("highway") == "secondary": stripe(c, nn, np.zeros(len(c)), .13, ok_&(np.arange(len(c)) % 10 < 5), .1)
PRKC = []; LB_ = unary_union(LOT).buffer(1)
for x0, y0, x1, y1, n_c in LOTROW:      # 枠線と車
    a_, b_ = np.array([x0, y0], float), np.array([x1, y1], float); L_ = np.hypot(*(b_-a_)); u_ = (b_-a_)/L_; m_ = np.array([-u_[1], u_[0]]); pt_ = L_/max(1, n_c-1); pt_ = pt_ if pt_ > 2.35 else 2.5; nb_ = int(L_/pt_)+1
    for k in range(nb_+1):
        q = a_+u_*(k-.5)*pt_
        if FOOT.distance(Point(q)) > 1.5 and not ROAD.contains(Point(q)): mark(q, m_, -u_, [(-2.4, -.05), (2.4, -.05), (2.4, .05), (-2.4, .05)])
    for k in range(nb_):
        q = a_+u_*k*pt_+m_*rs_.normal(0, .12)
        if rs_.random() < .84 and FOOT.distance(Point(q)) > 2.2: prop("car", q, sz_(q)+.045, along(m_)+(np.pi if rs_.random() < .5 else 0)+rs_.normal(0, .015), int(rs_.choice([4, 1, 2, 2, 6, 4, 1])), int(rs_.choice([0, 0, 0, 1, 1, 2, 3, 4, 5, 6])))
_f = lambda a: np.asarray(a, np.float32); put("lane", _f(LA), _f(LU), _f(LK)); put("mason", _f(MA), _f(MU), _f(MK)); put("collider", _f(CO_))
