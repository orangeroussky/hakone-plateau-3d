# 川の造形: 写真にある 落差工(段差の堰)・白波・並んだ巨石・石積み護岸。流れの向きと岸からの距離は public/flow.png へ
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
from shapely.ops import linemerge
rv = np.random.default_rng(8); WZI = RegularGridInterpolator((cy, cx), WZ, bounds_error=False, fill_value=None); wz_ = lambda q: WZI(np.column_stack([q[:, 1], q[:, 0]]))
CLN = []
for nm in ("早川", "須雲川"):
    m = linemerge([LineString(g) for _, t, g, _ in W if t.get("waterway") == "river" and t.get("name") == nm])
    for l in (m.geoms if m.geom_type == "MultiLineString" else [m]):
        l = l.intersection(corebox)
        for k in (l.geoms if hasattr(l, "geoms") else [l]):
            if k.geom_type == "LineString" and k.length > 30: CLN.append((nm, k))
PT, TG = [], []
for nm, l in CLN:
    s = np.arange(0, l.length, 2.); c = np.array([l.interpolate(q).coords[0] for q in s]); c = gaussian_filter1d(c, 3, axis=0); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-9; PT.append(c); TG.append(t)
KD = cKDTree(np.concatenate(PT)); TGA = np.concatenate(TG); DKA = unary_union([d[1] for d in DECKS]).buffer(7); AJ = Point(50, -27)
weirs, wt_ = [], []; rocks2 = []
# 堰・石組み・早瀬の位置は国土地理院の空中写真(全国最新写真)で読み取った座標 (x東 y北, 高さ)
for A_, B_, h in (((78, 13), (89, -4), 1.0), ((30, -33), (45, -44), .6), ((20, -45), (33, -58), .6), ((-68, -160), (-58, -168), .55), ((-76, -177), (-63, -186), .8), ((-211, -252), (-216, -278), 1.1), ((338, 91), (338, 63), .95), ((570, 24), (566, 4), 1.1)):
    if 1:
        A_, B_ = np.array(A_, float), np.array(B_, float); p = (A_+B_)/2; n = (B_-A_)/np.hypot(*(B_-A_)); t = np.array([-n[1], n[0]]); t = t*np.sign(t@TGA[KD.query(p)[1]]); cut = LineString([p-n*24, p+n*24]).intersection(WATER); segs = [g for g in (cut.geoms if hasattr(cut, "geoms") else [cut]) if g.geom_type == "LineString" and g.length > 4]
        if segs:
            g = max(segs, key=lambda g: -g.distance(Point(p))*10+g.length); a, b = np.array(g.coords[0]), np.array(g.coords[-1]); weirs.append((a, b, t, h)); m = max(6, int(np.hypot(*(b-a))/1.1)); u = np.linspace(-.02, 1.02, m+1)[:, None]; base = a+(b-a)*u; wob = gaussian_filter1d(rv.normal(0, .5, m+1), 1)[:, None]
            R = [(-8, .02), (-3, h*.55), (-.5, h*.95), (0, h), (.22, h*.86), (.42, h*.45), (.55, .06), (.9, -.04)]; P = []
            for ds, dz in R: q = base+t*(ds+(wob*.35 if ds > -4 else 0)); P.append(np.column_stack([q, wz_(q)+dz]))
            for i in range(len(P)-1):
                for j in range(m): wt_ += [[P[i][j], P[i+1][j], P[i+1][j+1]], [P[i][j], P[i+1][j+1], P[i][j+1]]]
            W_ = np.hypot(*(b-a))
            for ds, gap, sz in ((1.7, 1.0, .55), (3.4, 1.25, .5), (5.6, 1.5, .5)):
                for v in np.arange(.3, W_, gap):
                    if rv.random() < .82: q = a+(b-a)*(v/W_)+t*(ds+rv.normal(0, .25)); rocks2.append((q, sz*rv.uniform(.7, 1.25), -.05))
            for e_, sg in ((a, -1), (b, 1)):       # 堰の両袖の石積み
                for ds in np.arange(-3, 6, .7):
                    for o_ in (0, .7, 1.4): q = e_+(b-a)/W_*sg*(o_+.2)+t*(ds+rv.normal(0, .15)); rocks2.append((q, rv.uniform(.4, .62), .12+o_*.22))
rif = []; WB1 = WATER.buffer(1); DK5 = DKA.buffer(-5); shapely.prepare(WB1); shapely.prepare(DK5)
def bed_(P_, w_, gap, sz, reg, wave=True):      # 水面から頭を出す石の帯。reg=並べた石組み
    l_ = LineString(P_); 
    for s in np.arange(0, l_.length, gap):
        p = np.array(l_.interpolate(s).coords[0]); t = TGA[KD.query(p)[1]]; n = np.array([-t[1], t[0]])
        for v in np.arange(-w_, w_, gap):
            q = p+n*(v+(gap/2 if reg and int(round(s/gap)) % 2 else 0))+(rv.normal(0, .12, 2) if reg else rv.uniform(-gap/2, gap/2, 2))
            if WB1.contains(Point(q)) and not DK5.contains(Point(q)) and (reg or rv.random() < .72): rocks2.append((q, sz*rv.uniform(.8, 1.2) if reg else sz*rv.uniform(.55, 1.6) if wave else sz*rv.lognormal(-.1, .42), -.08 if wave else rv.uniform(-.12, .12)))
        if wave and int(round(s/gap)) % max(1, int(7/gap)) == 0: rif.append((p-n*w_*.7, p+n*w_*.7, t, .3))
for P_, w_ in (([(87, 6), (104, 14)], 13), ([(-212, -265), (-197, -266)], 13)): bed_(P_, w_, 1.5, .62, False)      # 堰の下の捨て石
for P_ in ([(-410, -398), (-427, -399)], [(-509, -398), (-535, -400)], [(-577, -391), (-598, -389)]): bed_(P_, 9, 1.55, .6, True)      # 須雲川の石組み
for P_ in ([(-8, -62), (-22, -80), (-34, -110), (-44, -140)], [(-300, -200), (-280, -225), (-262, -250)], [(-325, -330), (-345, -350)]): bed_(P_, 10, 2.1, .55, False)      # 早瀬の転石
for P_, w_, g_ in (([(-6, -58), (-22, -80), (-34, -110), (-46, -140), (-56, -156)], 11, 1.9), ([(-72, -196), (-90, -214), (-112, -226)], 9, 2.1), ([(100, 12), (135, 38), (170, 47), (220, 60), (270, 67), (318, 70)], 9.5, 1.45), ([(386, 72), (412, 66), (441, 56)], 10, 1.45), ([(458, 50), (480, 44), (503, 36)], 8, 1.5), ([(342, 78), (350, 78)], 11, 1.6)): bed_(P_, w_, g_, 1.05, False, False)      # 一面に並ぶ川石(空中写真)
wt_ = np.array(wt_); nz_ = np.cross(wt_[:, 1]-wt_[:, 0], wt_[:, 2]-wt_[:, 0])[:, 2]; wt_[nz_ < 0] = wt_[nz_ < 0][:, ::-1]; put("water", np.concatenate([drape(WATER, WZ, 0), wt_]))
for ring in [r for p in (WATER.geoms if hasattr(WATER, "geoms") else [WATER]) for r in [p.exterior, *p.interiors]]:   # 水際の巨石
    for s in np.arange(0, ring.length, 1.15):
        q = np.array(ring.interpolate(s+rv.uniform(0, .8)).coords[0])+rv.normal(0, .55, 2)
        if RL.distance(Point(q)) < 260 or LOOP.distance(Point(q)) < 70 or AJ.distance(Point(q)) < 200: rocks2.append((q, rv.uniform(.22, .55)*(1.5 if rv.random() < .08 else 1), None))
_lw = unary_union([LineString(RP), LOOP, SPATH]) if 'SPATH' in globals() else LOOP; _nb = set(); _rvl = LineString(RVQ)
for ring in [r for p in (WATER.geoms if hasattr(WATER, "geoms") else [WATER]) for r in [p.exterior, *p.interiors]]:   # 岸に積まれた黒紫の川石(利用者提供の写真で確認)。橋のたもと一帯だけ立体で並べる
    for k_, o_ in enumerate((.7, 1.5, 2.3, 3.1, 3.9)):
        for s in np.arange(.4*(k_ % 2), ring.length, .95):
            c_ = np.array(ring.interpolate(s).coords[0])
            if AJ.distance(Point(c_)) > 125 and (_rvl.distance(Point(c_)) > 13 or k_ > 3): continue
            t_ = np.array(ring.interpolate(min(s+.6, ring.length)).coords[0])-np.array(ring.interpolate(max(s-.6, 0)).coords[0]); n_ = np.array([-t_[1], t_[0]])/(np.hypot(*t_)+1e-9); q = c_+n_*o_
            if WATER.contains(Point(c_+n_*.3)): q = c_-n_*o_
            if not WATER.contains(Point(q)) and _lw.distance(Point(q)) > 1.9 and not DK5.contains(Point(q)): (AJ.distance(Point(c_)) <= 125 or rv.random() < .62) and rocks2.append((q+rv.normal(0, .10 if AJ.distance(Point(c_)) <= 125 else .42, 2), rv.uniform(.46, .74) if AJ.distance(Point(c_)) <= 125 else rv.uniform(.24, .80), None))
Q = np.array([r[0] for r in rocks2]); ZG, ZW = ground(Q[:, 0], Q[:, 1]), wz_(Q); inW = shapely.contains_xy(WATER, *Q.T); far_road = ~shapely.contains_xy(ROAD.buffer(.5), *Q.T)
PR["rock"] = [r for r in PR["rock"] if rv.random() < .5]+[[round(float(q[0]), 2), round(float((zw if iw or dz is not None else zg)+(dz or 0)), 2), round(float(-q[1]), 2), round(float(sz), 2)] for (q, sz, dz), zg, zw, iw, ok in zip(rocks2, ZG, ZW, inW, far_road) if ok]
# 流れの地図: RG=向き(長さで白波の強さ) B=岸からの符号付き距離(4段階/m)
N_, NH_ = 2048, 1638; W0_, H0_ = CORE[2]-CORE[0], CORE[3]-CORE[1]; gx = CORE[0]+(np.arange(N_)+.5)/N_*W0_; gz = -CORE[3]+(np.arange(NH_)+.5)/NH_*H0_; GX, GZ = np.meshgrid(gx, gz); XY = np.column_stack([GX.ravel(), -GZ.ravel()]); shapely.prepare(WATER); inw_ = shapely.contains_xy(WATER, *XY.T).reshape(NH_, N_); px = W0_/N_
sd = distance_transform_edt(~inw_)*px-distance_transform_edt(inw_)*px; near_ = (abs(sd) < 34).ravel(); dirv = np.zeros((N_*NH_, 2)); dd, ii = KD.query(XY[near_]); dirv[near_] = TGA[ii]; foam = np.zeros(N_*NH_)
KP = cKDTree(XY[near_]); NI = np.flatnonzero(near_)
for a, b, t, h in weirs+rif:
    m = (a+b)/2; W_ = np.hypot(*(b-a)); u = (b-a)/W_; k = NI[KP.query_ball_point(m, W_/2+22)]; r = XY[k]-m; s = r@t; v = abs(r@u); f = np.where(s > -.3, np.exp(-np.maximum(s, 0)/6.5), np.exp(s*2.5)*.8)*(.55 if h < .4 else 1)*np.clip((W_/2+1-v)/1.5, 0, 1); foam[k] = np.maximum(foam[k], f)
ln_ = .5+.5*foam; img = np.stack([128+dirv[:, 0]*ln_*127, 128-dirv[:, 1]*ln_*127, 128+np.clip(sd.ravel(), -31, 31)*4], 1).clip(0, 255).astype(np.uint8).reshape(NH_, N_, 3); Image.fromarray(img).save(ROOT/"public/flow.png", optimize=True); log("river weirs", len(weirs), "rocks", len(PR["rock"]))
