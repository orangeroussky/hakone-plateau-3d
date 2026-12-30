# 箱根湯本駅の中: 外壁を開け、歩ける床・当たり判定・案内板の文字を用意する (station.py / street.py から #== で分けて実行。見た目は parts_hall.py)
# 資料: Wikimedia Commons の改札口・ホームの写真, OSMの出入口・階段・店の位置。店内と寸法の細部は推定
#==DEF
HO = np.array([-23., -6.]); HU = np.array([.648, .762]); HU /= np.hypot(*HU); HV = np.array([-HU[1], HU[0]]); HF = 5.88; h2w = lambda u, v: HO+HU*u+HV*v; w2h = lambda p: ((np.asarray(p)[..., :2]-HO)@HU, (np.asarray(p)[..., :2]-HO)@HV)
#  外壁を抜く範囲 (u0,u1,v0,v1,z0,z1)
HOPEN = [(26.4, 33, -1.3, 1.2, HF-.12, HF+2.95), (19.6, 25.4, -1.3, 1.2, HF+.9, HF+2.9), (3, 17, -1.3, 1.2, HF+.5, HF+2.9), (38.5, 50.5, -1.3, 1.2, HF+.9, HF+2.9), (-14.6, -10.4, 3, 5.4, HF-.12, HF+2.6), (-28.7, -26.9, 6.05, 11.05, -.6, 4.15), (51.9, 63.5, 2.7, 17.4, -1, HF+4.3)]
_x2 = lambda a, b: a[0]*b[1]-a[1]*b[0]
def cut_tri(T, A, opens):
    """鉛直な三角形Tから開口を除く。A=頂点ごとの付随値(uvなど)を重心座標で補間"""
    out = [(T, A)]
    for u0, u1, v0, v1, z0, z1 in opens:
        nx = []
        for t, a in out:
            u, v = w2h(t); k = u if u.max()-u.min() > v.max()-v.min() else v; k0, k1 = (u0, u1) if k is u else (v0, v1); w_ = v if k is u else u; w0, w1 = (v0, v1) if k is u else (u0, u1)
            if w_.min() > w1 or w_.max() < w0 or k.min() > k1 or k.max() < k0 or t[:, 2].min() > z1 or t[:, 2].max() < z0: nx.append((t, a)); continue
            P = np.column_stack([k, t[:, 2]]); pg = Polygon(P)
            if pg.area < 1e-5: nx.append((t, a)); continue
            M = np.linalg.inv(np.column_stack([P, np.ones(3)]).T); sg = np.sign(_x2(P[1]-P[0], P[2]-P[0]))
            for g in shapely.get_parts(shapely.constrained_delaunay_triangles(pg.difference(box(k0, z0, k1, z1)))):
                q = np.array(g.exterior.coords)[:3]
                if Polygon(q).area < 1e-5: continue
                if np.sign(_x2(q[1]-q[0], q[2]-q[0])) != sg: q = q[::-1]
                b = (M@np.column_stack([q, np.ones(3)]).T).T; nx.append((b@t, [b@x for x in a]))
        out = nx
    return out
#==CUT
_n = 0; _ih = min((i for i in range(len(foot)) if foot[i].contains(Point(-20, 8))), key=lambda i: -foot[i].area)
for _j in range(len(walls)):
    if int(wuv3[_j].flat[0]*2048) != _ih: continue
    r_ = [c_ for k_ in range(len(walls[_j])) for c_ in cut_tri(np.asarray(walls[_j][k_], float), [np.asarray(q[_j][k_], float) for q in (wuv, wuv2, wuv3)], HOPEN)]; _n += len(r_)-len(walls[_j]); walls[_j] = np.array([q[0] for q in r_]).reshape(-1, 3, 3); wuv[_j], wuv2[_j], wuv3[_j] = (np.array([q[1][m] for q in r_]).reshape(-1, 3, 2) for m in range(3))
_k = [_j for _j in range(len(walls)) if len(walls[_j])]; walls, wuv, wuv2, wuv3 = ([a_[_j] for _j in _k] for a_ in (walls, wuv, wuv2, wuv3)); log("station openings", _ih, _n)
#  ホームの西の端と階段の下をつなぐ床
_wb = Polygon([h2w(*q) for q in ((51.3, 2.7), (51.3, 17.5), (60, 17.5), (60, 2.7))]); HCON = shapely.convex_hull(unary_union([LineString([h2w(51.3, 2.7), h2w(51.3, 17.2)]), _pl.intersection(Polygon([h2w(*q) for q in ((51.3, 2.7), (51.3, 17.5), (64.5, 17.5), (56, 2.7))]))])).difference(_pl).difference(unary_union([l.buffer(1.6) for l in ST_T.values()])).buffer(0); HCON = max(shapely.get_parts(HCON), key=lambda g: g.area); HPZ = float(st_z(5.))+1.02
log("platform link", round(HCON.area, 1)); json.dump(dict(o=HO.tolist(), u=HU.tolist(), f=HF, pz=HPZ, con=[[float(c) for c in w2h(np.array(q))] for q in np.array(HCON.exterior.coords)]), open(ROOT/"data/hall.json", "w"))
#==MESH
_L = lambda u, v, z: np.r_[h2w(u, v), HF+z]; HFL = []
def hq(u0, u1, v0, v1, z0, z1=None): z1 = z0 if z1 is None else z1; a, b, c, d = _L(u0, v0, z0), _L(u1, v0, z1), _L(u1, v1, z1), _L(u0, v1, z0); HFL.extend([[a, b, c], [a, c, d]])
HW0 = .42-HF; HP0 = HPZ-HF
hq(-.5, 43.7, .2, 16.4, 0); hq(43.7, 51.5, .2, 8.7, 0); hq(-16.3, -.3, 4.5, 12.3, 0); hq(26.3, 33.1, -1.8, .4, 0); hq(-14.7, -10.3, 2.2, 4.7, 0)
hq(-25.9, -16.2, 5.7, 11.5, HW0+.04, 0); hq(-29, -25.8, 5.4, 11.8, HW0+.04); hq(43.6, 51.4, 8.7, 15.4, 0, HP0); hq(51.3, 52.6, 2.8, 17, HP0)
for t in (_tri(HCON)+_tri(_pl)): HFL.append([np.r_[p, float(st_z(p[0]))+1.02+.01] for p in np.array(t)])
put("hfloor", np.array(HFL))
def hw(u0, v0, u1, v1, z=0, h=2.6): coll(h2w(u0, v0), h2w(u1, v1), HF+z, HF+z, h)
for q in ((-.3, .35, 26.4, .35), (33, .35, 51.4, .35), (-.3, 16.1, 51.4, 16.1), (-.3, .3, -.3, 4.7), (-.3, 12.1, -.3, 16.2), (51.35, .3, 51.35, 8.7), (43.6, 8.65, 51.4, 8.65), (43.6, 15.35, 51.4, 15.35), (43.65, 15.3, 43.65, 16.2),
          (-16.2, 4.7, -14.6, 4.7), (-10.4, 4.7, -.3, 4.7), (-16.2, 12.1, -.3, 12.1), (-16.2, 4.7, -16.2, 5.8), (-16.2, 11.4, -16.2, 12.1),
          (18, .3, 18, 6.6), (1, 6.6, 4.5, 6.6), (12, 6.6, 18, 6.6), (4.5, 6.6, 4.5, 5.2), (12, 6.6, 12, 5.2), (43.7, .3, 43.7, 3.2), (43.7, 5.4, 43.7, 8.6),
          (34, .3, 34, 2.2), (34, 5.2, 34, 10.6), (34, 14.6, 34, 16.2), (37.8, 14.1, 40.2, 14.1), (37.8, 14.1, 37.8, 16.2), (40.2, 14.1, 40.2, 16.2), (36, 2.6, 40.4, 2.6), (36, .3, 36, 2.6), (40.4, .3, 40.4, 2.6)): hw(*q)
for v in (*np.arange(4)+10.6, 14.6, 2.2, 3.2, 4.2, 5.2): hw(33.15, v, 34.85, v, 0, 1.5)
for u in (9, 19, 29, 39): [hw(u+a, 7.6+b, u+c, 7.6+d) for a, b, c, d in ((-.3, -.3, .3, -.3), (.3, -.3, .3, .3), (.3, .3, -.3, .3), (-.3, .3, -.3, -.3))]
for v in (5.75, 8.62, 11.45): coll(h2w(-27.7, v), h2w(-25.8, v), HF+HW0, HF+HW0, 2.4); coll(h2w(-25.8, v), h2w(-16.2, v), HF+HW0, HF, 2.4)
for v in (8.7, 12.35, 15.3): coll(h2w(43.7, v), h2w(51.4, v), HF, HF+HP0, 2.4)
for r in shapely.get_parts(unary_union([_pl, HCON.buffer(.06), Polygon([h2w(*q) for q in ((49, 8.7), (49, 15.3), (52.5, 15.3), (52.5, 8.7))])]).buffer(-.28, join_style="mitre")):      # ホームの縁から線路へ落ちない
    for c_ in [r.exterior, *r.interiors]:
        c_ = np.array(c_.coords)
        for a, b in zip(c_, c_[1:]):
            if not (abs(w2h(a)[0]-49) < .8 and abs(w2h(b)[0]-49) < .8): coll(a, b, float(st_z(a[0]))+1.1, float(st_z(b[0]))+1.1, 1.3)
#  文字(ふつうの書体。ロゴは入れない)
def hs(t, u, v, z, face, w, h, st): sign(t, h2w(u, v), HF+z, {"-u": -HU, "+u": HU, "-v": -HV, "+v": HV}[face], w, h, st, .0)
for f_, o in (("-u", -.09), ("+u", .09)):
    if f_ == "-u":
        hs("強羅・早雲山方面", 34+o, 12.9, 2.72, f_, 2.5, .3, 9); hs("4 3", 34+o, 10.9, 2.66, f_, .8, .5, 9); hs("普通 強羅ゆき", 34+o-.01, 12.6, 2.36, f_, 2.2, .24, 12); hs("小田原・新宿方面", 34+o, 4.6, 2.72, f_, 2.5, .3, 9); hs("2 1", 34+o, 2.6, 2.66, f_, .8, .5, 9); hs("特急 新宿ゆき", 34+o-.01, 4.3, 2.36, f_, 2.2, .24, 12)
    else: hs("出口  箱根湯本温泉", 34+o, 12.2, 2.6, f_, 3.2, .42, 9); hs("出口  バスのりば", 34+o, 3.6, 2.6, f_, 3.0, .42, 9)
for t, u, v, z, f_, w, h, st in (("きっぷ・ICカード  Tickets", 19.8, 15.828, 2.88, "-v", 3.4, .26, 14), ("駅の窓口  Station Office", 30.75, 15.815, 2.72, "-v", 3.4, .32, 14), ("観光案内", 2.75, 15.815, 2.77, "-v", 1.75, .36, 14), ("Tourist Information", 2.75, 15.815, 2.52, "-v", 1.7, .15, 14), ("特急券", 4.80, 15.815, 2.80, "-v", .75, .19, 14), ("ツアー・宿泊", 6.27, 15.815, 2.80, "-v", .95, .17, 14), ("フリーパス", 4.84, 15.815, 2.53, "-v", .82, .18, 14), ("両替", 6.05, 15.815, 2.53, "-v", .45, .19, 14), ("線路図", 25.35, 15.83, 2.9, "-v", .7, .17, 14), *[(t_, 17.9+.65*i_, 15.828, 2.40, "-v", .62, .15, 14) for i_, t_ in enumerate(("小田原", "箱根板橋", "風祭", "入生田", "箱根湯本", "塔ノ沢", "大平台", "宮ノ下", "小涌谷", "彫刻の森", "強羅"))], ("当駅", 20.5, 15.828, 2.70, "-v", .4, .15, 16), *[(t_, 17.94+1.22*i_, 15.790, 1.80, "-v", .42, .075, 15) for i_, t_ in enumerate(("きっぷ", "きっぷ", "きっぷ", "チャージ", "特急券", "特急券", "きっぷ"))], *[(str(i_+1), 17.9-.39+1.22*i_, 15.805, 1.735, "-v", .06, .06, 14) for i_ in range(7)], ("お知らせ", 14.9, 15.96, 2.62, "-v", 1.2, .24, 14), ("箱根の市", 8.2, 6.82, 2.86, "+v", 3.0, .5, 8), ("おみやげ", 15, 6.82, 2.86, "+v", 1.6, .4, 8), ("箱根カフェ", 43.44, 4.3, 2.86, "-u", 2.6, .46, 8), ("エレベーター", 39, 13.98, 2.5, "-v", 1.5, .26, 9), ("お手洗い", 41.9, 16.02, 2.5, "-v", 1.2, .3, 4), ("ホーム", 43.3, 12, 3.06, "-u", 1.8, .4, 4), ("小田原・新宿 1 2   強羅 3 4", 43.3, 12, 2.7, "-u", 3.6, .32, 4), ("改札口", 18, 9.6, 3.0, "-u", 1.6, .4, 4), ("駅前・商店街 出口", 25.6, 3.2, 3.0, "-u", 2.6, .36, 4), ("改札口・きっぷうりば", -15.5, 8.6, 2.5, "-u", 3.0, .36, 4), ("西口 出口", -1, 8.4, 2.5, "+u", 1.6, .36, 4), ("西口 出口", 17.9, 9.6, 3.0, "+u", 1.6, .4, 4), ("箱根湯本駅", 29.7, -.42, 3.3, "-v", 3.6, .6, 9), ("売店", 38.2, 2.72, 2.72, "+v", 1.2, .34, 3)): hs(t, u, v, z, f_, w, h, st)
STATION.update({k_: [float(HO[0]), HF, -float(HO[1]), along(HU), float(h2w(20, 8)[0]), -float(h2w(20, 8)[1])] for k_ in ("sh0", "sh1")})
#==END
def _hin(c): u, v = w2h(c); z = c[..., 2]; return np.any([(u > a+.02)&(u < b-.02)&(v > max(c0, -.75) if a > -1 else v > c0)&(v < d)&(z > e)&(z < f) for a, b, c0, d, e, f in HOPEN], 0)
for n_ in ("detail", "glass"):
    q_ = OUT[n_+"_p"].reshape(-1, 3, 3); c_ = q_.mean(1); u, v = w2h(c_); l_ = np.hypot(*(q_[..., :2].max(1)-q_[..., :2].min(1)).T); m_ = ~((u > 26.9)&(u < 32.5)&(v > -2.7)&(v < -.4)&(c_[:, 2] > HF+.0)&(c_[:, 2] < HF+1.4)&(l_ > .3))      # 正面入口の前の手すりを開ける
    if n_ == "detail": m_ &= ~_hin(c_)
    log("station opening clears", n_, int((~m_).sum()))
    for s_ in ("_p", "_uv", "_uv2", "_uv3"):
        if n_+s_ in OUT: q = OUT[n_+s_]; OUT[n_+s_] = q.reshape(len(m_), 3, -1)[m_].reshape(-1, q.shape[-1]) if q.ndim == 2 else q[m_]
