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
def balustrade(q, qi, z, n, pal, tall=1.05):
    # 透かしの欄干: 笠木・中桟・束柱
    v = lambda r, dz: np.column_stack([r, z+dz])
    for lo, hi in ((0, .16), (.42, .52), (tall-.16, tall)):
        for i in range(n-1): quad(v(q, lo)[i], v(q, lo)[i+1], v(q, hi)[i+1], v(q, hi)[i], pal); quad(v(qi, lo)[i+1], v(qi, lo)[i], v(qi, hi)[i], v(qi, hi)[i+1], pal); quad(v(q, hi)[i], v(q, hi)[i+1], v(qi, hi)[i+1], v(qi, hi)[i], pal)
    d = np.hypot(*np.diff(q, axis=0).T); s = np.concatenate([[0], np.cumsum(d)])
    for t in np.arange(0, s[-1], 1.25 if pal != 8 else 1.6): x = [np.interp(t, s, (q[:, k]+qi[:, k])/2) for k in (0, 1)]; zz = np.interp(t, s, z); post(*x, zz, zz+tall-.02, .15, pal)
def covered(c, a, b, z, n, kind):
    """駅前の屋根付き歩道橋: 木調の床裏・ガラス手すり・茶色の鉄骨と屋根"""
    v = lambda q, dz: np.column_stack([q, z+dz]); F = lambda q, r, dz: [quad(q[i], r[i], r[i+1], q[i+1], dz) for i in range(n-1)]
    for i in range(n-1): deck.extend([[v(a, .07)[i], v(b, .07)[i], v(b, .07)[i+1]], [v(a, .07)[i], v(b, .07)[i+1], v(a, .07)[i+1]]])
    F(v(b, -.5), v(a, -.5), 18)
    for q, s in ((a, 1), (b, -1)):
        F(v(q, -.5), v(q, .15), 4); [F(v(q+(q-c)*.05*j, .02-.17*j), v(q+(q-c)*.05*j, .12-.17*j), 20) for j in range(4)]; F(v(q, .15), v(q, 1.1), 17); m = q+(q-c)/np.linalg.norm(q-c, axis=1)[:, None]*.04; F(v(q, 1.1), v(m, 1.2), 4)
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
_named = {i for i in range(nb) if style[i]}
for i in range(nb):
    if style[i]: continue
    h = zlib.crc32(b"%d" % i) % 997
    if hh_[i] > 13 and area[i] > 330: style[i] = (1, FC.RYOKAN[h % 4], (.2, .15, .1), 3)
    elif shop[i]: style[i] = (7, (.55, .48, .37), (.09, .06, .04), 0) if h % 6 == 0 and hh_[i] < 10 else (0, FC.SHOP[h % 8], [(.12, .1, .09), (.30, .15, .10), (.5, .47, .42)][h % 3], 0)
    elif hh_[i] < 9.5 and area[i] < 260: style[i] = (7, (.56, .50, .40), (.10, .065, .045), 0) if h % 9 == 0 else (10, FC.HOUSE[h % 7], (.16, .12, .1), 0)
    else: style[i] = (0, FC.SHOP[h % 4], (.2, .18, .16), 0)
nF = np.maximum(1, np.floor(np.maximum(hh_, 2.6)/3.05+.3)); lv_ = 0
for e in OB_:      # 階数: OSM の building:levels を優先(階高が不自然になる値は採らず、高さからの推定のまま)
    q_ = e["tags"].get("building:levels", "")
    if e["type"] != "way" or "building" not in e["tags"] or not q_.isdigit() or len(e.get("geometry", [])) < 4: continue
    pg = Polygon(llxy(e)).buffer(0)
    for i in FT.query(pg):
        if pg.intersection(foot[i]).area > .6*foot[i].union(pg).area and 2.35 <= max(hh_[i], 2.6)/int(q_) <= 5.7: lv_ += int(nF[i] != int(q_)); nF[i] = int(q_)
FH = np.maximum(hh_, 2.6)/nF; log("levels from OSM, changed", lv_)
for i in range(nb):      # 一般の建物は同じ色が並ばないように、色みと明るさを棟ごとに散らす
    if i in _named or style[i][0] not in (0, 1, 7, 10): continue
    q_ = lambda k: zlib.crc32(b"%s%d" % (k, i)) % 1000/1000
    t_ = [(1.0, 1.0, .97), (.93, .98, 1.05), (1.06, .98, .90), (.98, 1.0, .98), (1.05, .96, .93), (.90, .93, .96)][int(q_(b"h")*6)]; v_ = .80+.38*q_(b"v"); c_ = np.array(style[i][1])*t_*v_; g_ = c_.mean(); c_ = g_+(c_-g_)*(.45+.8*q_(b"s")); style[i] = (style[i][0], tuple(np.clip(c_, .04, .92).round(3).tolist()), *style[i][2:])
json.dump([[s_[0], *s_[1], *s_[2], int(shop[i]), int(nF[i]), *ROOFC[i]] for i, s_ in enumerate(style)], open(ROOT/"public/facades.json", "w"))
(ROOT/"shots/blist.json").write_text(json.dumps([[i, *[round(float(q), 1) for q in (*cen[i], bl[i, 3]-bl[i, 5], foot[i].area)], style[i][0], [round(float(q), 2) for q in style[i][1]], str(names.get(i, "")), int(shop[i])] for i in range(len(style)) if R.distance(foot[i]) < 60 or abs(cen[i][0]+20) < 260 and abs(cen[i][1]+20) < 160], ensure_ascii=False), encoding="utf-8") if (ROOT/"shots").exists() else None
RX_ = unary_union([R, LOOPL]); SIGN = []; hw = 5.0; arc = 0; NRT = unary_union([street, R])
def yaw(n): return round(float(np.arctan2(n[0], -n[1])), 3)
def sign(text, p, z, n, w, h, st_, off=.18): SIGN.append([text, *v3(*(np.asarray(p)+np.asarray(n)*off), z), yaw(n), round(w, 2), round(h, 2), st_])
def flat(w_):
    i, p0, p1, n, zl, zh, L_, e0, e1 = w_; return (i, p0, p1, n, zl, min(e0, e1), L_, abs(e0-e1) < .4 and zh-min(e0, e1) < .4)
KAI = int(np.hypot(cen[:, 0]+442.6, cen[:, 1]+432.1).argmin())
OFFT = unary_union([LineString(g) for _, t, g, _ in W if t.get('highway') in ('unclassified', 'residential', 'service', 'tertiary', 'secondary')]+[R.difference(TR.buffer(4))])
TRZ = unary_union([R, LOOPL, box(-45, -400, 60, -315)]).buffer(85); shapely.prepare(TRZ); TRN = {i for i in range(nb) if area[i] > 3 and corebox.contains(foot[i].centroid) and TRZ.intersects(foot[i])}      # 立体の縁を付ける棟(trim.py)
front = {}      # 建物 -> 道路に面する最長の壁
for w_ in WP:
    w_ = flat(w_)
    i, p0, p1, n, zl, zh, Lw, lev = w_; s_ = style[i]; mid = (p0+p1)/2; near = RX_.distance(Point(mid))
    if not corebox.contains(Point(mid)): continue
    q = np.array(NRT.interpolate(NRT.project(Point(mid))).coords[0]) if NRT.geom_type != "MultiLineString" else np.array(shapely.ops.nearest_points(NRT, Point(mid))[0].coords[0]); dv = q-mid; dd = np.hypot(*dv); face = dd < 26 and dv@n/max(dd, .1) > .6 and zl < B0[i]+2.5
    if face and zh-zl > 2 and (i not in front or Lw > front[i][6]): front[i] = w_
    if np.isnan(zh): continue
    fl = [B0[i]+k_*FH[i] for k_ in range(1, int(nF[i])+1)]
    if s_[0] == 2 and Lw > 1.5:
        for z in fl:
            if zl+1 < z < zh+.4: prism(p0, p1, n, 0, .75, z-.28, z+.18, 0); prism(p0, p1, n, 0, .55, z-.75, z-.28, 1)
    elif i == KAI and Lw > 5:      # 開雲: 桃色がかった壁・青灰色の柱と床・横格子の手すり・1階は駐車場(Mapillaryの写真で確認)
        g_ = max(zl, float(ground(*(mid+n*.8))[0])); t_ = (p1-p0)/Lw; st = [z for z in fl if zl+1.5 < z < zh-1.2]
        for k_, z in enumerate(st):
            o_ = 1.5; prism(p0, p1, n, 0, o_, z-.3, z+.06, 22)
            if k_ == 0: prism(p0, p1, n, .1, o_-.05, z-1.15, z-.3, 23)
            else:
                for h_ in (.25, .5, .75, 1.0): prism(p0, p1, n, o_-.09, o_-.04, z+h_, z+h_+.05, 4)
        if face and st:
            prism(p0, p1, n, .02, .06, g_-.3, st[0]-1.1, 21)
            for u_ in np.arange(.6, Lw-.3, 6.4): q = p0+t_*u_; prism(q-t_*.45, q+t_*.45, n, 0, 1.35, g_-2.2, st[min(2, len(st)-1)], 22)
            for u_ in np.arange(3.8, Lw-3, 12.8): q = p0+t_*u_; prism(q-t_*2.75, q+t_*2.75, n, .3, 1.2, g_-2, st[0]-.3, 23)
        if lev and zh > bl[i, 3]-1.8: prism(p0, p1, n, 0, 2.0, zh-.35, zh+.02, 22)
    elif s_[0] == 1 and Lw > 4.5:
        for z in fl:
            if zl+1.5 < z < zh-1.2:
                prism(p0, p1, n, 0, 1.35, z-.1, z+.55, 19, z-.02) if s_[3] == 19 else prism(p0, p1, n, 0, 1.0, z-.18, z+.04, 3 if s_[3] != 4 else 10)
                if near < 170 and s_[3] != 19: prism(p0, p1, n, .93, 1.0, z+.04, z+1.05, s_[3])
        if lev and zh > bl[i, 3]-1.5: prism(p0, p1, n, 0, 1.25, zh-.25, zh+.02, 4)
    elif s_[0] in (7,) and Lw > 2 and near < 260:
        for z in fl[:-1]:
            if zl+1 < z < zh-.5: prism(p0, p1, n, 0, .95, z-.1, z+.28, 9, z-.02)
        if lev and i not in TRN: prism(p0, p1, n, 0, .6, zh-.16, zh+.02, 9)
    elif s_[0] == 5 and Lw > 3:
        for z in fl: prism(p0, p1, n, 0, 1.1, z-.14, z+.06, 1)
    elif s_[0] == 3 and Lw > 3 and lev: prism(p0, p1, n, 0, 1.3, zh-.3, zh+.05, 13)
    elif s_[0] == 10 and lev and i not in TRN and Lw > 2.5 and near < 220: prism(p0, p1, n, 0, .45, zh-.14, zh+.02, [9, 4, 10][i % 3])
    elif s_[0] in (0, 6, 8, 11, 12, 14) and lev and i not in TRN and Lw > 2 and near < 220: prism(p0, p1, n, 0, .14, zh-.35, zh+.05, 3 if s_[1][0] > .45 else 10)
    if s_[0] == 13 and Lw > 2 and lev: prism(p0, p1, n, 0, .5, zh-1.05, zh+.08, 28, zh-.95)      # 赤い瓦の軒
    if s_[0] == 12 and lev:      # 屋上の白い格子手すり
        for h_ in (.35, 1.0): prism(p0, p1, n, -.12, -.06, zh+h_, zh+h_+.06, 3)
        for u_ in np.arange(0, Lw, .28): prism(p0+(p1-p0)*u_/Lw, p0+(p1-p0)*min(1, (u_+.05)/Lw), n, -.11, -.07, zh, zh+1.0, 3)
    if s_[0] == 14 and face and Lw > 4: zg_ = float(max(ground(mid[:1]+n[:1]*1.5, mid[1:]+n[1:]*1.5)[0], zl)); prism(p0, p1, n, 0, 2.7, zg_+3.5, zg_+3.56, 7, zg_+2.8); prism(p0, p1, n, 2.68, 2.8, zg_+2.74, zg_+2.86, 3); continue      # 深緑の日よけと白い枠
    # 商店の日よけ・アーケード
    if shop[i] and face and Lw > 2.2 and s_[0] not in (3, 9, 2, 4, 5):
        zg_ = float(max(ground(mid[:1]+n[:1]*1.5, mid[1:]+n[1:]*1.5)[0], zl)); south = n[1] > -.2 and mid[1] < np.interp(mid[0], [-300, 60], [-190, 60]); 
        if zh-zg_ < 3 or Polygon([p0, p1, p1+n*1.7, p0+n*1.7]).intersection(YSTP).area > .02: continue      # 歩道橋の階段・踊り場へ日よけが突き出さないように
        oe_ = LineString([p0+n*(dd-3.75), p1+n*(dd-3.75)]); clr_ = OFFT.distance(oe_) > 3.4 and R.distance(oe_) > 3.6      # 脇道の車道には柱を立てない
        old_ = mid[0] > -78 and south
        if (old_ or mid[0] <= -78 and zlib.crc32(b"c%d" % i) % 5 > 0) and dd > 5 and (old_ or clr_ and TR.distance(Point(mid)) < 11):
            o1 = max(2.9, min(6.4, dd-3.75)); prism(p0, p1, n, 0, o1, zg_+3.4, zg_+3.5, 6 if old_ else 9, zg_+3.38); prism(p0, p1, n, 0, o1, zg_+3.3, zg_+3.36, 0 if old_ else 10); prism(p0, p1, n, o1, o1+.08, zg_+2.98, zg_+3.5+(0 if old_ else .35*(i % 2)), 0 if old_ else 13); [prism(p0+(p1-p0)*t_/Lw-(p1-p0)/Lw*.3, p0+(p1-p0)*t_/Lw+(p1-p0)/Lw*.3, n, o1*.5-.3, o1*.5+.3, zg_+3.2, zg_+3.3, 12) for t_ in np.arange(1.5, Lw-.4, 3)]; arc += 1
            for t_ in np.arange(.4, Lw, 4.5): pp = p0+(p1-p0)*t_/Lw+n*(o1-.15); post(pp[0], pp[1], zg_-.4, zg_+3.36, .12 if old_ else .1, 3 if old_ else 4)
        else: prism(p0, p1, n, 0, min(1.5, max(.5, dd-4)), zg_+3.05, zg_+3.13, 7 if s_[0] == 6 else 13 if s_[0] in (11, 14) else [7, 11, 9, 4, 6, 8][zlib.crc32(b"a%d" % i) % 6], zg_+2.6)
log("arcade", arc, "detail walls", len(DT))
_sw = {}
def SHOPW(i, p0, p1, n):      # 店の建物で、通りか散策路に向いた壁だけを店先にする
    k = (i, *np.round(np.r_[p0, p1], 2))
    if k not in _sw:
        m = (np.asarray(p0)+p1)/2; q = np.array(shapely.ops.nearest_points(NRT, Point(m))[0].coords[0])-m; d = np.hypot(*q); f = front.get(i); _sw[k] = bool(shop[i] and (d < 22 and q@np.asarray(n)/max(d, .1) > .55 or f is not None and np.hypot(*((np.asarray(f[1])+f[2])/2-m)) < .2))
    return _sw[k]
# ---------- 看板 (店名はOSMに登録された名称) ----------
for (x_, y_), tx_, st_, w__, h__, dz_, a_, o_ in [((-66, -82), "マイアミ", 14, 3.0, .8, 1.5, .62, .06), ((-84, -65), "|箱根のお月さま。", 4, 1.0, 3.6, 7.6, .93, .2), ((-84, -65), "箱根の／お月さま。", 21, 2.1, 2.9, 3.0, .86, .25)]:
    i = int(np.hypot(cen[:, 0]-x_, cen[:, 1]-y_).argmin())
    if i in front: q = front[i]; sign(tx_, q[1]+(q[2]-q[1])*a_, B0[i]+FH[i]*(int(nF[i])-1)+.03 if st_ == 14 else q[5]-dz_, q[3], w__, h__, st_, o_)
done = {KAI}      # 開雲の看板は下で柱の間に縦書きで付ける
for (x, y), tx, st_, w_, h_, dz in [((-328, -228), "はつ花本店", 10, 5.2, 1.7, 1.5), ((-328, -228), "はつ花本店", 10, 5.2, 1.7, 1.5), ((-153, -112), "横浜銀行", 9, 4, .8, 1.2), ((-218, -168.5), "さがみ信用金庫", 9, 5, .8, 1.0), ((81, -119), "湯本富士屋ホテル", 9, 13, 1.7, 1.4), ((-343, -288), "吉 池", 8, 6, 2, 1.6), ((-836, -485), "天成園", 9, 7, 2, 1.5), ((-548, -431), "山家荘", 11, 6.5, 2.0, 2.2)]:
    i = int(np.hypot(cen[:, 0]-x, cen[:, 1]-y).argmin()); cd = sorted([flat(q) for q in WP if q[0] == i and q[5] > bl[i, 3]-2.5 and q[6] > w_*.8], key=lambda q: -q[6]*(1.6 if q[3]@(np.array([-300., -195.] if tx[0] == "は" else shapely.ops.nearest_points(R, Point(cen[i]))[0].coords[0])-cen[i]) > 0 else .5))
    for q in cd[:2 if tx[0] == "は" else 1]: sign(tx, (q[1]+q[2])/2, q[5]-dz, q[3], w_, h_, st_, 1.0 if style[i][0] == 7 else .25)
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
gen = ['おみやげ', 'お食事処', '温泉まんじゅう', '喫茶', '甘味処', '和菓子', 'ひもの', 'かまぼこ', '酒', '民芸品', 'そば', 'お休み処']
for i, w_ in front.items():
    if shop[i] and i not in done and style[i][0] not in (2, 3, 9): shopname(gen[zlib.crc32(b'g%d' % i) % len(gen)], *((w_[1]+w_[2])/2), 1)
# 駅舎の駅名: 道路側のいちばん長い壁の上部
sw_ = [w_ for w_ in WP if style[w_[0]][0] == 3 and w_[3]@np.array([.5, -.85]) > .5 and w_[5]-w_[4] > 3]
if sw_:
    w_ = max(sw_, key=lambda q: q[6]); mid = w_[1]*.5+w_[2]*.5; sign("箱根湯本駅", mid, w_[5]-1.9, w_[3], 6.2, 1.25, 9, .1); log("station wall", w_[6], mid.round(), w_[4:6])
# エレベーター塔 (木調ルーバー+ガラス、丸屋根)
for r_ in np.arange(2.8, 7, .4):
    ok_ = [p for a_ in np.arange(0, 6.28, .4) for p in [np.array([12+r_*np.cos(a_), 9+r_*np.sin(a_)])] if not Point(p).buffer(2).intersects(FOOT) and not Point(p).buffer(1.8).intersects(unary_union([d[1] for d in DECKS]))]
    if ok_: break
if ok_:
    x, y = min(ok_, key=lambda p: abs(p[1]-6)); zg_ = float(ground(x, y)[0]); TOWER = Point(x, y); log("tower", x, y)
    [post(x, y, zg_+a__, zg_+b__, 3.0 if p__ == 20 else 2.9, p__) for a__, b__, p__ in ((-.3, .4, 20), (.4, 2.5, 21), (2.5, 4.3, 20), (4.3, 5.7, 21), (5.7, 7.9, 20), (7.9, 9.4, 21), (9.4, 9.9, 20))]; [post(x+a__*1.52, y+b__*1.52, zg_-.3, zg_+10.1, .09, 3) for a__ in (-1, 1) for b__ in (-1, 1)]
    ar_ = np.linspace(-1, 1, 9); [quad([x+u*1.95, y-1.9, zg_+9.95+.95*(1-u*u)], [x+v_*1.95, y-1.9, zg_+9.95+.95*(1-v_*v_)], [x+v_*1.95, y+1.9, zg_+9.95+.95*(1-v_*v_)], [x+u*1.95, y+1.9, zg_+9.95+.95*(1-u*u)], 13) for u, v_ in zip(ar_[:-1], ar_[1:])]; [DT.append(np.array([[[x+u*1.95, y+s__*1.5, zg_+9.9], [x+v_*1.95, y+s__*1.5, zg_+9.95+.95*(1-v_*v_)], [x+u*1.95, y+s__*1.5, zg_+9.95+.95*(1-u*u)]], [[x+u*1.95, y+s__*1.5, zg_+9.9], [x+v_*1.95, y+s__*1.5, zg_+9.9], [x+v_*1.95, y+s__*1.5, zg_+9.95+.95*(1-v_*v_)]]])) or DU.append(np.full((2, 3, 2), [20.5/32, .5])) for u, v_ in zip(ar_[:-1], ar_[1:]) for s__ in (-1, 1)]
# 橋の正面、萬寿福旅館の赤い唐破風
_o, _d = np.array([-335., -219.2]), np.array([-.76, -.65]); _c = [q for q in (flat(q) for q in WP) if q[6] > 4 and q[3]@_d < -.55 and 12 < ((q[1]+q[2])/2-_o)@_d < 50 and abs(np.cross([*((q[1]+q[2])/2-_o), 0], [*_d, 0])[2]) < 6]
if _c:
    q = min(_c, key=lambda w: ((w[1]+w[2])/2-_o)@_d); log('karahafu', q[0], ((q[1]+q[2])/2).round(1), q[3].round(2), round(float(q[6]), 1)); p0, p1, n, Lw = q[1], q[2], q[3], q[6]; tn = (p1-p0)/Lw; m_ = (p0+p1)/2; zg_ = float(ground(*(m_+n*1.5))[0]); us = np.linspace(-1, 1, 17); hz = lambda u: zg_+3.05+1.0*np.exp(-(u*2.1)**2)+.22*u*u
    for u, v_ in zip(us[:-1], us[1:]):
        a_, b_ = m_+tn*u*3.4, m_+tn*v_*3.4
        for dz_, pp_ in ((.3, 9), (.0, 8)): quad([*a_, hz(u)+dz_], [*b_, hz(v_)+dz_], [*(b_+n*2.3), hz(v_)+dz_], [*(a_+n*2.3), hz(u)+dz_], pp_)
        quad([*(a_+n*2.3), hz(u)], [*(b_+n*2.3), hz(v_)], [*(b_+n*2.3), hz(v_)+.32], [*(a_+n*2.3), hz(u)+.32], 8)
    for u in (-2.5, 2.5): pp_ = m_+tn*u+n*1.9; post(*pp_, zg_-.3, zg_+3.1, .24, 4)
    prism(m_-tn*2.4, m_+tn*2.4, n, .02, .1, zg_-.2, zg_+2.7, 12); [prism(m_+tn*u, m_+tn*(u+.1), n, .1, .2, zg_-.2, zg_+2.7, 1) for u in np.arange(-2.4, 2.4, .6)]; [prism(m_-tn*2.4, m_+tn*2.4, n, .1, .17, zg_+z_, zg_+z_+.07, 1) for z_ in (.7, 1.9, 2.6)]
    sign("萬寿福旅館", m_, zg_+2.95, n, 2.6, .5, 8, 1.95)
# 駅の南西側、切妻の玄関: 階段口・深い軒・駅名・時計・腰壁
_c = [q for q in (flat(q) for q in WP) if 6 < q[6] < 11 and q[3]@np.array([-.66, -.75]) > .95 and np.hypot(*((q[1]+q[2])/2-np.array([-47.5, -21.6]))) < 3]
if _c:
    q = _c[0]; p0, p1, n, Lw = q[1], q[2], q[3], q[6]; tn = (p1-p0)/Lw; m_ = (p0+p1)/2; zg_ = float(ground(*(m_+n*1.5))[0]); log("station gate", m_.round(1), round(float(Lw), 1), round(zg_, 1)); P_ = lambda u, o, z: [*(m_+tn*u+n*o), z]; hw = Lw/2+.7; za_, zm_ = 6.45, 8.2
    for sg in (-1, 1):
        A_, B_, C_, D_ = P_(sg*hw, 1.5, za_), P_(0, 1.5, zm_), P_(0, -.3, zm_), P_(sg*hw, -.3, za_); up = lambda r, d: [r[0], r[1], r[2]+d]
        quad(up(A_, .1), up(B_, .1), up(C_, .1), up(D_, .1), 13); quad(A_, B_, C_, D_, 12); quad(A_, B_, up(B_, .32), up(A_, .32), 13); quad(D_, A_, up(A_, .1), up(D_, .1), 13)
    prism(m_-tn*2.65, m_+tn*2.65, n, .02, .22, zg_+4.2, zg_+4.45, 4)      # 中の階段が見える開口 (hall.py)
    for u in (-2.65, 2.53): prism(m_+tn*u, m_+tn*(u+.12), n, -.1, .2, zg_-.3, zg_+4.2, 4)
    prism(m_-tn*2.45, m_+tn*2.45, n, .1, .34, zg_+3.55, zg_+4.05, 3); prism(m_-tn*3.95, m_-tn*2.75, n, .1, 1.7, zg_-.3, zg_+1.35, 12); prism(m_-tn*3.95, m_-tn*2.75, n, 1.7, 1.78, zg_-.3, zg_+1.35, 6)
    prism(m_-tn*3.4, m_+tn*3.4, n, .02, .1, zg_+4.45, zg_+6.45, 12)
    sign("箱根湯本駅", m_, zg_+5.35, n, 4.2, .85, 9, .16)
    q_ = m_+n*3.2+tn*1.2; post(*q_, zg_-.2, zg_+3.6, .11, 4)       # 時計
    r_ = np.linspace(0, 2*np.pi, 17); cz = zg_+4.0
    for o_, R_, pp_ in ((.05, .44, 4), (.08, .38, 3)):
        for e_ in (1, -1):
            for a1, a2 in zip(r_[:-1:2], r_[2::2]):
                am = (a1+a2)/2; f_ = lambda a_: [*(q_+tn*np.cos(a_)*R_+n*e_*o_), cz+np.sin(a_)*R_]; quad([*(q_+n*e_*o_), cz], f_(a1), f_(am), f_(a2), pp_)
    for e_ in (1, -1):
        for a_, l_ in ((np.pi/2+.9, .2), (np.pi/2-.55, .3)):
            t_ = tn*np.cos(a_); w_ = tn*np.sin(a_)*.02; b_ = q_+n*e_*.1; quad([*(b_-w_), cz], [*(b_+w_), cz+.02], [*(b_+w_+t_*l_), cz+np.sin(a_)*l_+.02], [*(b_-w_+t_*l_), cz+np.sin(a_)*l_], 4)
for (x, y), nx_, tx, st_, w__, h__, o__ in (((-442.6, -432.1), (-.16, .99), "|箱根路 開雲", 9, .5, 1.9, 1.24), ((-495.1, -442.), (1., .08), "紗ら", 12, 5.0, 2.0, .3)):      # 写真で確認した看板
    i = int(np.hypot(cen[:, 0]-x, cen[:, 1]-y).argmin()); q = max((w_ for w_ in WP if w_[0] == i and w_[3]@np.array(nx_) > .9 and w_[4] < bl[i, 2]+3), key=lambda w_: w_[6] if tx[0] == '|' else w_[1][1]); t_ = (q[2]-q[1])/q[6]
    if tx[0] == "|": u_ = 3.8+12.8*2; sign(tx, q[1]+t_*u_, B0[i]+1.0, q[3], w__, h__, st_, o__)
    else: prism(q[1], q[2], q[3], 0, .2, q[5]-3.0, q[5]-.3, 0); sign(tx, (q[1]+q[2])/2, q[5]-1.65, q[3], w__, h__, st_, o__)
_sg = lambda k, u, v, z: (lambda c, a: (c[0]+u*np.cos(a)-v*np.sin(a), c[1]+u*np.sin(a)+v*np.cos(a), float(np.ravel(ground(c[0], c[1]))[0])+z, (np.sin(a), -np.cos(a))))(SJ[k], np.radians(SJ[k][2]))      # 早雲寺の額・石柱・門札
for k, u, v, z, tx, w__, h__, st_ in (("gate", 0, -.61, 3.62, "金湯山", 1.5, .46, 13), ("tgate", -2.95, -1.88, 1.6, "|早雲禅寺", .3, 1.7, 9), ("tgate", 1.75, -.24, 1.75, "|早雲寺", .2, 1.1, 9)): x_, y_, z_, n_ = _sg(k, u, v, z); sign(tx, (x_, y_), z_, n_, w__, h__, st_, .012)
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
exec(open(ROOT/"scripts/street.py", encoding="utf-8").read())
exec(open(ROOT/'scripts/trim.py', encoding='utf-8').read())
DT, DU = np.concatenate(DT), np.concatenate(DU); gl_ = abs(DU[:, 0, 0]*32-17.5) < .4; put("detail", DT[~gl_], DU[~gl_]); put("glass", DT[gl_], DU[gl_]); json.dump(kg_sign(SIGN), open(ROOT/"public/signs.json", "w", encoding="utf-8"), ensure_ascii=False); log("signs", len(SIGN), {k_: sum(1 for s_ in style if s_[0] == k_) for k_ in range(11)})
