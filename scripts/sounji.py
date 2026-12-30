# 早雲寺一帯: 配置は PLATEAU の建物枠・OSMの道・航空写真、形は公開写真(README参照)に合わせる(build_geometry.py から実行)
#  PLATEAUの本堂・惣門・瓦門・鐘楼・稲荷は樹木を拾った高さの箱なので外し、scripts/parts_sounji.py の部品に置き換える
SJ_O = (5., -365.); SJ_Z = 26.0
SJ_GONE = [int(np.argmin([np.hypot(b[0]-x, b[1]-y) for b in bl])) for x, y in ((-6.9, -332.3), (21.4, -397), (13.3, -354.6), (26.8, -346.9), (7.4, -378.8), (10.3, -383.7), (12.1, -388.4), (-849, -414))]      # 最後は玉簾神社の社殿(parts_falls.py)
SJ_SOLID = [foot[k] for k in SJ_GONE[:5]]
SJ_CAP = {(39.4, -348): 3.6, (18.7, -433.8): 12.5, (-31.1, -411.1): 7.5, (-.1, -411.1): 7.5, (-6, -408.2): 4.5, (59.3, -409.4): 3.2, (.9, -432.3): 8, (-65.4, -439): 7, (87.2, -418.3): 5}      # 樹木を拾って高くなり過ぎた棟の高さ
for k, b_ in enumerate(bl):      # 境内と門前の、床面積のわりに塔のように高い棟
    if -85 < b_[0] < 130 and -475 < b_[1] < -285 and 12 < b_[4] < 130 and b_[3]-b_[2] > 9.5 and k not in SJ_GONE and not any(np.hypot(b_[0]-x, b_[1]-y) < 1 for x, y in SJ_CAP): SJ_CAP[(b_[0], b_[1])] = 7.2 if b_[4] > 45 else 4.2
_idx = np.array([int(round(w_.flat[0]*2048-.5)) for w_ in wuv3])
for (x_, y_), hm_ in SJ_CAP.items():
    k = int(np.argmin([np.hypot(b[0]-x_, b[1]-y_) for b in bl])); z0_ = bl[k][2]; top_ = max(roofs[rid == k][..., 2].max(), bl[k][3]); f_ = min(1, hm_/(top_-z0_)); sc_ = lambda z: z0_+(z-z0_)*f_
    if f_ == 1: continue
    m_ = rid == k; roofs[m_, :, 2] = sc_(roofs[m_, :, 2])
    ev_ = float(sc_(bl[k][3])); zb_n = float(np.clip(bl[k][5]-.1, z0_, max(z0_, ev_-2.6)))
    for j in np.flatnonzero(_idx == k): walls[j] = walls[j].copy(); walls[j][..., 2] = sc_(walls[j][..., 2]); wuv[j] = wuv[j].copy(); wuv[j][..., 1] = walls[j][..., 2]-zb_n; wuv2[j] = np.array(wuv2[j]); wuv2[j][..., 1] = min(max(ev_-zb_n, 2.6), 60)/60
    ZB[k] = zb_n; bl[k] = (*bl[k][:3], ev_, *bl[k][4:]); WP = [q if q[0] != k else (*q[:4], sc_(q[4]), sc_(q[5]), q[6], sc_(q[7]), sc_(q[8])) for q in WP]
    log("capped", k, round(top_-z0_, 1), "->", hm_)
for k in SJ_GONE: foot[k] = foot[k].centroid.buffer(.01); bl[k] = (*bl[k][:4], .01, bl[k][5])
_kp = [j for j in range(len(walls)) if _idx[j] not in SJ_GONE]; walls, wuv, wuv2, wuv3 = ([a_[j] for j in _kp] for a_ in (walls, wuv, wuv2, wuv3)); _kr = ~np.isin(rid, SJ_GONE); roofs, rid, incore = roofs[_kr], rid[_kr], incore[_kr]; WP = [q for q in WP if q[0] not in SJ_GONE]
# 平面配置 (x東 y北)
def _fr(c, a): a = np.radians(a); u = np.array([np.cos(a), np.sin(a)]); return np.array(c, float), u, np.array([-u[1], u[0]])
SJ = dict(o=[*SJ_O, SJ_Z], hondo=[-6.9, -332.3, 13.4], gate=[20.3, -397.6, 12.5], tgate=[13.3, -354.9, 11.8], bell=[26.8, -347.0, 6.5], inari=[7.4, -378.8, -30.], grave=[-28.5, -321.5, -20.],
    wallw=[[-30, -362.2], [-14, -360.6], [2, -358.9], [9.6, -355.7]], walle=[[16.9, -354.1], [31, -353.6], [46, -350.9], [57.5, -348.2]],
    lane=[[19.9, -363.4], [21.2, -369], [24.4, -380], [28, -392], [31.2, -402], [33.2, -409.3]])
# 見えない当たり判定(部品の中に隠す)
_sj = int(np.argmin([np.hypot(b[0]-17.6, b[1]+323.1) for b in bl]))
def sj_coll(P, z0, z1):
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b-a)); q = np.array([[*a, z0], [*b, z0], [*b, z1], [*a, z1]]); f = np.array([[0, 1, 2], [0, 2, 3]])
        walls.append(q[f]); wuv.append(np.array([[0, 0], [L, 0], [L, 1], [0, 1.]])[f]); wuv2.append(np.full((2, 3, 2), .1)); wuv3.append(np.broadcast_to([(_sj+.5)/2048, .02], (2, 3, 2)))
def sj_rect(key, u0, u1, v0, v1, z0, z1): c, u, v = _fr(SJ[key][:2], SJ[key][2]); sj_coll([c+u*a+v*b for a, b in ((u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0))], z0, z1)
sj_rect("hondo", -9.85, 9.85, -5.85, 5.85, 25.5, 28.6)
for k_ in ("wallw", "walle"): sj_coll(SJ[k_], 25, 27.6)
_c, _u, _v = _fr(SJ["gate"][:2], SJ["gate"][2])
for (x_, y_), r_, h_ in [(q_, .095, 1.25) for q_ in (_c+_u*4.6+_v*4.2, _c-_u*4.6+_v*4.2, (9.2, -345.4), (-3.4, -343.4), (-25.5, -326.4))]+[((8.4, -341.6), .22, .55)]:      # 石灯籠・手水鉢
    g_ = float(ground(x_, y_)[0]); sj_coll([np.array([x_+a_*r_, y_+b_*r_]) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], g_-.2, g_+h_)
for s_ in (-1, 1): sj_rect("gate", *sorted((s_*2.12, s_*5.3)), -.03, .03, 26.5, 29); sj_rect("tgate", *sorted((s_*1.62, s_*3.5)), -.03, .03, 25.5, 27.9)
sj_rect("bell", -2.42, 2.42, -2.42, 2.42, 25.5, 26.75); sj_rect("inari", -.8, .8, -.7, .7, 26, 28.4); sj_rect("grave", -4.1, 4.1, 1.55, 1.85, 27, 28.4); sj_rect("grave", -3.8, 3.8, -.3, 1.4, 27, 27.85)
# 木を避ける所・植える所
SJ_CLEAR = unary_union([LineString([(20.3, -406), (13.3, -352)]).buffer(3.6), LineString(SJ["lane"]).buffer(3.4), Point(4, -346.5).buffer(5.5), LineString([(-14, -345), (15, -340)]).buffer(4.5), Point(-28, -326).buffer(4.5), LineString([(-16, -316.7), (-5.6, -316.7)]).buffer(3.4), Point(26.8, -347).buffer(4.8), LineString(SJ["wallw"]).buffer(1.3), LineString(SJ["walle"]).buffer(1.3), Polygon([(-68, -362), (-33, -360), (-31, -341), (-45, -318), (-60, -317), (-70, -340)])])
_gx, _gy = np.arange(-76, 66.1, 1.), np.arange(-420, -293.9, 1.); _GX, _GY = np.meshgrid(_gx, _gy)
json.dump(dict(SJ, gx=[-76, 1, len(_gx)], gy=[-420, 1, len(_gy)], g=(ground(_GX, _GY).reshape(_GX.shape)-SJ_Z).round(3).tolist()), open(ROOT/"data/sounji.json", "w"))
STATION.update({k_: [SJ_O[0], SJ_Z, -SJ_O[1], 0, cx_, -cy_] for k_, cx_, cy_ in (("sj1", 2, -338), ("sj2", 22, -385), ("sj3", -50, -340))})
def sj_trees(T):
    """既存の木を境内の通り道から外し、杉木立・椎の林・庭木を足す (trees.bin と同じ並び)"""
    r_ = np.random.default_rng(1521); T = T[~shapely.contains_xy(SJ_CLEAR, T[:, 0]/10, -T[:, 2]/10)]; o = []
    def add(x, y, h, kind, col): o.append([x*10, float(ground(x, y)[0])*10, -y*10, h*10, kind, *[int(q*r_.uniform(.45, .6)) for q in col]])
    c, u, v = _fr(SJ["gate"][:2], SJ["gate"][2])
    for s_ in (-1, 1):
        for d_ in np.arange(-9, 34, 3.1):      # 参道の両脇の杉と広葉樹
            for q_ in (4.6, 7.4, 10.5):
                p = c+u*s_*(q_+r_.uniform(-.5, .5))+v*(d_+r_.uniform(-1, 1))
                if r_.random() < .62 and not SJ_CLEAR.contains(Point(p)) and FOOT.distance(Point(p)) > 1.2 and not ROAD.buffer(.8).contains(Point(p)): add(*p, r_.uniform(9, 14) if r_.random() < .55 else r_.uniform(3, 6), r_.uniform(5, 32) if r_.random() < .6 else r_.uniform(40, 95), (58, 84, 42))
    for x, y, h, k_, col in ((3.5, -352.5, 5.5, 50, (110, 96, 60)), (21.5, -351.2, 1.5, 60, (52, 86, 40)), (33.5, -351, 8, 20, (54, 80, 40)), (-4, -353, 9, 70, (58, 86, 40)), (-12, -354, 10, 48, (58, 84, 40)), (-19, -352, 9, 80, (62, 88, 42)), (-22, -343, 9, 55, (58, 84, 40)), (35, -345.5, 5, 66, (84, 104, 50)), (33, -339, 6, 44, (120, 88, 48)), (44, -344, 6, 75, (70, 96, 44)), (6.6, -353.2, 1.3, 62, (56, 90, 42)), (18.4, -338, 3.4, 58, (66, 96, 44)),
        (-34, -318, 12, 60, (56, 82, 38)), (-24, -314, 12, 72, (58, 86, 40)), (-16, -313, 11, 50, (56, 84, 40)), (-38, -325, 10, 41, (60, 88, 42)), (-31, -313.5, 13, 85, (54, 80, 38)), (-7, -311, 10, 66, (58, 84, 40))):
        if FOOT.distance(Point(x, y)) > .6 or h < 2: add(x, y, h, k_, col)
    for P_, h0, h1 in ((((-30, -357), (-7, -356), (-8, -346), (-29, -345)), 7, 11), (((20, -351), (47, -348), (46, -339), (33, -338), (31, -344)), 5, 9), (((-32, -312), (8, -309), (8, -316), (-22, -322), (-32, -318)), 9, 14), (((38, -333), (43, -316), (36, -312), (32, -326)), 5, 9), (((0, -365), (12, -364), (17, -396), (9, -396)), 7, 13), (((22, -366), (45, -366), (44, -392), (34, -392)), 7, 12)):      # 空中写真で樹冠に覆われている所
        P_ = Polygon(P_).buffer(0); ok_ = P_.difference(unary_union([SJ_CLEAR, FOOT.intersection(P_.buffer(9)).buffer(1.6), ROAD.intersection(P_.buffer(9)).buffer(1)])); a_ = P_.bounds; n_ = 0; pts_ = [np.array(q[:3:2])/(10, -10) for q in o]
        for _ in range(500):
            q = np.array([r_.uniform(a_[0], a_[2]), r_.uniform(a_[1], a_[3])]); w = Point(q)
            if n_ < P_.area/17 and ok_.contains(w) and min(np.hypot(*(q-v_)) for v_ in pts_) > 3.4: add(*q, r_.uniform(h0, h1), r_.uniform(5, 32) if r_.random() < .2 else r_.uniform(36, 98), (56, 84, 40)); pts_.append(q); n_ += 1
    log("sounji trees", len(o)); return np.concatenate([T, np.array(o).round().astype(np.int16)])
