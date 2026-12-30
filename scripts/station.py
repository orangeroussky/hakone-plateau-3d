# 箱根湯本駅ホーム: PLATEAUの波形屋根の折れ目座標と、OSMの線路・ホームの形から data/station.json を作る(build_geometry.py から実行)
ST_F = np.array([(11.4, 33.3), (21.9, 40), (33.2, 47.1), (45.9, 52.8), (58.1, 57.4), (71.6, 61.4), (84.9, 65.3), (97.3, 68.9), (110.3, 72.8), (123.3, 76.6), (136.4, 80.4)])      # 道路側の谷
ST_B = np.array([((.6, 63), (12.4, 69.1)), ((12.4, 69.1), (22.5, 74.4)), ((29.8, 66.5), (40.5, 70)), ((40.5, 70), (54, 74.2)), ((55, 70.3), (67.4, 74.1)), ((67.4, 74.1), (81, 78.2)), ((82.1, 74.7), (94.4, 78.4)), ((94.4, 78.4), (107.5, 82.4)), ((107.5, 82.4), (120.5, 86.3)), ((120.5, 86.3), (133.3, 90.1))])      # 山側
st_z = lambda x: np.interp(x, [-140, -40, 30, 150], [6.35, .35, .3, -.9])
ST_P = [Polygon(byid[k][2]).buffer(0) for k in (235603028, 235917607)]; ST_T = {k: LineString(byid[k][2]) for k in (235600773, 235600772, 235600770, 235600774)}
st_bay = Polygon([*ST_F, *ST_B[::-1, ::-1].reshape(-1, 2)]).buffer(0); st_win = box(-60, 20, 152, 110)
st_reg = unary_union([st_bay, *ST_P, *[LineString(g).intersection(st_win).buffer(2.6) for _, t, g, _ in W if t.get("railway") == "rail" and LineString(g).intersects(st_win)]]).difference(ROAD.buffer(CSTEP*1.3))
_in = shapely.contains_xy(st_reg, CX, CY); _d = distance_transform_edt(~_in)*CSTEP; _t = st_z(CX); log("station pad cells", int(_in.sum()), "cut max", round(float((CZ-_t)[_in].max()), 1))
CZ = np.where(_in, _t, np.where((_d < 12)&~shapely.contains_xy(ROAD.buffer(CSTEP*1.3), CX, CY)&(CX > -60)&(CX < 152), np.minimum(CZ, _t+np.maximum(0, _d-CSTEP)*1.8), CZ))
_u, _v = (CX+23)*.6478+(CY+6)*.7618, -(CX+23)*.7618+(CY+6)*.6478; CZ = np.where((_u > 38)&(_u < 62)&(_v > 0)&(_v < 20), np.minimum(CZ, st_z(CX)-.1), CZ)      # ホームへ下りる階段の下
#==PART2
_i = int(np.argmin([np.hypot(b[0]-50.9, b[1]-61.6) for b in bl])); _l = np.array([.6, 63.])-ST_F[0]; _east = lambda c: (c[..., 0]-ST_F[0, 0])*_l[1]-(c[..., 1]-ST_F[0, 1])*_l[0] > 1.0
_kr = ~((rid == _i)&_east(roofs[..., :2].mean(1))); log("station roof faces removed", int((~_kr).sum())); roofs, rid, incore = roofs[_kr], rid[_kr], incore[_kr]
_n = 0
for _j in range(len(walls)):
    if int(wuv3[_j].flat[0]*2048) == _i:
        _c = walls[_j][..., :2].mean(1); _k = ~(_east(_c)|(_c[:, 0] > 2.9)&(_c[:, 1] < 51));      # 駅舎の壁と重なる西側の面も除く
        _n += int((~_k).sum()); walls[_j], wuv[_j], wuv2[_j], wuv3[_j] = walls[_j][_k], wuv[_j][_k], wuv2[_j][_k], wuv3[_j][_k]
_k = [_j for _j in range(len(walls)) if len(walls[_j])]; walls, wuv, wuv2, wuv3 = ([a_[_j] for _j in _k] for a_ in (walls, wuv, wuv2, wuv3)); WP = [q for q in WP if not (q[0] == _i and (_east((q[1]+q[2])/2) or (q[1]+q[2])[0] > 5.8 and (q[1]+q[2])[1] < 102))]; log("station wall faces removed", _n)
_HS = {q.split('\n', 1)[0]: q.split('\n', 1)[1] for q in open(ROOT/'scripts/hall.py', encoding='utf-8').read().split('#==')[1:]}; exec(_HS['DEF'])
_pl = unary_union(ST_P).difference(unary_union([l.buffer(1.52) for l in ST_T.values()])); _pl = unary_union([p for p in shapely.get_parts(_pl) if p.area > 8]).simplify(.05)
def _tri(g):
    o = []
    for p in shapely.get_parts(shapely.make_valid(g)):
        if p.geom_type != "Polygon" or p.area < .01: continue
        r = [np.array(p.exterior.coords)[:-1]]+[np.array(h.coords)[:-1] for h in p.interiors]; V = np.concatenate(r); o.append(V[earcut.triangulate_float64(V, np.cumsum([len(q) for q in r]).astype(np.uint32)).reshape(-1, 3)])
    return np.concatenate(o).round(3).tolist()
_ring = lambda a, b: _tri(_pl.buffer(-a, join_style="mitre").difference(_pl.buffer(-b, join_style="mitre"))); _seg = shapely.segmentize
_edge = [np.array(r.coords).round(3).tolist() for p in shapely.get_parts(_pl) for r in [p.exterior, *p.interiors]]
def _coll(P, z0, z1):      # 見えない当たり判定: 石積み・ホームの中に隠す
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a), np.array(b); L = np.hypot(*(b-a))
        if L < .05: continue
        q = np.array([[*a, z0(a[0])], [*b, z0(b[0])], [*b, z1(b[0])], [*a, z1(a[0])]]); f = np.array([[0, 1, 2], [0, 2, 3]]); walls.append(q[f]); wuv.append(np.array([[0, 0], [L, 0], [L, 1], [0, 1.]])[f]); wuv2.append(np.full((2, 3, 2), .1)); wuv3.append(np.broadcast_to([(_i+.5)/2048, .02], (2, 3, 2)))
_nf = np.array([.296, -.955]); _coll([ST_F[0], *ST_F[1:]], lambda x: -2.5, lambda x: st_z(x)+.62)
for r in shapely.get_parts(_pl.buffer(-.12)): _coll(np.array(r.exterior.coords), lambda x: st_z(x)-.3, lambda x: st_z(x)+.95)
_t3 = _seg(ST_T[235600774].intersection(box(-60, 0, 141, 200)), 3).offset_curve(2.7); _t3 = np.array(_t3.coords); _up = hcore(np.column_stack([_t3[:, 1]+3.2, _t3[:, 0]-1]))
exec(_HS['CUT'])
ST_O = (65., 0., 62.)
json.dump(dict(o=ST_O[::2], F=ST_F.tolist(), B=ST_B.tolist(), z=[[x, float(st_z(x))] for x in (-140, -40, 30, 150)], gf=[float(q) for q in np.min([hcore(np.column_stack([ST_F[:, 1]+_nf[1]*d_, ST_F[:, 0]+_nf[0]*d_])) for d_ in (.3, 1.5, 3)], 0)],
    top=_tri(_pl), white=_ring(.0, .28), yellow=_ring(.85, 1.17), edge=_edge, tracks={str(k): np.array(_seg(l, 2).coords).round(3).tolist() for k, l in ST_T.items()}, wall=np.column_stack([_t3, _up]).round(3).tolist()), open(ROOT/"data/station.json", "w"))
STATION = {k_: [ST_O[0], 0, -ST_O[2], 0, ST_O[0], -ST_O[2]] for k_ in ("st0", "stp", "stt")}
