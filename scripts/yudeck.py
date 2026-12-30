# 駅前の歩道橋(湯悠デッキ)と、道路から2階へ上がる階段・エレベーター塔。平面はOSMの線、姿は Mapillary(2026-02-23, 2026-05-09)。形は parts_yudeck.py
# 段数・踊り場の高さ・手すりの細部は推定
#==DECK
YWO = np.array([-74.1, -55.5]); YWD = np.array([.69, .724]); YWD /= np.hypot(*YWD); YWN = np.array([-YWD[1], YWD[0]]); yw = lambda x, y: YWO+YWD*x+YWN*y      # 西の階段の座標
_kq = lambda x, y: np.array([-64.36, -73.28])+np.array([.7203, .6937])*x+np.array([-.6937, .7203])*y
YM = max(YDL, key=lambda l: l.length); YZ = lambda p: 5.78+.43*YM.project(Point(p[0], p[1]))/YM.length
_box = lambda f, x0, x1, y0, y1: Polygon([f(x0, y0), f(x1, y0), f(x1, y1), f(x0, y1)])
_hb = lambda u0, u1, v0, v1: Polygon([h2w(*q) for q in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
_ext = lambda l, a, b: LineString([np.array(l.coords[0])+(np.array(l.coords[0])-np.array(l.coords[1]))/np.hypot(*(np.array(l.coords[0])-np.array(l.coords[1])))*a, *l.coords[1:-1], np.array(l.coords[-1])+(np.array(l.coords[-1])-np.array(l.coords[-2]))/np.hypot(*(np.array(l.coords[-1])-np.array(l.coords[-2])))*b])
_P = [_box(yw, 4.3, 9.4, -5.95, -3.7), _box(yw, 2.1, 6.5, -4.0, -1.5), _box(yw, 13.1, 15.1, -4.2, -.2), _box(_kq, 11.6, 13.85, -13.5, -1.6), _box(_kq, 11.6, 17.35, -13.5, -12.1), _box(_kq, 10.95, 12.1, -5.2, -2.2), _hb(26.3, 33.1, -1.8, -.3), _hb(-14.0, -10.9, -1.0, 2.8)]
for l in YDL:
    if l.distance(Point(yw(5.4, -2.6))) < 1.5 or l.distance(Point(yw(14.1, -2))) < 1: continue      # 西の階段まわりは上の四角形で作る
    _P.append(l.buffer(1.2, cap_style="flat", join_style="mitre", mitre_limit=2))
YP = unary_union(_P).buffer(.05, join_style="mitre").buffer(-.05, join_style="mitre"); YP = max(shapely.get_parts(YP), key=lambda g: g.area); YP = Polygon(YP.exterior, [r for r in YP.interiors if Polygon(r).area > .6]).simplify(.03)
#  階段: (下の端, 上の端, 幅, 屋根)。高さは下=地面 上=デッキ
_g = lambda p: float(ground(p[0], p[1])[0]); _zw, _zk = .95, _g(_kq(13.6, -.6))+.03; YLW, YLK = _zw+(6.21-_zw)*4.6/10.8, _zk+(6.21-_zk)*4.7/9.9
YFL = [[yw(.6, .05), yw(5.2, .05), 2.0, _zw, YLW, 1], [yw(6.9, -1.17), yw(13.1, -1.17), 1.95, YLW, 6.21, 1], [_kq(13.8, -.6), _kq(13.8, -5.3), 1.9, _zk, YLK, 0], [_kq(16.35, -6.9), _kq(16.35, -12.1), 1.95, YLK, 6.21, 1]]
for l in YST:      # 駅の正面の2本
    a, b = np.array(l.coords[0]), np.array(l.coords[-1]); a, b = (a, b) if YP.distance(Point(a)) > YP.distance(Point(b)) else (b, a); d = (b-a)/np.hypot(*(b-a)); b = b-d*.05; m = a+(b-a)*.47; za, zb = _g(a)+.03, YZ(b); zm = (za+zb)/2
    YFL += [[a, m-d*.6, 2.0, za, zm, 1], [m+d*.6, b, 2.0, zm, zb, 1]]
YLD = [[_box(yw, 5.2, 6.9, -2.15, 1.05), YLW], [_box(_kq, 12.85, 17.35, -6.9, -5.3), YLK]]      # 踊り場
for i in (4, 6): a, b = YFL[i][1], YFL[i+1][0]; YLD.append([LineString([a, b]).buffer(1.0, cap_style="flat"), YFL[i][4]])
YSTP = unary_union([LineString([a, b]).buffer(w/2+.25, cap_style="flat") for a, b, w, *_ in YFL]+[P.buffer(.25) for P, _ in YLD])
#  手すりを付けない所: 階段の上り口・店と駅の入口・エレベーターの扉
_un = lambda a, b: (b-a)/np.hypot(*(b-a)); YTOP = [i for i, f in enumerate(YFL) if f[4] > YZ(f[1])-.3]      # デッキまで上りきる階段
YOP = unary_union([LineString([YFL[i][1]-_un(*YFL[i][:2])*.6, YFL[i][1]+_un(*YFL[i][:2])*.9]).buffer(YFL[i][2]/2-.02, cap_style="flat") for i in YTOP]+[_box(_kq, 10.8, 11.75, -5.1, -2.3), _hb(26.45, 32.95, -2.1, .4), _hb(-13.9, -11.0, 1.5, 4.7).intersection(FOOT.buffer(.12)), _box(yw, 1.9, 2.4, -3.45, -1.85)])
YOL = unary_union([LineString([a, b]).buffer(w/2-.02, cap_style="square") for a, b, w, *_ in YFL])      # 踊り場は両方の階段につながる所をあける
def yrail(P, YOP): return [q for g in shapely.get_parts(P) for r in (g.exterior, *g.interiors) for q in shapely.get_parts(linemerge(shapely.segmentize(LineString(r.coords), 3).difference(YOP))) if q.length > .1]
YRL = [[np.array(q.coords), None] for q in yrail(YP, YOP)]+[[np.array(q.coords), z] for P, z in YLD for q in yrail(P, YOL)]
def yglass(a, b, za, zb): quad([*a, za+.13], [*b, zb+.13], [*b, zb+1.02], [*a, za+1.02], 17)
for c_, z in YRL: [yglass(a, b, z or YZ(a), z or YZ(b)) for a, b in zip(c_, c_[1:])]
for a, b, w, z0, z1, _ in YFL:
    d = (b-a)/np.hypot(*(b-a)); n = np.array([-d[1], d[0]])
    for s in (1, -1): yglass(a+n*s*w/2, b+n*s*w/2, z0, z1)
#  柱: 車道と階段・店先を避けて主なデッキの下に立てる
YCO = []; _no = unary_union([ROAD.buffer(.5), unary_union([LineString([a, b]).buffer(w/2+.5) for a, b, w, *_ in YFL]), *[P.buffer(.3) for P, _ in YLD], _hb(-15, 60, -.6, 20), FOOT.buffer(.3)])
for s in np.arange(3, YM.length, 7.5):
    for ds in (0, 1.2, -1.2, 2.4, -2.4):
        q = YM.interpolate(s+ds)
        if not _no.contains(q): YCO.append([q.x, q.y, _g((q.x, q.y))-.2, YZ((q.x, q.y))-.45, .19]); break
YCO.append([*yw(5.4, -3.2), _zw-.1, 5.75, .33])
#  部品へ: 3つに分け、それぞれデッキ方向の座標に直す
YSU = np.array([.656, .755]); YSV = np.array([-.755, .656]); YPT = {}; _side = lambda p: (np.asarray(p)[..., :2]-YWO)@YSU
for k_, (u0, u1), o in (("yd0", (-99, 32), (-60., -56.)), ("yd1", (32, 78), (-34., -17.)), ("yd2", (78, 999), (2., 17.))):
    o = np.array(o); t_ = lambda p: [round(float((np.asarray(p, float)[:2]-o)@YSU), 3), round(float((np.asarray(p, float)[:2]-o)@YSV), 3)]; hp = Polygon([YWO+YSU*u+YSV*v for u, v in ((u0, -99), (u1, -99), (u1, 99), (u0, 99))]); IN = lambda p: u0 <= _side(p) < u1
    pg = YP.intersection(hp); loc_ = lambda g: Polygon([t_(p) for p in g.exterior.coords], [[t_(p) for p in r.coords] for r in g.interiors]); L_ = [loc_(g) for g in shapely.get_parts(pg)]; back = lambda p: o+YSU*p[0]+YSV*p[1]; zt = lambda p: [p[0], p[1], round(YZ(back(p)), 3)]
    tri = lambda gs: [[zt(p) for p in np.array(t.exterior.coords)[:3].round(3).tolist()] for g in gs for t in shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(g, 4)))]
    RF = [g for q in L_ for g in shapely.get_parts(q.buffer(.22, join_style="mitre"))]
    def scan(gs, ax, st):      # 平行線で切った線分 (床裏の板・屋根の垂木)
        r = []
        for g in gs:
            x0, y0, x1, y1 = g.bounds
            for v in np.arange((y0 if ax else x0)+st/2, y1 if ax else x1, st):
                for q in shapely.get_parts(g.intersection(LineString([(x0-1, v), (x1+1, v)] if ax else [(v, y0-1), (v, y1+1)]))):
                    if q.geom_type == "LineString" and q.length > .3: r.append([zt(np.round(p, 3).tolist()) for p in np.array(q.coords)[[0, -1]]])
        return r
    rl = [[[*t_(p), round(z or YZ(p), 3)] for p in c_] for c_, z in YRL if IN(c_.mean(0))]; po = []
    for c_, z in YRL:
        l_ = LineString(c_)
        if IN(c_.mean(0)) and z is None: n_ = max(1, round(l_.length/3)); po += [[*t_(p), round(YZ(p), 3)] for s in (np.arange(n_+1)/n_ if not l_.is_ring else np.arange(n_)/n_) for p in [l_.interpolate(s, normalized=True).coords[0]]]
    YPT[k_] = dict(floor=tri(L_), board=scan(L_, 1, .17), roof=tri(RF), edge=[[zt(p) for p in np.round(np.array(shapely.segmentize(LineString(r.coords), 4).coords), 3).tolist()] for g in RF for r in (g.exterior, *g.interiors)], rib=scan(RF, 0, 1.5), rail=rl, post=po, col=[[*t_(c), *c[2:]] for c in YCO if IN(c)], land=[[[t_(p) for p in P.exterior.coords[:-1]], z] for P, z in YLD if IN(P.centroid.coords[0])],
        flight=[[t_(a), t_(b), w, z0, z1, r] for a, b, w, z0, z1, r in YFL if IN(a)], west=[t_(YWO), [float(YWD@YSU), float(YWD@YSV)], _zw, YLW], o=o.tolist())
json.dump(YPT, open(DATA/"yudeck.json", "w")); log("yudeck", round(YP.area), "m2", len(YRL), "rails", len(YCO), "cols", [(round(f[3], 2), round(f[4], 2)) for f in YFL], "壁と重なる", round(unary_union([YP, *[LineString([a, b]).buffer(w/2) for a, b, w, *_ in YFL]]).intersection(FOOT).area, 1))
#==MESH
_yf = [[[*p, YZ(p)] for p in np.array(t.exterior.coords)[:3]] for t in shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(YP.buffer(.3, join_style='mitre'), 4)))]
def yq(P, z): _yf.extend([[*p, z] for p in np.array(t.exterior.coords)[:3]] for t in shapely.get_parts(shapely.constrained_delaunay_triangles(P)))
[yq(P.buffer(.3, join_style='mitre'), z) for P, z in YLD]; yq(_box(yw, -1.3, 8.4, -4.7, 1.3), _zw)
for a, b, w, z0, z1, _ in YFL:
    d = (b-a)/np.hypot(*(b-a)); n = np.array([-d[1], d[0]])*w/2; a, b = a-d*.12, b+d*.12; q = [[*(a+n*1.32), z0], [*(a-n*1.32), z0], [*(b-n*1.32), z1], [*(b+n*1.32), z1]]; _yf += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    e_ = d*(.75 if z1 < 5.9 and z1 > 5 else .2)
    for s in (1, -1): coll(a+n*s*1.02, b+n*s*1.02, z0, z1, 1.3); coll(b+n*s*1.02, b+n*s*1.02+e_, z1, z1, 1.3); g_ = min((np.array(c_[k_]) for c_, z_ in YRL if z_ is None for k_ in (0, -1)), key=lambda q: np.hypot(*(q-b-n*s*1.02-e_))); z1 > 5 and .05 < np.hypot(*(g_-b-n*s*1.02-e_)) < 1.6 and coll(b+n*s*1.02+e_, g_, z1, z1, 1.3)      # 上りきった所の角まで手すりを延ばす
    L = np.hypot(*(b-a)); g0 = _g((a+b)/2)
    if z0 < g0+1.2:      # 段の下の低い所へは入れない
        k = min(1, (g0+2.55-z0)/(z1-z0)); m = a+(b-a)*k; [coll(a+n*s, m+n*s, g0, g0, 1.95) for s in (1, -1)]; coll(m+n, m-n, g0, g0, 1.7)
yf = np.array(_yf); _f = np.cross(yf[:, 1]-yf[:, 0], yf[:, 2]-yf[:, 0])[:, 2] < 0; yf[_f] = yf[_f][:, ::-1]; put("hfloor", np.concatenate([OUT["hfloor_p"].reshape(-1, 3, 3), yf]))
_ex = lambda a, b: (b-a)/(np.hypot(*(b-a))+1e-9)*.15      # 角に針の穴ほどのすき間も残さない
for c_, z in YRL: [coll(a-_ex(a, b), b+_ex(a, b), z or YZ(a), z or YZ(b), 1.3) for a, b in zip(c_, c_[1:])]
for x, y, z0, z1, r in YCO: q = [(x-r, y-r), (x+r, y-r), (x+r, y+r), (x-r, y+r)]; [coll(np.array(a), np.array(b), z0+.2, z0+.2, 2.4) for a, b in zip(q, q[1:]+q[:1])]
_t = [yw(*q) for q in ((-.2, -4.2), (2.1, -4.2), (2.1, -1.3), (-.2, -1.3))]; [coll(a, b, z, z, 2.6) for z in (_zw, 6.21) for a, b in zip(_t, _t[1:]+_t[:1])]
STATION.update({k_: [v["o"][0], 0, -v["o"][1], along(YSU), v["o"][0], -v["o"][1]] for k_, v in YPT.items()})
def ys(t, x, y, z, n, w, h, st): sign(t, yw(x, y), z, {"-": -YWD, "+": YWD, "n": YWN}[n], w, h, st, 0)
ys("箱根湯本駅  2F デッキ", .235, .05, _zw+2.98, "-", 1.86, .27, 15); ys("エレベーター", -.262, -2.65, _zw+2.42, "-", 1.1, .22, 15); ys("|湯悠デッキ", -.262, -1.62, _zw+1.6, "-", .26, 1.3, 15); ys("ELEVATOR", 2.142, -2.65, 6.21+2.42, "+", .8, .16, 15)
log("flight xy", [[*np.round(a, 1).tolist(), *np.round(b, 1).tolist()] for a, b, *_ in YFL])
