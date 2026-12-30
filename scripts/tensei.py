# 天成園の池側の外壁を開け、1階ロビーと2階の食事処が見えるようにする。室内は parts_pond.py (間取り・家具は推定)
#==CUT
TSA, _tb = np.array([-816.7, -457.6]), np.array([-788.1, -428.2]); TSD = (_tb-TSA)/np.hypot(*(_tb-TSA)); TSN = np.array([-TSD[1], TSD[0]]); TSH = unary_union([box(1.1, 32.46, 39.9, 35.7), box(1.1, 36.16, 39.9, 39.0)]); _n = 0
for _j in range(len(walls)):
    W_ = np.asarray(walls[_j], float); q_ = W_[..., :2]-TSA; x_, y_ = q_@TSD, q_@TSN
    if not ((abs(y_).max(1) < .15)&(x_.min(1) > -.5)&(x_.max(1) < 41.6)).any(): continue
    r_ = []
    for t, a in zip(W_, zip(*(np.asarray(m[_j], float) for m in (wuv, wuv2, wuv3)))):
        x, y = (t[:, :2]-TSA)@TSD, (t[:, :2]-TSA)@TSN; P = np.column_stack([x, t[:, 2]]); pg = Polygon(P)
        if abs(y).max() > .15 or x.min() < -.5 or x.max() > 41.6 or pg.area < 1e-4 or not pg.intersects(TSH): r_.append((t, a)); continue
        M = np.linalg.inv(np.column_stack([P, np.ones(3)]).T); sg = np.sign(np.cross([*(P[1]-P[0]), 0], [*(P[2]-P[0]), 0])[2]); _n += 1
        for g in shapely.get_parts(shapely.constrained_delaunay_triangles(pg.difference(TSH))):
            q = np.array(g.exterior.coords)[:3]
            if Polygon(q).area < 1e-4: continue
            if np.sign(np.cross([*(q[1]-q[0]), 0], [*(q[2]-q[0]), 0])[2]) != sg: q = q[::-1]
            b = (M@np.column_stack([q, np.ones(3)]).T).T; r_.append((b@t, [b@m for m in a]))
    walls[_j] = np.array([q[0] for q in r_]).reshape(-1, 3, 3); wuv[_j], wuv2[_j], wuv3[_j] = (np.array([q[1][m] for q in r_]).reshape(-1, 3, 2) for m in range(3))
log("tenseien opening", _n)
#==MESH
_a, _b = TSA+TSD*.9+TSN*.12, TSA+TSD*40.1+TSN*.12; [coll(_a+(_b-_a)*i/10, _a+(_b-_a)*(i+1)/10, 31.2, 31.2, 4.6) for i in range(10)]
STATION["tsi"] = [float(TSA[0]), 0, -float(TSA[1]), along(TSD), float((TSA+TSD*20.5)[0]), -float((TSA+TSD*20.5)[1])]
