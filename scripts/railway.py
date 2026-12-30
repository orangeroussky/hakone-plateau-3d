# 国道1号の山側を通る線路: 地盤・石積みの擁壁・柵・架線柱・踏切 (build_geometry.py / street.py から #== で分けて実行)
# 資料: OSMの線路と踏切の位置, Mapillary(2018-01/2018-02/2026-05), Wikimedia Commons の三線軌条の写真。高さと細部は写真からの推定
#==TERRAIN
RML = shapely.ops.linemerge([LineString(byid[k][2]) for k in (235606888, 235600773)]); RML = RML if RML.coords[0][0] < RML.coords[-1][0] else LineString(RML.coords[::-1]); RML = shapely.ops.substring(RML, RML.project(Point(108, 74)), RML.project(Point(586, 75)))
rl_z = lambda x: np.interp(x, [30, 150, 200, 260, 313, 370, 470, 540, 588], [.3, -.9, -1.2, -1.4, -1.55, -1.75, -2.0, -1.75, -1.5])
RQ = np.array([RML.interpolate(v).coords[0] for v in np.arange(0, RML.length, 1.)]); _t = np.gradient(gaussian_filter1d(RQ, 3, axis=0, mode="nearest"), axis=0); _t /= np.hypot(*_t.T)[:, None]; RS = np.stack([_t[:, 1], -_t[:, 0]], 1)      # RS=道路(南)側の法線
_near = unary_union([LineString(byid[k][2]) for k in (252842318, 235917743) if k in byid]); _tr = unary_union([LineString(g) for _, t, g, _ in W if t.get("highway") == "trunk"])
RD_ = np.zeros(len(RQ)); RE_ = np.zeros(len(RQ))
for i_, (p, n_) in enumerate(zip(RQ, RS)):      # RD_=国道の中心まで RE_=国道の山側の縁まで(中心から)
    c_ = np.array(shapely.ops.nearest_points(_tr, Point(p))[0].coords[0]); u_ = (p-c_)/np.hypot(*(p-c_)); RD_[i_] = np.hypot(*(p-c_)); r_ = [g_ for g_ in shapely.get_parts(LineString([c_, p]).intersection(ROAD)) if g_.distance(Point(c_)) < .5]; RE_[i_] = r_[0].length if r_ else 3.6
from scipy.ndimage import median_filter as _mf
RE_ = np.clip(gaussian_filter1d(_mf(RE_, 21), 4), 3.4, 8.5); _x = RQ[:, 0]
RWO = np.maximum(2.35, RD_-np.maximum(6.2, RE_+2.3)); _mid = (_x > 446)&(_x < 531); RWO = np.where(_mid, 2.35, RWO); RWO = np.clip(gaussian_filter1d(RWO, 2.5, mode="nearest"), 2.35, 14); RWO[_x < 335] = 2.35
RTZ = rl_z(_x); RW = RQ+RS*RWO[:, None]; RWL = LineString(RW); RWN = np.gradient(RW, axis=0); RWN /= np.hypot(*RWN.T)[:, None]; RWN = np.stack([RWN[:, 1], -RWN[:, 0]], 1)
RWT = RTZ-np.maximum(0, RWO-3.2)*.20      # 擁壁の天端
_CZ1 = CZ.copy(); RWB = np.min([_at0(RW+RWN*o) for o in (.8, 1.8)], 0); RWB = gaussian_filter1d(RWB, 2, mode="nearest"); RWT = np.maximum(RWT, np.where(_x > 150, RWB+.35, RWT))
_P = np.column_stack([CX.ravel(), CY.ravel()]); _pt = shapely.points(_P); _k = np.flatnonzero((shapely.distance(_pt, RML) < 24)&(CX.ravel() > 112)&(CX.ravel() < 584)&~inw.ravel()); _pt = _pt[_k]
_s = np.clip(np.rint(shapely.line_locate_point(RML, _pt)).astype(int), 0, len(RQ)-1); _off = ((_P[_k]-RQ[_s])*RS[_s]).sum(1); _dw = RWO[_s]-_off      # _off: 線路から道路側へ(+) _dw: 擁壁から線路側へ(+)
_nat = CZ.ravel()[_k]; _lv = RTZ[_s]; _hi = _lv-np.maximum(0, _off-3.2)*.20; _z = _nat.copy()
_ft = RWB[_s]-.12
_m = (_off > -6.0)&(_dw >= 3.2); _z[_m] = _hi[_m]
_m = (_dw < 3.2)&(_dw > -.6); _z[_m] = np.minimum(_ft[_m], _hi[_m])
_m = _off <= -6.0; _z[_m] = np.clip(_nat[_m], _lv[_m]-(-_off[_m]-6)*.5, _lv[_m]+(-_off[_m]-5.2)*2.6)
_m = (_dw <= -.6)&(_dw > -5)&(_x[_s] > 440)&(_x[_s] < 540); _z[_m] = np.minimum(_nat[_m], RWT[_s][_m]-.3)
_ok = ~shapely.contains_xy(ROAD.buffer(.8), *_P[_k].T); _c = CZ.ravel().copy(); _c[_k[_ok]] = _z[_ok]; CZ = _c.reshape(CZ.shape)
RCROSS = [(361.4, 113.7), (549.8, 75.6)]      # 踏切(OSM)
log("railway", round(RML.length), "wall h", (RWT-RWB)[::40].round(1).tolist(), "off", RWO[::40].round(1).tolist())
#==TRACK
_all = [LineString(g) for i_, t, g, _ in W if t.get("railway") == "rail" and (not t.get("bridge") or i_ == 837381686) and not t.get("tunnel")]; rail = unary_union(_all).intersection(corebox)
def _swp(l, off, w, z0, z1, st=3.):
    """線路に沿う断面(上面と側面)"""
    q = np.array([l.interpolate(v).coords[0] for v in np.linspace(0, l.length, max(2, int(l.length/st)+1))]); t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]+1e-9; n = np.stack([-t[:, 1], t[:, 0]], 1); z = trk_z(q); a, b = q+n*(off-w/2), q+n*(off+w/2); A0, A1, B0, B1 = (np.column_stack([p, z+h]) for p, h in ((a, z0), (a, z1), (b, z0), (b, z1))); o = []
    for P_, Q_ in ((B1, A1), (A1, A0), (B0, B1)): o += [np.stack([P_[:-1], Q_[:-1], Q_[1:]], 1), np.stack([P_[:-1], Q_[1:], P_[1:]], 1)]
    return np.concatenate(o)
def trk_z(q):
    z = np.ravel(hcore(q[:, ::-1])); m = (q[:, 0] > 112)&(q[:, 0] < 586)&(shapely.distance(shapely.points(q), RML) < 7); z = np.where(m, rl_z(q[:, 0]), z); s_ = shapely.line_locate_point(GL, shapely.points(q)); return np.where((shapely.distance(shapely.points(q), GL) < 1.2)&(s_ > GS0-3)&(s_ < 171), gz_(s_), z)
_bed = [drape(rail.buffer(1.75).difference(WATER).difference(RML.buffer(4.4)).difference(shapely.ops.substring(GL, GS0-3, 170).buffer(2.3)), CZ, .10)]; exec(_GDS["TRACK"])
_o = np.linspace(-3.25, 1, 6); _pp = np.stack([np.column_stack([RQ+RS*(v if v < 1 else np.minimum(RWO, 2.75))[..., None] if np.ndim(v) else RQ+RS*v, RTZ+h]) for v, h in ((-3.3, .02), (-2.0, .05), (-1.55, .125), (1.55, .125), (2.0, .05))]+[np.column_stack([RQ+RS*np.minimum(RWO+.02, 2.9)[:, None], RTZ+.0])], 1)
_bed.append(np.concatenate([np.stack([_pp[:-1, j], _pp[1:, j], _pp[1:, j+1]], 1) for j in range(5)]+[np.stack([_pp[:-1, j], _pp[1:, j+1], _pp[:-1, j+1]], 1) for j in range(5)])); _b = np.concatenate(_bed); _nz = np.cross(_b[:, 1]-_b[:, 0], _b[:, 2]-_b[:, 0])[:, 2]; _b[_nz < 0] = _b[_nz < 0][:, ::-1]; put("rail_bed", _b)
_rt, SLP = [], []; _dual = shapely.LineString(shapely.ops.linemerge([LineString(byid[k][2]) for k in (235606888, 235603026)]).coords); _nar = unary_union([LineString(byid[k][2]) for k in (235600773, 235600772)])
for l0 in shapely.get_parts(shapely.ops.linemerge(_all).intersection(corebox) if len(_all) > 1 else _all[0]):
    for l_ in shapely.get_parts(l0.difference(WATER)):
        if l_.geom_type != "LineString" or l_.length < 3: continue
        m_ = l_.interpolate(.5, normalized=True); dual = _dual.distance(m_) < .3; nar = not dual and _nar.distance(m_) < .3
        for o_ in ((-.7175, .3495, .7175) if dual else (-.5335, .5335) if nar else (-.7175, .7175)): _rt += [_swp(l_, o_, .066, .255, .30), _swp(l_, o_, .022, .19, .26), _swp(l_, o_, .13, .165, .195)]
        v_ = np.arange(.3, l_.length-.1, .66); q_ = np.array([l_.interpolate(v).coords[0] for v in v_]); r_ = np.array([l_.interpolate(v+.15).coords[0] for v in v_])-q_; SLP += [(q, z, d) for q, z, d in zip(q_, trk_z(q_), r_)]
put("rail", np.concatenate(_rt))
# 擁壁と線路のあいだ・山側の擁壁の上を地面でふさぐ(格子3mの地形では段が出せないため)
_h9 = np.ravel(hcore((RQ-RS*9.8)[:, ::-1])); RNH = np.clip((_h9-RTZ)*.62, 0, 6.2); RNH = np.where((RNH < .7)|(np.abs(_x-361.4) < 4)|(np.abs(_x-549.8) < 4), 0, RNH); RNH = gaussian_filter1d(RNH, 2, mode="nearest"); RNH[RNH < .35] = 0
def _strip(P): P = np.stack(P, 1); t = np.concatenate([np.stack([P[:-1, j], P[1:, j], P[1:, j+1]], 1) for j in range(P.shape[1]-1)]+[np.stack([P[:-1, j], P[1:, j+1], P[:-1, j+1]], 1) for j in range(P.shape[1]-1)]); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])[:, 2]; t[n < 0] = t[n < 0][:, ::-1]; return t
_yo = [np.maximum(RWO*(1-k)+2.6*k, 2.3) for k in (0, .33, .66, 1)]; _cv = [_strip([np.column_stack([RQ+RS*o[:, None], RTZ-np.maximum(0, o-3.2)*.20+.03]) for o in _yo])]
_a = [-3.2-RNH*.12, -5.2+0*RNH, -7.5+0*RNH, -9.8+0*RNH]; _zt = RTZ+RNH; _cz = [_zt-.03]+[np.maximum(_zt+(_h9-_zt)*k, np.ravel(hcore((RQ+RS*o[:, None])[:, ::-1])))+.05 for k, o in ((.3, _a[1]), (.65, _a[2]), (1, _a[3]))]
_cv.append(_strip([np.column_stack([RQ+RS*o[:, None], z]) for o, z in zip(_a, _cz)])); _cv = np.concatenate(_cv); OUT["terrain_core_p"] = np.concatenate([OUT["terrain_core_p"], _cv.astype(np.float32)]); OUT["terrain_core_uv"] = np.concatenate([OUT["terrain_core_uv"], uvof(_cv, CORE).astype(np.float32)])
#==MESH
_s = np.r_[0, np.cumsum(np.hypot(*np.diff(RW, axis=0).T))]; _H = np.maximum(RWT-RWB, .3); _bat = _H*.14
_k0 = int(np.argmax((_x > 146)&(RWT-RWB > .3)))
_sl = slice(_k0, len(RW)); P_ = [np.column_stack([RW+RWN*o[:, None], z]) for o, z in ((0*_H-.22, RWT+.16), (0*_H+.05, RWT+.16), (0*_H+.05, RWT), (0*_H, RWT))]; quads(np.stack(P_, 1)[_sl], _s[_sl], [0, .27, .43, .48], 3, .48, True)
P_ = [np.column_stack([RW+RWN*o[:, None], z]) for o, z in ((0*_H, RWT), (_bat*.5, (RWT+RWB)/2), (_bat+.02, RWB-.5))]; quads(np.stack(P_, 1)[_sl], _s[_sl], np.stack([0*_H, _H*.5, _H+.5], 1)[_sl], 5, 2, True)
# 山側の擁壁(吹付けと石積み)
_g = RNH > 0; P_ = np.stack([np.column_stack([RQ-RS*o[:, None], z]) for o, z in ((3.2+0*RNH, RTZ-.3), (3.2+RNH*.12, RTZ+RNH), (3.5+RNH*.12, RTZ+RNH))], 1)
for a_, b_ in zip(*[np.flatnonzero(np.diff(np.r_[0, _g.astype(int), 0]) == v) for v in (1, -1)]):
    if b_-a_ > 2: quads(P_[a_:b_][:, ::-1], np.arange(b_-a_, dtype=float), np.stack([RNH*0, RNH*0+.3, RNH+.6], 1)[a_:b_], 5, 2, True); [coll(RQ[i]-RS[i]*3.3, RQ[i+3]-RS[i+3]*3.3, RTZ[i], RTZ[i+3], 2.) for i in range(a_, b_-3, 3)]
# 踏切へ上る石段(擁壁に沿う)と、天端の白い柵
def _wi(x): return int(np.abs(RW[:, 0]-x).argmin())
RST = []; _gap = np.zeros(len(RW), bool)
for (cx_, cy_), dx in zip(RCROSS, (17, 13)):
    i0, i1 = _wi(cx_), _wi(cx_+dx); i1 = min(i1, len(RW)-2); q = (RW+RWN*(_bat+.95)[:, None])[i0+1:i1+1]; zt_ = float(RWT[i0])+.1; zb = float(np.mean(np.ravel(surface(*q[-1:].T))))+.05; z = np.linspace(zt_, zb, len(q)); stairs(q, z, 1.6)
    for i in range(0, len(q)-2, 2): a_, b_ = q[i]+RWN[i0+1+i]*.74, q[i+2]+RWN[i0+3+i]*.74; L_ = np.hypot(*(b_-a_)); prop('wrail', (a_+b_)/2, (z[i]+z[i+2])/2, along(b_-a_), round(float(np.arctan2(z[i+2]-z[i], L_)), 3), round(float(np.hypot(L_, z[i+2]-z[i])/2), 3))
    for i in range(0, len(q)-3, 3): coll(q[i]+RWN[i0+1+i]*.8, q[i+3]+RWN[i0+4+i]*.8, z[i], z[i+3], 1.)
    c = np.array([cx_, cy_]); k = int(np.argmin(np.hypot(*(RQ-c).T))); n = RS[k]; e = RW[i0]+RWN[i0]*(_bat[i0]+1.75); o1 = float((e-c)@n); g_ = np.array([c+n*o for o in np.linspace(o1, -6.5, 14)]); g_[0] = e; lz = np.where(np.linspace(o1, -6.5, 14) > RWO[i0]-.3, zt_, 0); of = np.linspace(o1, -6.5, 14)
    gz = np.where(of > RWO[i0]-.4, zt_, np.where(np.abs(of) < 1.5, RTZ[k]+.285, np.maximum(RTZ[k]+.22, np.minimum(zt_, 9)*0+RTZ[k]+.22-np.maximum(0, of-3)*.18))); way(g_, gz, 1.05, -1.05, 3, .0, False); e2 = RW[i0]-RWN[i0]*.3; quads([[np.r_[e+_u*1.0*s_, zt_+.0], np.r_[e2+_u*1.15*s_, zt_+.03]] for _u in [np.array([-RWN[i0][1], RWN[i0][0]])] for s_ in (-1, 1)], [0, 2.2], [0, 2], 3, 2); _gap |= np.abs(_s-_s[i0]) < 1.25
    _t2 = np.array([-n[1], n[0]]); RST.append((c, n, float(RTZ[k])))
    for a_, b_ in ((-1.05, -.79), (-.64, -.42), (-.28, .28), (.42, .64), (.79, 1.05)): quads([[np.r_[c+n*a_+_t2*1.2*s_, RTZ[k]+.30], np.r_[c+n*b_+_t2*1.2*s_, RTZ[k]+.30]] for s_ in (-1, 1)], [0, 2.4], [0, b_-a_], 2, 5)      # 踏板
for i in range(_k0, len(RW)-2, 2):
    a_, b_ = RW[i]-RWN[i]*.08, RW[i+2]-RWN[i+2]*.08
    if _gap[i] or _gap[i+1] or _gap[i+2]: continue
    L_ = np.hypot(*(b_-a_)); z0_, z1_ = RWT[i]+.14, RWT[i+2]+.14; prop("wrail", (a_+b_)/2, (z0_+z1_)/2, along(b_-a_), round(float(np.arctan2(z1_-z0_, L_)), 3), round(float(L_/2), 3)); coll(a_, b_, RWT[i], RWT[i+2])
for i in range(_k0, len(RW)-3, 3): coll(RW[i]+RWN[i]*(_bat[i]+.1), RW[i+3]+RWN[i+3]*(_bat[i+3]+.1), RWB[i], RWB[i+3], max(1.4, float(min(_H[i], _H[i+3])))) if not (abs(_s[i]-_s[_wi(361.4)]) < 4 or abs(_s[i]-_s[_wi(549.8)]) < 4) else None
# 枕木・架線柱・電線・信号・リレー箱・警報機
for q, z, d in SLP:
    if q[0] > -330: prop("slp", q, z+.015, along(d)); 
RPO = []; _u = np.arange(14, len(RQ)-4, 32)
for j, k in enumerate(_u):
    if min(np.hypot(*(RQ[k]-np.array(c))) for c in RCROSS) < 4: k += 5
    q = RQ[k]-RS[k]*2.55; prop("rpole", q, RTZ[k], along(RS[k])); RPO.append((RQ[k], RS[k], RTZ[k]))
for (a, na, za), (b, nb, zb) in zip(RPO, RPO[1:]):
    for o, h in ((0, 5.35), (0, 5.95), (-2.3, 7.35), (-2.9, 7.35), (-2.6, 6.6)): WIRES.append([v3(*(a+na*o), za+h), v3(*(b+nb*o), zb+h)])
    for u in np.linspace(.15, .85, 5): p = a*(1-u)+b*u; WIRES.append([v3(*p, za+(zb-za)*u+5.32), v3(*p, za+(zb-za)*u+5.93)])
for c, n, z in RST:
    t2 = np.array([-n[1], n[0]])
    for sg in (1, -1): q = c+n*2.05*sg+t2*1.55*sg; prop("fumi", q, z+.05, along(-n*sg))
for x, o in ((178, -2.7), (186, -2.7), (232, 1.95), (300, -2.7), (372, 3.4), (430, 6.5)):
    k = int(np.abs(_x-x).argmin()); prop("relay", RQ[k]+RS[k]*o, RTZ[k]+.05, along(RS[k])+(np.pi if o < 0 else 0))
for x, o in ((205, -2.3), (338, 1.95)): k = int(np.abs(_x-x).argmin()); prop("signal", RQ[k]+RS[k]*o, RTZ[k]+.05, along(np.array([RS[k][1], -RS[k][0]])))
# 国道の山側: 低い刈り込みと、丸い植え込み
HEDGE = []
for i in range(_k0+4, len(RW)-4):
    f = RWN[i]*(_bat[i]); gap = RD_[i]-RWO[i]-_bat[i]-RE_[i]; q0 = RW[i]+f
    if gap < 1.2 or gap > 7 or 440 < _x[i] < 536 or any(-1.5 < _x[i]-c-0 < d for c, d in ((361.4, 18.5), (549.8, 14.5))): continue
    z = float(ground(*(q0+RWN[i]*.8))[0]); 
    if i % 2 == 0: q = q0+RWN[i]*(gap-.62); q2 = RW[i+2]+RWN[i+2]*(_bat[i+2]+gap-.62); h1, h2 = float(ground(*q)[0]), float(ground(*q2)[0]); prop("hedge", (q+q2)/2, (h1+h2)/2, along(q2-q), round(float(np.arctan2(h2-h1, 2)), 3), 1.0)
    if i % 3 == 0 and rs_.random() < .8: q = q0+RWN[i]*(.75+rs_.uniform(-.15, .25)); HEDGE.append([q[0]*10, z*10-5, -q[1]*10, rs_.uniform(14, 23), rs_.uniform(30, 90), int(rs_.integers(50, 74)), int(rs_.integers(80, 98)), 38])
