# 駅の西: 線路が道をまたぐ短い鉄橋(80‰の坂)・その前後の石積み・裏の坂道と大きな擁壁 (build_geometry.py / street.py から #== で分けて実行)
# 資料: OSM(橋 837381686, 道 194144746 / 23735288), 国土地理院DEMの元の標高, Mapillary(2025-11 / 2026-07 の車窓写真)。寸法は推定
#==TERRAIN
GL = shapely.ops.linemerge([LineString(byid[k][2]) for k in (235600775, 837381686, 837381685)]); GL = GL if GL.coords[0][1] > GL.coords[-1][1] else LineString(GL.coords[::-1])
GQ_ = np.array([GL.interpolate(v).coords[0] for v in np.arange(0, 200, 1.)]); _t = np.gradient(gaussian_filter1d(GQ_, 3, axis=0, mode="nearest"), axis=0); GT = _t/np.hypot(*_t.T)[:, None]; GN = np.stack([-GT[:, 1], GT[:, 0]], 1)      # GN: 進行方向(塔ノ沢)の左=南(駐車場・国道側)
GB = [float(GL.project(Point(p))) for p in (byid[837381686][2][0], byid[837381686][2][-1])]; GB = sorted(GB); GC = sum(GB)/2; G0, G1 = GC-4.6, GC+4.6      # 橋の範囲
_hR = RegularGridInterpolator((cy, cx), CZR, bounds_error=False, fill_value=None); _hN = RegularGridInterpolator((cy, cx), CZ.copy(), bounds_error=False, fill_value=None); _raw = lambda q: _hR(np.asarray(q)[..., ::-1]); _now = lambda q: _hN(np.asarray(q)[..., ::-1])
_s = _sG = np.arange(200.); _z0 = gaussian_filter1d(_now(GQ_), 4, mode="nearest"); GS0 = GC-42; _b = 1.3; _z0 = np.where(_s < GC, np.minimum(_z0, _b), _z0); GZ_ = np.where(_s < GS0, _z0, _b+.08*(_s-GS0)); GZ_ = gaussian_filter1d(GZ_, 2.5, mode="nearest"); _k = np.clip((_s-(GC+42))/35, 0, 1); GZ_ = GZ_*(1-_k)+np.minimum(GZ_, _z0+0)*_k
gz_ = lambda s: np.interp(s, _sG, GZ_)
# 裏の坂道: 元の標高の縦断(登る一方にならす)
UL = LineString(byid[194144746][2]); UQ = np.array([UL.interpolate(v).coords[0] for v in np.arange(0, UL.length, 1.)]); UQ = gaussian_filter1d(UQ, 2, axis=0, mode="nearest"); _t = np.gradient(UQ, axis=0); _t /= np.hypot(*_t.T)[:, None]; UN = np.stack([-_t[:, 1], _t[:, 0]], 1)      # UN: 山側
_u = np.arange(len(UQ)); UZ = np.maximum.accumulate(gaussian_filter1d(np.minimum(_raw(UQ), _raw(UQ-UN*1.5)+.6), 5, mode="nearest")); UZ = gaussian_filter1d(UZ, 2, mode="nearest"); _VL = LineString(byid[23735288][2]); _vq = np.array([_VL.interpolate(v).coords[0] for v in np.arange(0, 60, 1.)]); _vz = gaussian_filter1d(_raw(_vq), 3, mode="nearest"); _k = np.clip((_u-3)/9, 0, 1); UZ = UZ*_k+(1-_k)*(_vz[int(_VL.project(Point(UQ[0])))]-.01); _k = np.clip((_u-(len(UQ)-22))/20, 0, 1); UZ = UZ*(1-_k)+_now(UQ)*_k; UE = len(UQ)-3
UWL, UWR = 2.7, 2.4      # 道の半幅 山側 / 線路側
UC = LineString(UQ[3:UE]).buffer(3.1, cap_style="flat")
_P = np.column_stack([CX.ravel(), CY.ravel()]); _pt = shapely.points(_P); _dg = shapely.distance(_pt, GL); _sg = shapely.line_locate_point(GL, _pt); _dk = shapely.distance(_pt, LineString(UQ)); _k = np.flatnonzero((_dg < 26)&(_sg < 190)&(_sg > GS0-6)|(_dk < 22)); _c = CZ.ravel().copy(); _r = CZR.ravel()
_ig = np.clip(np.rint(_sg[_k]).astype(int), 0, 199); _og = ((_P[_k]-GQ_[_ig])*GN[_ig]).sum(1); _iu = np.clip(np.rint(shapely.line_locate_point(LineString(UQ), _pt[_k])).astype(int), 0, len(UQ)-1); _ou = ((_P[_k]-UQ[_iu])*UN[_iu]).sum(1); _on = _dk[_k] < np.abs(_ou)+1.5
_z = _c[_k]; _road = shapely.contains_xy(ROAD.difference(UC).buffer(1.6), *_P[_k].T); _ing = (_sg[_k] > GS0-2)&(_sg[_k] < 190); _zg = gz_(_sg[_k]); _dgk = _dg[_k]; _zu = UZ[_iu]
_side = _on&(_ou < -UWR)&(_dgk < 14); _z = np.where(_side, np.minimum(_z, np.minimum(_zg+np.maximum(0, _dgk-2.6)*.12, _zu-.12)), _z)      # 線路と坂道のあいだ
_m = _on&(_ou >= -UWR)&(_ou < .8)&(_iu > 5)&(_iu < UE); _z = np.where(_m, np.minimum(_zu-.5, np.where(_dgk < 14, _zg, _now(UQ[_iu]-UN[_iu]*5.2))), _z)
_m = _on&(_ou >= .8)&(_ou < 5.9)&(_iu > 5)&(_iu < UE); _z = np.where(_m, _zu-.5, _z)
_m = _on&(_ou >= 5.9)&(_ou < 21)&(_iu < UE-15)&~_road; _z = np.where(_m, np.maximum(_r[_k], _zu-.3), _z)
_lowS = np.minimum(gaussian_filter1d(_raw(GQ_+GN*9.5), 4, mode="nearest"), GZ_-.35); _lowN = np.minimum(gaussian_filter1d(np.minimum(_raw(GQ_-GN*8), _raw(GQ_-GN*11)), 4, mode="nearest"), GZ_-.35)      # 石積みの前は駐車場・道の高さ(斜面にしない)
_wz = _ing&(_sg[_k] < GC+19); _m = _wz&(_og > -1.2)&(_dgk < 9.5); _z = np.where(_m, np.minimum(_z, _lowS[_ig]), _z)
_m = _wz&(_og <= -1.2)&(_dgk < 9)&(_sg[_k] > GC-10)&~(_on&(_iu > 5)&(_ou > -UWR-1)); _z = np.where(_m, np.minimum(_z, np.maximum(_lowN[_ig], 1.2)), _z)
_m = _ing&(np.abs(_sg[_k]-GC) < 7.6)&(_dgk < 7)&(_iu < 14); _z = np.where(_m, np.minimum(_z, 1.25), _z)      # 橋の下と前後
_m = _ing&(_sg[_k] >= GC+19)&~_road; _z = np.where(_m&(_dgk < 3.7), _zg-.12, np.where(_m&(_dgk < 15), np.clip(_r[_k], _zg-(_dgk-3.7)*.75, _zg+(_dgk-3.7)*2.0), _z))
_dv = shapely.distance(_pt[_k], LineString(_vq)); _iv = np.clip(np.rint(shapely.line_locate_point(LineString(_vq), _pt[_k])).astype(int), 0, 59); _kv = np.clip((56-_iv)/14, 0, 1)*np.clip(_iv/4, 0, 1)      # 橋の下をくぐる道も元の標高の縦断に戻す
_m = (_dv < 6.5)&~(_on&(np.abs(_ou) < 6)&(_iu > 5)); _z = np.where(_m, _vz[_iv]*_kv+_z*(1-_kv), _z)
_dv2 = np.where(_iv > 18, 1, 0)*(((_P[_k]-_vq[_iv])*np.stack([np.zeros(len(_k)), np.ones(len(_k))], 1)).sum(1)); _m = (_iv > 18)&(_iv < 58)&(_dv2 > 0)&(_dv < 7.2)&~(_on&(_iu > 5)&(_ou < 6)); _z = np.where(_m, np.minimum(_z, _vz[_iv]-.1), _z)
_c[_k] = _z; CZ = _c.reshape(CZ.shape); log("guard bridge", round(G0, 1), round(G1, 1), "rail z", GZ_[[int(GS0), int(GC), int(GC)+40]].round(2).tolist(), "back road z", UZ[::14].round(1).tolist())
#==ROAD
# 川沿いの土手の上の細い道: 路面の真ん中を拾い、草にのまれかけた古い舗装に替える(幅は空中写真)
_l = LineString(byid[130423605][2]); RVQ = []
for v in np.arange(118, 396, 1.):
    p = np.array(_l.interpolate(v).coords[0]); t = np.array(_l.interpolate(v+1).coords[0])-np.array(_l.interpolate(v-1).coords[0]); t /= np.hypot(*t); n = np.array([-t[1], t[0]]); r = [g_ for g_ in shapely.get_parts(LineString([p-n*4, p+n*4]).intersection(ROAD)) if g_.geom_type == "LineString" and 1 < g_.length < 4.5]
    RVQ.append(np.array(min(r, key=lambda g_: g_.distance(Point(p))).interpolate(.5, normalized=True).coords[0]) if r else np.full(2, np.nan))
RVQ = np.array(RVQ); _k = ~np.isnan(RVQ[:, 0]); RVQ = np.column_stack([gaussian_filter1d(np.interp(np.arange(len(RVQ)), np.flatnonzero(_k), RVQ[_k, j]), 4, mode="nearest") for j in (0, 1)]); log("river path", len(RVQ), int(_k.sum()))
ROADG = ROADG.difference(LineString(RVQ[2:-2]).buffer(2.3, cap_style="flat").difference(unary_union([LineString(g).buffer(3) for _, t, g, _ in W if t.get("highway") in ("residential", "service", "unclassified")])))
ROADG = ROADG.union(ROAD.intersection(LineString([GL.interpolate(G0-3), GL.interpolate(G1+3)]).buffer(4))).difference(UC)
ROADG = ROADG.difference(LineString(UQ[8:UE-6]).buffer(8.5, cap_style="flat").difference(LineString(_vq).buffer(3.6)))
def ustrip(o0, o1, dz=0., n=5): P = np.stack([np.column_stack([UQ+UN*o, UZ+dz-.02*np.abs(o)]) for o in np.linspace(o0, o1, n)], 1)[2:UE+1]; P[0, :, 2] -= .22; P[1, :, 2] -= .05; t = np.concatenate([np.stack([P[:-1, j], P[1:, j], P[1:, j+1]], 1) for j in range(n-1)]+[np.stack([P[:-1, j], P[1:, j+1], P[:-1, j+1]], 1) for j in range(n-1)]); c = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])[:, 2]; t[c < 0] = t[c < 0][:, ::-1]; return t
#==GROUND
_gd0 = ground
def ground(x, y):      # 坂道の上は坂道の高さを返す
    z = np.array(_gd0(x, y)); x_, y_ = np.ravel(x), np.ravel(y); m = shapely.contains_xy(UC, x_, y_)
    if m.any(): z[m] = UZ[np.clip(np.rint(shapely.line_locate_point(LineString(UQ), shapely.points(x_[m], y_[m]))).astype(int), 0, len(UQ)-1)]
    return z
#==TRACK
_i = np.arange(int(GS0)-4, 172); _P = np.stack([np.column_stack([GQ_[_i]+GN[_i]*o, GZ_[_i]+h]) for o, h in ((-2.25, .02), (-1.5, .125), (1.5, .125), (2.25, .02))], 1)
for a_, b_ in ((0, int(np.floor(G0))-_i[0]+1), (int(np.ceil(G1))-_i[0], len(_i))): _bed.append(np.concatenate([np.stack([_P[a_:b_-1, j], _P[a_+1:b_, j], _P[a_+1:b_, j+1]], 1) for j in range(3)]+[np.stack([_P[a_:b_-1, j], _P[a_+1:b_, j+1], _P[a_:b_-1, j+1]], 1) for j in range(3)]))
#==MESH
def gwall(off, s0, s1, sgn, lo=.35):
    """線路の盛土を支える石積み。off:線路からの距離 sgn:南+ / 北-"""
    i = np.arange(s0, s1); a = GQ_[i]+GN[i]*off*sgn; zt = GZ_[i]+.02; zb = np.minimum(np.ravel(hcore((a+GN[i]*sgn*.5)[:, ::-1])), np.ravel(ground(*(a+GN[i]*sgn*1.2).T))); H = zt-zb; k = np.maximum(H, .0)
    if (H > lo).sum() < 3: return
    for u, v in zip(*[np.flatnonzero(np.diff(np.r_[0, (H > lo).astype(int), 0]) == q) for q in (1, -1)]):
        if v-u < 3: continue
        s = slice(u, v); n = GN[i]*sgn; b = H*.10
        quads(np.stack([np.column_stack([a+n*o[:, None], z]) for o, z in ((0*H-.35, zt+.1), (0*H+.06, zt+.1), (0*H+.06, zt-.12), (0*H, zt-.12))], 1)[s], i[s]*1., [0, .4, .62, .7], 3, .7, True)
        quads(np.stack([np.column_stack([a+n*o[:, None], z]) for o, z in ((0*H, zt-.12), (b*.5, (zt+zb)/2), (b, zb-.6))], 1)[s], i[s]*1., np.stack([0*H, H*.5, H+.5], 1)[s], 4, 2, True)
        for j in range(u, v-2, 2): coll(a[j]+n[j]*.1, a[j+2]+n[j+2]*.1, zb[j], zb[j+2], float(max(1.3, H[j]+.4)))
        for j in range(u, v-2, 2):
            p, q = a[j]-n[j]*.15, a[j+2]-n[j+2]*.15; L_ = np.hypot(*(q-p)); prop("wrail", (p+q)/2, (zt[j]+zt[j+2])/2+.1, along(q-p), round(float(np.arctan2(zt[j+2]-zt[j], L_)), 3), round(float(L_/2), 3))
gwall(2.3, int(GS0)+2, int(np.floor(G0))+1, 1); gwall(2.3, int(GS0)+2, int(np.floor(G0))+1, -1); gwall(2.3, int(np.ceil(G1)), int(GC)+22, 1); gwall(2.3, int(np.ceil(G1)), int(GC)+22, -1)
# 橋台(コンクリート)
for s_, sg in ((G0, -1), (G1, 1)):
    p = np.array([np.interp(s_, _sG, GQ_[:, k]) for k in (0, 1)]); j = int(round(s_)); t, n = GT[j], GN[j]; z = float(gz_(s_)); zb = .6; W_ = 2.55
    A = [p+n*o for o in (-W_, W_)]; B = [q+t*sg*1.6 for q in A]
    for a, b in ((A[0], A[1]), (B[0], A[0]), (A[1], B[1])): quads([[np.r_[q, zt] for zt in (z-.72, (z+zb)/2, zb)] for q in (a, b)], [0, float(np.hypot(*(b-a)))], [0, (z-zb)/2, z-zb], 7, 2, True); coll(a, b, zb, zb, 2.6)
    quads([[np.r_[q, z-.72], np.r_[q+t*sg*.55, z-.72]] for q in A], [0, 5.1], [0, .55], 3, .6, True); quads([[np.r_[q+t*sg*.55, z+.05], np.r_[q+t*sg*.55, z-.75]] for q in A], [0, 5.1], [0, .8], 3, .8, True)      # 桁座と胸壁
_c = GQ_[int(round(GC))]; _m = np.array([np.interp(GC, _sG, GQ_[:, k]) for k in (0, 1)]); _d = np.array([np.interp(G1, _sG, GQ_[:, k])-np.interp(G0, _sG, GQ_[:, k]) for k in (0, 1)]); PR.setdefault("ggird", []).append([*v3(*_m, float(gz_(GC))), round(float(along(_d)), 3), .080, 1.])
# 坂道: 線路側の擁壁とガードレール
_zb = np.ravel(hcore((UQ-UN*(UWR+1.3))[:, ::-1])); _H = UZ-_zb; _i = np.arange(4, UE); _ft = shapely.distance(shapely.points(UQ-UN*UWR), FOOT) > .5
for u, v in zip(*[np.flatnonzero(np.diff(np.r_[0, ((_H > .35)&_ft)[_i].astype(int), 0]) == q)+4 for q in (1, -1)]):
    if v-u < 4: continue
    s = slice(u, v); a = UQ-UN*(UWR+.0); h = _H
    quads(np.stack([np.column_stack([a-UN*o, z]) for o, z in ((-.30, UZ+.16), (.05, UZ+.16), (.05, UZ-.1))], 1)[s], np.arange(len(UQ))[s]*1., [0, .35, .6], 3, .6, True); quads(np.stack([np.column_stack([a-UN*(h*k)[:, None], z]) for k, z in ((0, UZ-.1), (.04, (UZ+_zb)/2), (.08, _zb-.6))], 1)[s], np.arange(len(UQ))[s]*1., np.stack([0*h, h*.5, h+.5], 1)[s], 7, 2, True)
    for j in range(u, v-2, 2): p, q = a[j]+UN[j]*.12, a[j+2]+UN[j+2]*.12; L_ = np.hypot(*(q-p)); prop("bfence", p*.5+q*.5, (UZ[j]+UZ[j+2])/2+.14, along(q-p), round(float(np.arctan2(UZ[j+2]-UZ[j], L_)), 3), round(float(L_/2), 3)); coll(p, q, UZ[j], UZ[j+2])
# 山側の高い擁壁(黒ずんだコンクリート): 坂道の奥から分かれ道をへて、コンクリートの急坂の山側へ
_VL = LineString(byid[23735288][2]); _V = np.array([_VL.interpolate(v).coords[0] for v in np.arange(_VL.project(Point(-83, -39)), _VL.project(Point(-122, -44)), 1.)]); _tv = np.gradient(gaussian_filter1d(_V, 2, axis=0, mode="nearest"), axis=0); _tv /= np.hypot(*_tv.T)[:, None]; _nv = np.stack([-_tv[:, 1], _tv[:, 0]], 1); _nv *= np.where(_nv[:, 1] > 0, 1, -1)[:, None]
_wr = np.array([max([0]+[g_.length for g_ in shapely.get_parts(LineString([p, p+n*7]).intersection(ROAD)) if g_.distance(Point(p)) < .4]) for p, n in zip(_V, _nv)]); _wr = np.clip(gaussian_filter1d(_wr, 4, mode="nearest"), 2.2, 5)
MW = np.vstack([(UQ+UN*(UWL+.25))[2:96][::-1], (_V+_nv*(_wr+.3)[:, None])[3:]]); MZ = np.r_[UZ[2:96][::-1], np.ravel(_gd0(*_V.T))[3:]]; _ok = np.r_[True, np.cumsum(np.hypot(*np.diff(MW, axis=0).T)) > 0]; _sm = np.r_[0, np.cumsum(np.hypot(*np.diff(MW, axis=0).T))]; _ss = np.arange(0, _sm[-1], 1.); MW = np.column_stack([np.interp(_ss, _sm, gaussian_filter1d(MW[:, k], 2.5, mode="nearest")) for k in (0, 1)]); MZ = gaussian_filter1d(np.interp(_ss, _sm, MZ), 1.5, mode="nearest")
_t = np.gradient(MW, axis=0); _t /= np.hypot(*_t.T)[:, None]+1e-9; MN = np.stack([_t[:, 1], -_t[:, 0]], 1); _nat = lambda o: np.maximum(np.ravel(_hR((MW+MN*o)[:, ::-1])), np.ravel(hcore((MW+MN*o)[:, ::-1]))); MH = np.clip(np.minimum(_nat(4.5), _nat(7.))-MZ, 0, 7.4); MH = np.where(shapely.distance(shapely.points(MW), FOOT) < .02, 0, MH); MH = gaussian_filter1d(MH, 2.5, mode="nearest"); MH[MH < .8] = 0
for u, v in zip(*[np.flatnonzero(np.diff(np.r_[0, (MH > 0).astype(int), 0]) == q) for q in (1, -1)]):
    if v-u < 5: continue
    s = slice(u, v); h = MH; zt = MZ+h; b = h*.09
    quads(np.stack([np.column_stack([MW+MN*o[:, None], z]) for o, z in ((0*h, MZ-.5), (b*.5, MZ+h*.5), (b, zt))], 1)[s], _ss[s], np.stack([h+.5, h*.5, 0*h], 1)[s], 7, 2, True); quads(np.stack([np.column_stack([MW+MN*(b+o)[:, None], z]) for o, z in ((-.04, zt-.02), (-.04, zt+.12), (.36, zt+.12))], 1)[s], _ss[s], [0, .15, .5], 3, .5, True)
    cv = _strip([np.column_stack([MW+MN*(b+o)[:, None], z]) for o, z in ((.3, zt+.03), (2., zt+(np.maximum(_nat(3.2), zt-.6)-zt)*.5+.05), (4., np.maximum(_nat(4.), zt-1)+.06), (7., _nat(7.)+.05), (9.5, _nat(9.5)-.25))])
    _sv = np.arange(len(MW)-1); _kv = np.isin(np.arange(len(cv)) % (len(MW)-1), _sv[(_sv >= u)&(_sv < v-1)]); cv = cv[_kv]; OUT["terrain_core_p"] = np.concatenate([OUT["terrain_core_p"], cv.astype(np.float32)]); OUT["terrain_core_uv"] = np.concatenate([OUT["terrain_core_uv"], uvof(cv, CORE).astype(np.float32)])
    for j in range(u, v-2, 2):
        coll(MW[j], MW[j+2], MZ[j], MZ[j+2], 2.2); p, q = MW[j]+MN[j]*(b[j]+.2), MW[j+2]+MN[j+2]*(b[j+2]+.2); L_ = np.hypot(*(q-p))
        if h[j] > 1.6 and h[j+2] > 1.6: prop("wrail", (p+q)/2, (zt[j]+zt[j+2])/2+.1, along(q-p), round(float(np.arctan2(zt[j+2]-zt[j], L_)), 3), round(float(L_/2), 3))
# 急坂の丸い滑り止め(車窓写真で確認)
_i = np.arange(6, len(_V)-1); _zv = np.ravel(_gd0(*_V.T)); quads(np.stack([np.column_stack([_V+_nv*o, np.maximum(_zv, np.ravel(_gd0(*(_V+_nv*o).T)))+.075]) for o in (-1.9, -.6, .7, 2.0)], 1)[_i], _i*1., [0, 1.3, 2.6, 3.9], 8, 3.9)
# 分かれ道の案内板(無地に近い板) と 警戒標識
_j = int(np.argmin(np.hypot(*(MW-np.array([-80.5, -33.5])).T))); PR.setdefault("gsign", []).append([*v3(*(MW[_j]-MN[_j]*.12), float(MZ[_j])), round(float(face_(-MN[_j])), 3)])
log("guard", "back wall", MH[::12].round(1).tolist(), "track side", _H[::14].round(1).tolist())
#==RIVER
shapely.prepare(FOOT); _t, _n = nrm(RVQ); _z = np.max([_at(CZ, RVQ+_n*o) for o in np.linspace(-1.2, 1.2, 9)], 0); _z = gaussian_filter1d(np.max([_z, np.roll(_z, 1), np.roll(_z, -1)], 0), 1.2, mode="nearest")+.02; way(RVQ, _z, 1.2, -1.2, 6); _wd = np.array([WATER.distance(Point(p+k*3))-WATER.distance(Point(p-k*3)) for p, k in zip(RVQ, _n)]); _n = _n*np.where(np.median(_wd) < 0, 1, -1); _bf = shapely.distance(shapely.points(RVQ), FOOT)      # _n: 川側
for i in range(0, len(RVQ)-1):
    for o, pr in ((1.55, .4), (2.0, .4), (2.7, .4), (3.6, .35), (-1.75, .35), (-2.2, .3)):
        if rs_.random() < pr:
            p = RVQ[i]+_n[i]*(o+rs_.uniform(-.2, .2))+_t[i]*rs_.uniform(-.5, .5)
            if FOOT.distance(Point(p)) > .3: BGRASS.append([*v3(*p, float(ground(*p)[0])-.02), round(float(rs_.uniform(.3, .55+.12*min(3, abs(o)-1))), 2)])
    if rs_.random() < .10: p = RVQ[i]+_n[i]*rs_.uniform(3.6, 5.2); PR["reed"].append([*v3(*p, float(ground(*p)[0])-.08), round(float(rs_.uniform(0, 6.2)), 2)])
# 建物の側: 古いU字溝のふた
_o = 1.52; _k = (_bf < 7)&(_bf > 1.9)&(np.abs(np.ravel(_at(CZ, RVQ-_n*(_o+.3)))-np.ravel(_at(CZ, RVQ-_n*(_o-.3)))) < .22)&(np.ravel(_at(CZ, RVQ-_n*_o)) > _z-.3)
for u, v in zip(*[np.flatnonzero(np.diff(np.r_[0, _k.astype(int), 0]) == q) for q in (1, -1)]):
    if v-u < 6: continue
    s = slice(u, v); g_ = [np.ravel(_at(CZ, RVQ-_n*o)) for o in (_o-.2, _o+.2)]; h = np.maximum(np.maximum(*g_), _z-.05)+.05
    quads(np.stack([np.column_stack([RVQ-_n*o, h+d]) for o, d in ((_o-.21, -.2), (_o-.2, 0), (_o+.2, 0), (_o+.21, -.2))], 1)[s], np.arange(len(RVQ))[s]*3.4, [0, .1, .5, .6], 3, .6, True)
