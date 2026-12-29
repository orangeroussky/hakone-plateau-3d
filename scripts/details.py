# build_geometry.py から読み込まれる。色番号: 0クリーム帯 1黒ルーバー 2木 3白 4濃茶鉄骨 5ガラス 6青トタン 7緑日よけ 8赤 9茶瓦 10コンクリ 11橙日よけ 12暖色照明 13青灰の金属屋根 14駅ベージュ 15石 16月
def quad(a, b, c, d, pal, v=((0, 0), (1, 0), (1, 1), (0, 1))):
    a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d)); DT.append(np.array([[a, b, c], [a, c, d]])); DU.append(np.array([[[(pal+.5)/32, v[i][1]] for i in t] for t in ((0, 1, 2), (0, 2, 3))]))
def prism(p0, p1, n, o0, o1, z0, z1, pal, z1out=None):
    """壁 p0-p1 から外向き n に o0..o1 張り出す箱。z1out で上面を外へ傾ける"""
    p0, p1, n = (np.asarray(q, float) for q in (p0, p1, n)); zo = z1 if z1out is None else z1out; dz = zo-z1
    P = lambda p, o, z: [*(p+n*o), z]
    A, B_, C, D_ = P(p0, o0, z0), P(p1, o0, z0), P(p1, o1, z0+dz), P(p0, o1, z0+dz); a, b, c, d = P(p0, o0, z1), P(p1, o0, z1), P(p1, o1, zo), P(p0, o1, zo)
    quad(D_, C, c, d, pal); quad(a, b, c, d, pal); quad(A, D_, C, B_, pal); quad(D_, A, a, d, pal); quad(B_, C, c, b, pal)
def post(x, y, z0, z1, w, pal):
    prism((x-w/2, y-w/2), (x+w/2, y-w/2), (0, 1), 0, w, z0, z1, pal); prism((x-w/2, y+w/2), (x+w/2, y+w/2), (0, -1), 0, w, z0, z1, pal)
def covered(c, a, b, z, n, kind):
    """駅前の屋根付き歩道橋: 木調の床裏・ガラス手すり・茶色の鉄骨と屋根"""
    v = lambda q, dz: np.column_stack([q, z+dz]); F = lambda q, r, dz: [quad(q[i], r[i], r[i+1], q[i+1], dz) for i in range(n-1)]
    for i in range(n-1): deck.extend([[v(a, .07)[i], v(b, .07)[i], v(b, .07)[i+1]], [v(a, .07)[i], v(b, .07)[i+1], v(a, .07)[i+1]]])
    F(v(b, -.45), v(a, -.45), 2)
    for q, s in ((a, 1), (b, -1)):
        F(v(q, -.45), v(q, .15), 14); F(v(q, .15), v(q, 1.1), 17); m = q+(q-c)/np.linalg.norm(q-c, axis=1)[:, None]*.04; F(v(q, 1.1), v(m, 1.2), 4)
        for i in range(0, n, 1 if kind != "steps" else 2): post(q[i, 0], q[i, 1], z[i]-.4, z[i]+2.75, .13, 4)
    o = lambda q: q+(q-c)*.18
    F(v(o(a), 2.75), v(o(b), 2.75), 4); F(v(o(b), 2.68), v(o(a), 2.68), 12 if kind != "steps" else 4)
    if kind != "steps":
        for i in range(1, n-1, 3):
            gz = ground(c[i:i+1, 0], c[i:i+1, 1])[0]
            if not ROAD.buffer(-1.2).contains(Point(c[i])): post(c[i, 0], c[i, 1], gz-.3, z[i]-.4, .5, 4)
#==PART2
# ---------- 建物ごとの外観 ----------
import importlib.util as _iu
_s = _iu.spec_from_file_location("facades", ROOT/"scripts/facades.py"); FC = _iu.module_from_spec(_s); _s.loader.exec_module(FC)
OB_ = json.load(open(DATA/"osm_bldg.json", encoding="utf-8"))["elements"]; nb = len(foot); area = bl[:, 4]; B0 = np.array(ZB); hh_ = bl[:, 3]-B0; style = [None]*nb; names = {}
FT = shapely.STRtree(foot); cen = np.array([[f.centroid.x, f.centroid.y] for f in foot])
def llxy(e): return np.array(fwd(np.array([p["lat"] for p in e["geometry"]]), np.array([p["lon"] for p in e["geometry"]]))).T
for e in OB_:
    t = e["tags"]; nm = t.get("name")
    if not nm or e["type"] != "way" or "building" not in t or len(e.get("geometry", [])) < 4: continue
    pg = Polygon(llxy(e)).buffer(0); hit = [(pg.intersection(foot[i]).area, i) for i in FT.query(pg)]; hit = [(a_, i) for a_, i in hit if a_ > .35*min(foot[i].area, pg.area)]
    for a_, i in hit:
        if nm in FC.NAMED: style[i] = FC.NAMED[nm]
    if hit: names[max(hit)[1]] = nm
# 紗らの敷地: 玄関棟(道路側の低い棟)も同じ意匠
for i in range(nb):
    if style[i] is None and min(np.hypot(*(cen[i]-q)) for q in ((-513.5, -429.4), (-505.7, -450.5), (-526.5, -442.8), (-527.7, -425.4))) < 2: style[i] = FC.NAMED["月の宿 紗ら"]
TR = unary_union([LineString(g) for _, t, g, _ in W if t.get("highway") in ("trunk",) and not t.get("tunnel")]).intersection(corebox); street = TR.intersection(box(-330, -190, 60, 60))
for (x, y), v in FC.AT:
    i = int(np.hypot(cen[:, 0]-x, cen[:, 1]-y).argmin())
    if np.hypot(*(cen[i]-[x, y])) < 6 and (style[i] is None or style[i][0] != 3): style[i] = v
    else: log("no match", x, y, cen[i].round())
# 特急ホームの連続アーチ屋根: 線路の真上に載る駅の東側の棟
rl = rail.buffer(2.5); plat = [i for i in range(nb) if -10 < cen[i][0] < 190 and 15 < cen[i][1] < 130 and area[i] > 80 and foot[i].intersection(rl).area > .12*area[i] and (style[i] is None or style[i][0] != 3)]
for i in plat: style[i] = (9, (.74, .73, .68), (.05, .05, .055), 0)
log("platform", [(i, cen[i].round().tolist(), round(area[i]), round(hh_[i], 1)) for i in plat], "station", [i for i in range(nb) if style[i] and style[i][0] == 3])
shop = np.array([f.distance(street) < 17 for f in foot])
for i in range(nb):
    if style[i]: continue
    h = zlib.crc32(b"%d" % i) % 997
    if hh_[i] > 13 and area[i] > 330: style[i] = (1, FC.RYOKAN[h % 4], (.2, .15, .1), 3)
    elif shop[i]: style[i] = (7, (.55, .48, .37), (.09, .06, .04), 0) if h % 6 == 0 and hh_[i] < 10 else (0, FC.SHOP[h % 8], [(.12, .1, .09), (.30, .15, .10), (.5, .47, .42)][h % 3], 0)
    elif hh_[i] < 9.5 and area[i] < 260: style[i] = (7, (.56, .50, .40), (.10, .065, .045), 0) if h % 9 == 0 else (10, FC.HOUSE[h % 7], (.16, .12, .1), 0)
    else: style[i] = (0, FC.SHOP[h % 4], (.2, .18, .16), 0)
json.dump([[s_[0], *s_[1], *s_[2], int(shop[i])] for i, s_ in enumerate(style)], open(ROOT/"public/facades.json", "w"))
nF = np.maximum(1, np.floor(np.maximum(hh_, 2.6)/3.05+.3)); FH = np.maximum(hh_, 2.6)/nF
SIGN = []; hw = 5.0; arc = 0; NRT = unary_union([street, R])
def yaw(n): return round(float(np.arctan2(n[0], -n[1])), 3)
def sign(text, p, z, n, w, h, st_, off=.18): SIGN.append([text, *v3(*(np.asarray(p)+np.asarray(n)*off), z), yaw(n), round(w, 2), round(h, 2), st_])
def flat(w_):
    i, p0, p1, n, zl, zh, L_, e0, e1 = w_; return (i, p0, p1, n, zl, min(e0, e1), L_, abs(e0-e1) < .4 and zh-min(e0, e1) < .4)
front = {}      # 建物 -> 道路に面する最長の壁
for w_ in WP:
    w_ = flat(w_)
    i, p0, p1, n, zl, zh, Lw, lev = w_; s_ = style[i]; mid = (p0+p1)/2; near = R.distance(Point(mid))
    if not corebox.contains(Point(mid)): continue
    q = np.array(NRT.interpolate(NRT.project(Point(mid))).coords[0]) if NRT.geom_type != "MultiLineString" else np.array(shapely.ops.nearest_points(NRT, Point(mid))[0].coords[0]); dv = q-mid; dd = np.hypot(*dv); face = dd < 26 and dv@n/max(dd, .1) > .6 and zl < B0[i]+2.5
    if face and zh-zl > 2 and (i not in front or Lw > front[i][6]): front[i] = w_
    if np.isnan(zh): continue
    fl = [B0[i]+k_*FH[i] for k_ in range(1, int(nF[i])+1)]
    if s_[0] == 2 and Lw > 1.5:
        for z in fl:
            if zl+1 < z < zh+.4: prism(p0, p1, n, 0, .75, z-.28, z+.18, 0); prism(p0, p1, n, 0, .55, z-.75, z-.28, 1)
    elif s_[0] == 1 and Lw > 4.5:
        for z in fl:
            if zl+1.5 < z < zh-1.2:
                prism(p0, p1, n, 0, 1.0, z-.18, z+.04, 3 if s_[3] != 4 else 10)
                if near < 170: prism(p0, p1, n, .93, 1.0, z+.04, z+1.05, s_[3])
        if lev and zh > bl[i, 3]-1.5: prism(p0, p1, n, 0, 1.25, zh-.25, zh+.02, 4)
    elif s_[0] in (7,) and Lw > 2 and near < 260:
        for z in fl[:-1]:
            if zl+1 < z < zh-.5: prism(p0, p1, n, 0, .95, z-.1, z+.28, 9, z-.02)
        if lev: prism(p0, p1, n, 0, .6, zh-.16, zh+.02, 9)
    elif s_[0] == 5 and Lw > 3:
        for z in fl: prism(p0, p1, n, 0, 1.1, z-.14, z+.06, 1)
    elif s_[0] == 3 and Lw > 3 and lev: prism(p0, p1, n, 0, 1.3, zh-.3, zh+.05, 13)
    elif s_[0] == 10 and lev and Lw > 2.5 and near < 220: prism(p0, p1, n, 0, .45, zh-.14, zh+.02, [9, 4, 10][i % 3])
    elif s_[0] in (0, 6, 8) and lev and Lw > 2 and near < 220: prism(p0, p1, n, 0, .14, zh-.35, zh+.05, 3 if s_[1][0] > .45 else 10)
    # 商店の日よけ・アーケード
    if shop[i] and face and Lw > 2.2 and s_[0] not in (3, 9, 2, 4, 5):
        zg_ = float(max(ground(mid[:1]+n[:1]*1.5, mid[1:]+n[1:]*1.5)[0], zl)); south = n[1] > -.2 and mid[1] < np.interp(mid[0], [-300, 60], [-190, 60]); 
        if zh-zg_ < 3: continue
        if south and mid[0] > -78 and dd > 5:
            o1 = max(2.9, min(3.3, dd-3.3)); prism(p0, p1, n, 0, o1, zg_+3.35, zg_+3.5, 6, zg_+3.38); prism(p0, p1, n, o1, o1+.08, zg_+2.98, zg_+3.5, 0); prism(p0, p1, n, .3, o1-.3, zg_+3.27, zg_+3.31, 12); arc += 1
            for t_ in np.arange(.4, Lw, 4.5): pp = p0+(p1-p0)*t_/Lw+n*(o1-.15); post(pp[0], pp[1], zg_-.4, zg_+3.36, .12, 3)
        else: prism(p0, p1, n, 0, min(1.5, max(.5, dd-4)), zg_+3.05, zg_+3.13, 7 if s_[0] == 6 else [7, 11, 9, 4, 6, 8][zlib.crc32(b"a%d" % i) % 6], zg_+2.6)
log("arcade", arc, "detail walls", len(DT))
# ---------- 看板 (店名はOSMに登録された名称) ----------
done = set()
for (x, y), tx, st_, w_, h_, dz in [((-317, -236), "はつ花本店", 10, 5.2, 1.7, 1.5), ((-317, -236), "はつ花本店", 10, 5.2, 1.7, 1.5), ((-153, -112), "横浜銀行", 9, 4, .8, 1.2), ((-231, -165), "さがみ信用金庫", 9, 5, .8, 1.0), ((81, -119), "湯本富士屋ホテル", 9, 13, 1.7, 1.4), ((-343, -288), "吉 池", 8, 6, 2, 1.6), ((-836, -485), "天成園", 9, 7, 2, 1.5), ((-454, -438), "箱根路 開雲", 9, 6, 1.0, 1.3)]:
    i = int(np.hypot(cen[:, 0]-x, cen[:, 1]-y).argmin()); cd = sorted([flat(q) for q in WP if q[0] == i and q[5] > bl[i, 3]-2.5 and q[6] > w_*.8], key=lambda q: -q[6]*(1.6 if q[3]@(np.array([-300., -195.] if tx[0] == "は" else shapely.ops.nearest_points(R, Point(cen[i]))[0].coords[0])-cen[i]) > 0 else .5))
    for q in cd[:2 if tx[0] == "は" else 1]: sign(tx, (q[1]+q[2])/2, q[5]-dz, q[3], w_, h_, st_, .25)
    done.add(i); log("big sign", tx, len(cd))
def shopname(nm, x, y, d_=22):
    c_ = [(foot[i].distance(Point(x, y)), i) for i in front if i not in done and style[i][0] not in (2, 3, 9)]; c_ = [q for q in c_ if q[0] < d_]
    if not c_ or len(nm) > 14 or not any(ord(ch) > 0x3000 for ch in nm): return
    i = min(c_)[1]; _, p0, p1, n, zl, zh, Lw, _l = front[i]; done.add(i); mid = (p0+p1)/2; zg_ = max(float(ground(mid[:1]+n[:1], mid[1:]+n[1:])[0]), zl); h_ = zlib.crc32(nm.encode())
    w = min(Lw*.72, len(nm)*.72, 6); z = zg_+4.15
    if w > 1.2 and zh > z+.5: sign(nm, mid, z, n, w, min(.85, w/len(nm)*1.45), h_ % 5)
    if zh-zg_ > 7 and h_ % 2 and Lw > 3:       # 突き出し看板
        tn = (p1-p0)/Lw; pp = p0+tn*.6; k_ = min(len(nm)*.55, 4)
        for sg in (1, -1): sign("|"+nm, pp+n*.75, zg_+5.2+k_/2, tn*sg, .62, k_, (h_//7) % 5, .09)
        c0 = pp+n*.42; prism(c0-tn*.07, c0+tn*.07, n, 0, .68, zg_+5.2, zg_+5.2+k_, 3)
for i, nm in names.items():
    if i in front and style[i][0] not in (3, 2, 9): shopname(nm, *cen[i], 3)
for e in OB_:
    if e["type"] == "node" and e["tags"].get("name") and ("shop" in e["tags"] or e["tags"].get("amenity") in ("cafe", "restaurant", "bank", "pharmacy")): shopname(e["tags"]["name"], *fwd(e["lat"], e["lon"]))
# 駅舎の駅名: 道路側のいちばん長い壁の上部
sw_ = [w_ for w_ in WP if style[w_[0]][0] == 3 and w_[3]@np.array([.5, -.85]) > .5 and w_[5]-w_[4] > 3]
if sw_:
    w_ = max(sw_, key=lambda q: q[6]); mid = w_[1]*.5+w_[2]*.5; sign("箱根湯本駅", mid, w_[5]-1.9, w_[3], 6.2, 1.25, 9, .1); log("station wall", w_[6], mid.round(), w_[4:6])
# エレベーター塔 (木調ルーバー+ガラス、丸屋根)
for r_ in np.arange(2.8, 7, .4):
    ok_ = [p for a_ in np.arange(0, 6.28, .4) for p in [np.array([12+r_*np.cos(a_), 9+r_*np.sin(a_)])] if not Point(p).buffer(2).intersects(FOOT) and not Point(p).buffer(1.8).intersects(unary_union([d[1] for d in DECKS]))]
    if ok_: break
if ok_:
    x, y = min(ok_, key=lambda p: abs(p[1]-6)); zg_ = float(ground(x, y)[0]); log("tower", x, y)
    for k_ in range(6): post(x, y, zg_+k_*1.65-.3*(k_ == 0), zg_+k_*1.65+1.0, 3.0, 2); post(x, y, zg_+k_*1.65+1.0, zg_+k_*1.65+1.65, 2.94, 5)
    prism((x-1.8, y-1.8), (x+1.8, y-1.8), (0, 1), 0, 1.8, zg_+9.9, zg_+10.0, 13, zg_+10.7); prism((x-1.8, y+1.8), (x+1.8, y+1.8), (0, -1), 0, 1.8, zg_+9.9, zg_+10.0, 13, zg_+10.7)
# 紗らの玄関: 黒い門構え・木の壁・丸い月あかり
gw_ = [w_ for w_ in WP if w_[0] == gi and w_[6] > 5 and w_[3][1] > .7 and w_[4] < bl[gi, 2]+3]
if gw_:
    w_ = max(gw_, key=lambda q: ((q[1]+q[2])/2)[1]*1.0+q[6]*.1); _, p0, p1, n, zl, zh, Lw = w_[:7]; tn = (p1-p0)/Lw; m_ = (p0+p1)/2; zg_ = float(ground(*(m_+n*1.2))[0]); a_, b_ = m_-tn*3.1, m_+tn*3.1; log("gate", m_.round(), "L", Lw, "h", zh-zg_)
    prism(a_-tn*.55, a_, n, 0, 1.5, zg_-.4, zg_+3.1, 1); prism(b_, b_+tn*.55, n, 0, 1.5, zg_-.4, zg_+3.1, 1); prism(a_-tn*.55, b_+tn*.55, n, 0, 1.6, zg_+3.1, zg_+3.65, 1)
    prism(a_, b_, n, 0, .12, zg_-.3, zg_+3.1, 12); prism(a_+tn*.2, a_+tn*2.6, n, .12, .2, zg_+.1, zg_+3.0, 2)
    for t_ in np.arange(.5, 3.0, .32): prism(m_+tn*t_, m_+tn*(t_+.06), n, .12, .2, zg_-.2, zg_+2.6, 1)
    for z_ in (.0, .65, 1.3, 1.95, 2.6): prism(m_+tn*.45, m_+tn*3.05, n, .12, .19, zg_+z_, zg_+z_+.07, 1)
    cc = m_-tn*1.7; ang = np.linspace(0, 2*np.pi, 25); ring_ = [np.array([*(cc+tn*.8*np.cos(t)+n*.26), zg_+1.75+.8*np.sin(t)]) for t in ang]; ce = np.array([*(cc+n*.26), zg_+1.75]); fx = np.cross(np.append(tn, 0), [0, 0, 1])@np.append(n, 0) > 0
    for q, r_ in zip(ring_[:-1], ring_[1:]): DT.append(np.array([[ce, q, r_] if fx else [ce, r_, q]])); DU.append(np.full((1, 3, 2), [16.5/32, .5]))
    prism(b_+tn*.6, p1, n, .1, .35, zg_-.3, zg_+2.6, 1) if (p1-b_)@tn > 1.5 else None; prism(p0, a_-tn*.6, n, .1, .9, zg_-.3, zg_+.9, 15) if (a_-p0)@tn > 1.5 else None
    sign("|月の宿 紗ら", a_-tn*.27, zg_+1.9, n, .42, 2.0, 8, 1.56)
DT, DU = np.concatenate(DT), np.concatenate(DU); gl_ = DU[:, 0, 0] > 17/32; put("detail", DT[~gl_], DU[~gl_]); put("glass", DT[gl_], DU[gl_]); json.dump(SIGN, open(ROOT/"public/signs.json", "w", encoding="utf-8"), ensure_ascii=False); log("signs", len(SIGN), {k_: sum(1 for s_ in style if s_[0] == k_) for k_ in range(11)})
