# 天成園の庭: 玉簾の滝・飛烟の滝・池・足湯・玉簾神社への石段 (build_geometry.py / street.py から #== で分けて実行。岩壁の形は parts_falls.py と共用)
# 資料: Wikimedia Commons の滝の写真(2019-11), OSMの滝・池・小道・足湯の位置。岩の細部・庭の植え込み・神社の社殿は推定
#==SHAPE
import numpy as np
FT_C, FT_N = np.array([-826., -433.]), np.array([.894, -.447]); FT_T = np.array([.447, .894]); FH_C, FH_N = np.array([-802.6, -416.6]), np.array([.514, -.857]); FH_T = np.array([.857, .514]); FGZ = 32.1; FPW = 31.72; FPO = 31.45
f2w = lambda C, N, T, n, t: C+np.multiply.outer(np.asarray(n, float), N)+np.multiply.outer(np.asarray(t, float), T)
def _h2(x, y, s=0.): v = np.sin(x*127.1+y*311.7+s*74.7)*43758.5453; return v-np.floor(v)
def vor(x, y, s=0.):
    """石の割れ目つきのセル: (縁までの近さ, セルごとの乱数)"""
    ix, iy = np.floor(x), np.floor(y); a = np.full(x.shape, 9.); b = np.full(x.shape, 9.); r = np.zeros(x.shape)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            cx, cy = ix+i, iy+j; d = np.hypot(cx+.15+.7*_h2(cx, cy, s)-x, cy+.15+.7*_h2(cy, cx, s+3)-y); m = d < a; b = np.where(m, a, np.minimum(b, d)); r = np.where(m, _h2(cx, cy, s+9), r); a = np.where(m, d, a)
    return np.clip((b-a)/.35, 0, 1), r
def vn(x, y, s=0.):
    ix, iy = np.floor(x), np.floor(y); f, g = x-ix, y-iy; f, g = f*f*(3-2*f), g*g*(3-2*g); return (_h2(ix, iy, s)*(1-f)+_h2(ix+1, iy, s)*f)*(1-g)+(_h2(ix, iy+1, s)*(1-f)+_h2(ix+1, iy+1, s)*f)*g
fbm = lambda x, y, s=0.: vn(x, y, s)*.55+vn(x*2.1, y*2.1, s+1)*.28+vn(x*4.3, y*4.3, s+2)*.17
ss = lambda a, b, x: (lambda q: q*q*(3-2*q))(np.clip((x-a)/(b-a), 0, 1))
def rockT(t, v):
    """玉簾の滝の岩壁: v=0(池の中)→.7(落ち口)→1(奥の棚) → (n, z)"""
    t, v = np.broadcast_arrays(np.asarray(t, float), np.asarray(v, float)); a = np.clip(v/.7, 0, 1); b = np.clip((v-.7)/.3, 0, 1); sd = ss(6.2, 11.5, np.abs(t+1.0)); top = 8.35-5.6*sd+.5*(fbm(t*.5, t*0+3.3)-.5); z = -1.1+(top+1.1)*a; n = -1.45-.17*np.maximum(z, 0)-3.2*sd-6.4*b
    c, r = vor(t*.62+.4*vn(t*.7, z*.7), z*.85, 1.); c2, r2 = vor(t*1.5, z*1.9+.3, 5.); k = 1-b*.75
    n = n+k*((r-.5)*.95*c+(r2-.5)*.36*c2+(fbm(t*.42, z*.4, 7)-.5)*1.5+(fbm(t*3.1, z*3.1, 8)-.5)*.22+.20*((lambda m: ss(.0, .6, m)*ss(1., .72, m))(np.mod(z*1.05+.35*vn(t*.8, z*.3, 14)*2, 1))-.5)*(.4+.6*vn(t*.6, z*.5, 15))-.06*np.exp(-((vor(t*2.6+.5*vn(t*2, z*2, 16), z*3.3, 17.)[0])/.35)**2))+1.25*np.exp(-((t-1.75)**2/.62+(z-4.35)**2/.42))+.7*np.exp(-((t+6)**2/1.5+(z-1)**2/1.2)); z = z+b*(.5+.35*(fbm(t*.9, n*.6, 4)-.5))+.22*(r2-.5)*c2*(1-a)*0
    return n, FGZ+z
def profH(s): return np.interp(s, [-1, 0, 1.6, 3.2, 5.4, 8.5, 12, 16.5, 20], [30.8, 31.5, 33.3, 35.6, 37.6, 40.0, 42.2, 44.6, 46.6])
def rockH(t, s):
    """飛烟の滝: 石を積んだ段々の滝。s=奥行き(0=池, 18=上)"""
    t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); w = 4.6-.14*s; sd = ss(0, 3.2, np.abs(t)-w); c, r = vor(t*.95+.2*vn(s, t), s*.95, 2.); c2, r2 = vor(t*2.0, s*2.1, 6.)
    return s, profH(s)-sd*(.5+.25*np.minimum(s, 8))+np.sqrt(np.clip(1-(1-c)**2, 0, 1))*(.25+.75*r)*.70+np.sqrt(np.clip(1-(1-c2)**2, 0, 1))*r2*.24+(fbm(t*4.2, s*4.2, 9)-.5)*.10+(fbm(t*.6, s*.6, 3)-.5)*.5-.35*np.exp(-(t/1.7)**2)
#==TERRAIN
exec(_FS['SHAPE'])
def _fz(m, z): CZ[m] = z[m] if np.ndim(z) else z
_nt = lambda C, N, T: ((CX-C[0])*N[0]+(CY-C[1])*N[1], (CX-C[0])*T[0]+(CY-C[1])*T[1])
FPOND = Polygon([(-798, -428), (-802, -428.2), (-811, -430), (-816, -432.4), (-816.2, -434.2), (-814, -434.6), (-810, -432.4), (-807.4, -431.6), (-807, -433), (-812, -438), (-813, -440.6), (-818, -440.9), (-821, -444.5), (-818, -447.2)]).buffer(.35).buffer(0); FHPOOL = Polygon([(-799.2, -418.6), (-803.2, -420.4), (-806.2, -419.2), (-805.4, -416), (-800.6, -414.8)])
FPATH = [LineString(q) for q in ([(-765.5, -443.6), (-771, -438), (-777, -430.4), (-782, -429.6), (-788.5, -427.6), (-794.5, -425), (-800, -423.9), (-806.3, -426), (-812, -428.9), (-817, -429.3), (-821.5, -432.4), (-823.3, -436.6), (-823.2, -441.5), (-823.6, -449), (-826.5, -453), (-830.5, -455)], [(-812, -428.9), (-811, -435), (-803.4, -443)])]
FSTEP = LineString([(-806.3, -426), (-807.4, -423), (-812, -422.4), (-817, -424.6), (-821.5, -424), (-827, -422), (-834, -424), (-841, -426.6), (-845.6, -427.6), (-847.4, -423), (-847.6, -418.6)]); FSHR = np.array([-847.8, -415.3])
_n, _t = _nt(FT_C, FT_N, FT_T); _g = shapely.contains_xy(box(-834, -457, -786, -416), CX, CY); _bd = shapely.distance(shapely.points(CX, CY), LineString([(-787, -426), (-803, -443), (-822, -465)])); _z0 = CZ.copy()
_m = _g&(_n > -5)&(_z0 < 37); CZ[_m] = np.clip(_z0[_m], 31.4, FGZ+np.maximum(0, np.abs(_t[_m])-10)*.6)
_m = _g&(_n > 4)&(CY < -441); CZ[_m] = FGZ-.05
_m = (_n <= -5)&(_n > -20)&(np.abs(_t+1) < 14); _top = FGZ+7.9-np.maximum(0, np.abs(_t+1)-7.2)*1.1-np.maximum(0, -_n-10)*.55; CZ[_m] = np.maximum(CZ[_m], _top[_m])
_m = (_n > -4.9)&(_n < 1.2)&(np.abs(_t+1) < 6.4); CZ[_m] = 31.05
_n2, _t2 = _nt(FH_C, FH_N, FH_T); _s = -_n2; _m = (_s > .4)&(_s < 20)&(np.abs(_t2) < 11); _p = profH(_s)-1.1-np.maximum(0, np.abs(_t2)-4)*(.55+.12*np.minimum(_s, 8)); CZ[_m] = np.maximum(CZ[_m], _p[_m])
CZ[shapely.contains_xy(FPOND.buffer(.9), CX, CY)] = 30.8; CZ[shapely.contains_xy(FHPOOL.buffer(.5), CX, CY)] = 31.0
_q = _samp(FSTEP, .5); _hc = RegularGridInterpolator((cy, cx), CZ, bounds_error=False, fill_value=None); FSZ = gaussian_filter1d(np.maximum.accumulate(_hc(_q[:, ::-1])), 5, mode="nearest"); FSZ[:9] = np.minimum(FSZ[:9], np.linspace(FGZ+.05, FSZ[9], 9)); FSZ = np.maximum.accumulate(FSZ); FSTEP_ = LineString(_q)
_pt = shapely.points(CX.ravel(), CY.ravel()); _d = shapely.distance(_pt, FSTEP_); _k = np.flatnonzero(_d < 4.2); _zz = np.interp(shapely.line_locate_point(FSTEP_, _pt[_k]), np.linspace(0, FSTEP_.length, len(FSZ)), FSZ); _c = CZ.ravel().copy(); _w = np.clip((_d[_k]-2.1)/2.1, 0, 1); _far = _d[_k] > .0; _c[_k] = (_zz-.16)*(1-_w)+_c[_k]*_w; CZ = _c.reshape(CZ.shape)
_m = np.hypot(CX-FSHR[0], CY-FSHR[1]) < 5.2; CZ[_m] = FSZ[-1]-.05; exec(_GS["TERRAIN"]); log("falls garden", "steps", round(float(FSZ[0]), 1), round(float(FSZ[-1]), 1))
# 匠海の店内の床より下に地面を下げる
_m = shapely.contains_xy(box(-292.5, -156, -279, -146.6), CX, CY); CZ[_m] = np.minimum(CZ[_m], 8.2)
#==MESH
def rk(p, z, r): FROCK.append([*v3(float(p[0]), float(p[1]), float(z)), round(float(r), 2)])
exec(_GS["MESH"])
FROCK, FGR, FFERN = [], [], []; _g1 = lambda q: float(fgz((float(q[1]), float(q[0])))) if FGA.contains(Point(q[0], q[1])) else float(ground(np.array([q[0]]), np.array([q[1]]))[0])
q = FGQ[FGQ[:, 0] > -794]; way(q[::2], fpathz(q[::2, 0], q[::2, 1]), 1.12, -1.12, 0, .0, False)      # 庭の外の敷石の下地
stairs(_samp(FSTEP, .5), FSZ+.05, 1.7); handrail(_samp(FSTEP, .5)[14:], FSZ[14:]+.05, .95)
for pg, zt, r0, st in ((FPOND, FPO, (.42, .85), .6), (FHPOOL, FPW, (.35, .8), .7)):
    r = pg.buffer(1.0 if pg is FPOND else .6).exterior
    for v in np.arange(0, r.length, st):
        p = np.array(r.interpolate(v+rs_.uniform(-.15, .15)).coords[0])+rs_.normal(0, .1, 2)
        if min(shapely.distance(Point(p), FPATH[1]), shapely.distance(Point(p), FPATH[0])) > 1.05 and not FOOT.contains(Point(p)): rk(p, zt+rs_.uniform(-.05, .12), rs_.uniform(*r0)); rs_.random() < .28 and FFERN.append([*v3(*(p+rs_.normal(0, .3, 2)), zt+.25), round(float(rs_.uniform(.5, 1.0)), 2)])
for t_ in np.arange(-8.6, 6.4, .55):      # 玉簾の池の縁と、滝つぼの平たい石
    n_ = 1.0+.35*np.sin(t_*1.7)-.04*(t_+1)**2; p = f2w(FT_C, FT_N, FT_T, n_, t_); rk(p, FPW+rs_.uniform(-.1, .1), rs_.uniform(.3, .7))
for _ in range(26): p = f2w(FT_C, FT_N, FT_T, rs_.uniform(-1.3, .6), rs_.uniform(-6, 4.4)); rk(p, FPW-rs_.uniform(.02, .3), rs_.uniform(.25, .75))
for _ in range(46):      # 左右の苔むした石とシダ
    sg = rs_.choice([-1, 1]); t_ = sg*rs_.uniform(6.2, 10)-1; n_ = rs_.uniform(-3.2, 2.0); p = f2w(FT_C, FT_N, FT_T, n_, t_); z_ = _g1(p); FPATH[0].distance(Point(p)) > 1.3 and rk(p, z_+.1, rs_.uniform(.35, 1.1)); FFERN.append([*v3(*(p+rs_.normal(0, .5, 2)), z_+.15), round(float(rs_.uniform(.6, 1.3)), 2)])
for _ in range(150):      # 飛烟の滝の石
    s_, t_ = rs_.uniform(-.4, 15), rs_.normal(0, 3.1); p = f2w(FH_C, FH_N, FH_T, -s_, t_); z_ = float(rockH(t_, s_)[1]); (abs(t_) > .9 or rs_.random() < .3) and rk(p, z_+.05, rs_.uniform(.3, .95)); abs(t_) > 3 and rs_.random() < .5 and FFERN.append([*v3(*p, z_+.3), round(float(rs_.uniform(.6, 1.2)), 2)])
_gp = Polygon([(-834, -452), (-822, -461), (-790, -428), (-798, -416.5), (-812, -424), (-820, -429)]); _no = unary_union([FPOND.buffer(1), FHPOOL.buffer(1), *[l.buffer(1.4) for l in FPATH], FOOT.buffer(.5), box(-831.5, -449.5, -824.3, -442.5)])
for _ in range(420):
    p = np.array([rs_.uniform(-834, -790), rs_.uniform(-461, -416)])
    if not _gp.contains(Point(p)) or _no.contains(Point(p)): continue
    e_ = _no.distance(Point(p)); k = rs_.random()
    if k < .45: HEDGE.append([p[0]*10, _g1(p)*10-5, -p[1]*10, rs_.uniform(9, 19), rs_.uniform(34, 90), int(rs_.integers(48, 72)), int(rs_.integers(80, 100)), 38])
    elif k < .75: FFERN.append([*v3(*p, _g1(p)), round(float(rs_.uniform(.5, 1.0)), 2)])
    elif e_ < 2.5: rk(p, _g1(p)+.05, rs_.uniform(.3, .85))
    else: FGR.append([*v3(*p, _g1(p)), round(float(rs_.uniform(.3, .6)), 2)])
for g_i in range(130):      # 岩棚に生えるシダと苔の株
    t_, v_ = rs_.uniform(-9.5, 7.5), rs_.uniform(.12, .74); n0, z0 = (float(k) for k in rockT(t_, v_)); n1, z1 = (float(k) for k in rockT(t_, v_+.02))
    if (n0-n1)/max(z1-z0, .01) > .45 and min(abs(t_-k) for k in (-5, -1.2, .8, 2.6, 4.2)) > .55: FFERN.append([*v3(*f2w(FT_C, FT_N, FT_T, n0+.02, t_), z1-.02), round(float(rs_.uniform(.4, .8)), 2)])
PR["fern"] = [[*f[:3], round(float(rs_.uniform(0, 6.28)), 2)] for f in FFERN]
FMAPLE = []
for n_, t_, h_ in ((-7.5, -4, 5.2), (-8.5, 3.5, 5.6), (-5.5, 8.2, 5.8), (-3.0, -10.5, 6.2), (3.5, 11, 5.2)): p = f2w(FT_C, FT_N, FT_T, n_, t_); FMAPLE.append([p[0]*10, _g1(p)*10, -p[1]*10, h_*10, 34+int(rs_.integers(0, 40)), 112, 140, 58])
for x, y, h_ in ((-795.5, -430.5, 4.2), (-819.5, -450, 4.8), (-832.5, -452.5, 5.4), (-811, -414, 5.5), (-791.5, -428.6, 3.8)): FMAPLE.append([x*10, _g1((x, y))*10, -y*10, h_*10, 34+int(rs_.integers(0, 40)), 112, 140, 58])
FCLEAR = unary_union([_gp, Polygon([f2w(FT_C, FT_N, FT_T, *q) for q in ((6, -11), (6, 9), (-9.5, 8), (-9.5, -10))]), Polygon([f2w(FH_C, FH_N, FH_T, *q) for q in ((2, -7), (2, 7), (-17, 5), (-17, -5))]), FSTEP.buffer(2.2), Point(FSHR).buffer(5.5)])
_lk = ~shapely.contains_xy(FCLEAR.buffer(1), lamps[:, 0], lamps[:, 1])&(np.hypot(lamps[:, 0]-FT_C[0]-6, lamps[:, 1]-FT_C[1]+4) > 9); lamps, lz = lamps[_lk], lz[_lk]      # 滝の前に街灯を立てない
# 滝の裏の山: 木がまばらで緑の丘に見えるので杉と広葉樹を足す
_T = [np.array([[e[0]/10, -e[2]/10] for e in FMAPLE])]; _have = np.column_stack([trees[:, 0]/10, -trees[:, 2]/10]); FHILL = []; _r2 = np.random.default_rng(31); _nb = unary_union([FOOT.buffer(2.5), FCLEAR.buffer(1), ROAD.buffer(2)]); _pts = [q for q in _have if -960 < q[0] < -700 and -480 < q[1] < -250]
for _ in range(5200):
    q = _r2.uniform((-930, -462), (-735, -285)); e = 2.
    if len(FHILL) > 620: break
    zz = surface(np.array([q[0], q[0]+e, q[0]]), np.array([q[1], q[1], q[1]+e])); sl = float(np.hypot(zz[1]-zz[0], zz[2]-zz[0])/e)
    if not (sl > .2 and zz[0] > 36) or min((np.hypot(*(np.array(_pts)-q).T)).min(), 99) < 4.2 or _nb.contains(Point(q)): continue
    c = _r2.random() < .62; h_ = _r2.uniform(11, 19) if c else _r2.uniform(7, 12); _pts.append(q); FHILL.append([q[0]*10, float(zz[0])*10-3, -q[1]*10, h_*10, _r2.uniform(5, 30) if c else _r2.uniform(36, 95), *((58, 84, 44) if c else (int(_r2.integers(84, 118)), int(_r2.integers(104, 124)), 50))])
log("falls hill trees", len(FHILL)); FMAPLE += FHILL
# 岩壁を歩いて抜けない当たり判定
for a_, b_ in zip(np.linspace(-15, 7, 12)[:-1], np.linspace(-15, 7, 12)[1:]): coll(f2w(FT_C, FT_N, FT_T, 1.0, a_), f2w(FT_C, FT_N, FT_T, 1.0, b_), FPW-1, FPW-1, 14)
for a_, b_ in ((-6.5, -3), (-3, 0), (0, 3), (3, 6.5)): coll(f2w(FH_C, FH_N, FH_T, .2, a_), f2w(FH_C, FH_N, FH_T, .2, b_), FPW-1, FPW-1, 14)
for x, y in ((-808.2, -427.9), (-815.4, -426.9), (-825.6, -450.2), (-797.6, -421.6), (-801.8, -442.0)): prop("toro", (x, y), _g1((x, y)), rs_.uniform(0, 6))
_k = np.array([.857, -.515]); FA = np.array([-828.2, -446.])
STATION.update(fl0=[float(FT_C[0]), FGZ, -float(FT_C[1]), 0, float(FT_C[0]), -float(FT_C[1])], ash=[float(FA[0]), _g1(FA)+.02, -float(FA[1]), along(np.array([.7071, .7071])), float(FA[0]), -float(FA[1])], shr=[float(FSHR[0]), float(FSZ[-1]), -float(FSHR[1]), 0, float(FSHR[0]), -float(FSHR[1])], tkm=[float(TKP[0]), TKZ, -float(TKP[1]), 0, float(TKP[0]+5), -float(TKP[1])])
sign("玉簾の滝", f2w(FT_C, FT_N, FT_T, 2.0, -7.6), _g1(f2w(FT_C, FT_N, FT_T, 2.0, -7.6))+1.15, FT_N, .95, .34, 8, .05); sign("飛烟の滝", f2w(FH_C, FH_N, FH_T, 1.2, 5.4), _g1(f2w(FH_C, FH_N, FH_T, 1.2, 5.4))+1.15, FH_N, .95, .34, 8, .05); sign("玉簾神社", (-808.6, -423.9), FGZ+1.5, np.array([.5, -.86]), 1.0, .34, 8, .05)
# 水(src/falls.js が描く): 池の面と、岩の面に沿って落ちる水の筋
_P, _U, _I, _S = [], [], [], []
def strand(C, N, T, tt, nn, zz, ww, k, bulge=.06):
    tt, nn, zz, ww = (np.asarray(q, float) for q in (tt, nn, zz, ww)); s = np.r_[0, np.cumsum(np.hypot(np.diff(nn), np.diff(zz)))]; b = len(_P)
    for i in range(len(tt)):
        for j, u in enumerate(np.linspace(-1, 1, 5)): p = f2w(C, N, T, nn[i]+bulge*(1-u*u), tt[i]+u*ww[i]/2); _P.append([round(float(q), 3) for q in v3(p[0], p[1], zz[i])]); _U.append([round((u+1)/2*float(ww[i]), 3), round(float(s[i]), 3), round((u+1)/2, 2), k])
    for i in range(len(tt)-1):
        for j in range(4): a = b+i*5+j; _I.extend([a, a+5, a+1, a+1, a+5, a+6])
for t0, t1, w0, w1, k in ((-4.4, -5.5, 1.0, 2.0, 1.), (-1.3, -1.1, .75, 1.35, 1.), (1.0, .55, .5, .9, .95), (2.35, 3.0, .5, .9, .95), (4.1, 4.3, .16, .32, .7), (-3.0, -3.15, .13, .3, .55), (-2.25, -2.3, .11, .26, .5), (.05, -.1, .1, .22, .5)):
    v = np.r_[np.linspace(.86, .7, 7), np.linspace(.68, .07, 34)]; f = np.clip((.7-v)/.63, 0, 1); tt = t0+(t1-t0)*f**1.2+.10*np.sin(f*9+t0); ww = w0+(w1-w0)*f; n0 = np.max([rockT(tt+o*ww, v)[0] for o in (-.45, -.2, 0, .2, .45)], 0); z = np.max([rockT(tt+o*ww, v)[1] for o in (-.4, 0, .4)], 0); n0[7:] = np.maximum.accumulate(n0[7:]); n0 = np.maximum(n0, gaussian_filter1d(n0, 1.2)); z[:7] += .07; strand(FT_C, FT_N, FT_T, tt, n0+.13, z, ww, k); rk(f2w(FT_C, FT_N, FT_T, float(n0[-1])+.15, float(tt[-1])+.5), FPW-.05, .4); _S.append([*v3(*f2w(FT_C, FT_N, FT_T, float(n0[-1])+.15, float(tt[-1])), FPW), round(float(ww[-1]), 2), k])
for t1, k in ((-2.0, .9), (-1.0, 1.), (.1, 1.), (1.0, .95), (2.1, .8)):
    s = np.linspace(17, -.3, 60); f = 1-s/17; tt = t1*(.25+.75*f)+.22*np.sin(s*1.3+t1*3); z = np.max([rockH(tt+o, s)[1] for o in (-.2, 0, .2)], 0)+.09; z = np.maximum.accumulate(z[::-1])[::-1]; strand(FH_C, FH_N, FH_T, tt, -s, z, .3+.45*f, k, .02); _S.append([*v3(*f2w(FH_C, FH_N, FH_T, .4, float(tt[-1])), FPW), .8, k])
_pool = lambda pg, z, k: dict(z=z, k=k, t=[[round(float(a), 2), round(-float(b), 2)] for tr in _tri(pg) for a, b in tr])
_tp = Polygon([f2w(FT_C, FT_N, FT_T, *q) for q in ((-3.2, -8), (-3.2, 5.5), (.2, 5.5), (1.25, 3), (1.35, -1), (1.3, -5), (.6, -8))])
json.dump(dict(p=np.array(_P).ravel().tolist(), u=np.array(_U).ravel().tolist(), i=_I, s=_S, pools=[_pool(_tp, FPW, 0), _pool(FHPOOL.buffer(.7), FPW, 0), _pool(FPOND.buffer(1.1).difference(FOOT.buffer(.05)), FPO, 1)], koi=[[round(float(p.x), 2), FPO, round(-float(p.y), 2)] for p in (Point(-816.5, -443.6), Point(-812.6, -441.6), Point(-805.4, -435), Point(-801.5, -430.6), Point(-813.6, -432.4))], duck=[[round(float(a), 2), FPW if c else FPO, round(-float(b), 2), r, w] for a, b, r, w, c in ((-803.6, -418.6, .6, 1, 1), (-802.4, -418.2, 2.2, 0, 1), (-808, -436.4, 1.2, 0, 0), (-809.3, -437.2, 1.6, 0, 0))]), open(ROOT/"public/falls.json", "w")); log("falls", len(_P), "rocks", len(FROCK), "ferns", len(FFERN))
