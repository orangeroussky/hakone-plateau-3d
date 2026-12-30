# 建物の裏手と脇道: 勝手口・プロパンボンベ・瓶ケース・ごみ容器・排気ダクト。実物の位置は不明なので推定 (street.py の最後に実行)
rb_ = np.random.default_rng(23); _wn = np.array([[w[0], -w[2], w[1], w[4], w[5]] for w in WIN]); _bz = unary_union([FCLEAR, TKC]).buffer(.5); shapely.prepare(_bz); BK = {k: [] for k in ("bdoor", "lpg", "crate", "pbin", "hoodd")}
_old = np.array([[a[0], -a[2], a[1]] for k in ("ac", "meter", "stall", "vend", "plant", "bench", "board", "pipev") for a in PR.get(k, [])]); _ways = unary_union([ROAD, RX.buffer(1.1)]); shapely.prepare(_ways); _ft = shapely.STRtree(foot); _KEEP = Point(-10, -318).buffer(75); _fb = FOOT.buffer(-.02); shapely.prepare(_fb); shapely.prepare(WATER); shapely.prepare(OFFT); shapely.prepare(RX); shapely.prepare(LOOPL)
_bg = lambda c, w: ground(np.concatenate([c-_T*w/2, c+_T*w/2])[:, 0], np.concatenate([c-_T*w/2, c+_T*w/2])[:, 1]).reshape(2, -1)
for w_ in WP:
    i, p0, p1, n_, zl, zh, Lw, e0_, e1_ = w_[:9]; S_ = style[i][0]
    if S_ in (2, 3, 4, 9) or Lw < 2 or min(e0_, e1_)-zl < 2.5 or not corebox.contains(Point(p0)) or SHOPW(i, p0, p1, n_): continue
    if i in front and np.hypot(*(np.asarray(front[i][1])-p0)) < .1 and np.hypot(*(np.asarray(front[i][2])-p1)) < .1: continue      # 正面には置かない
    m_ = (p0+p1)/2; dw = min(RX.distance(Point(m_)), OFFT.distance(Point(m_)), LOOPL.distance(Point(m_)))
    if dw > 48 or _KEEP.contains(Point(m_)): continue
    t_ = (p1-p0)/Lw; nr = _wn[np.abs((_wn[:, :2]-m_)@n_) < .35] if len(_wn) else _wn; us = (nr[:, :2]-p0)@t_; nr = nr[(us > -2)&(us < Lw+2)]; us = (nr[:, :2]-p0)@t_
    od = _old[np.abs((_old[:, :2]-m_)@n_-.2) < .6]; ou = (od[:, :2]-p0)@t_; used = []; yw = face_(n_); _T = t_
    def slot(w, h, d, z=0.):      # 窓・既存の設備・道をよけた空き
        c = np.arange(w/2+.25, Lw-w/2-.2, .22); rb_.shuffle(c)
        if not len(c): return None
        G_ = _bg(p0+t_*c[:, None]+n_*.35, w); ok_ = (np.ptp(G_, axis=0) < .22)
        for u, zz in zip(c[ok_], G_.max(0)[ok_].astype(float)):
            q = p0+t_*u
            if zz < zl-.4 or zz > zl+2 or zz+z+h > min(e0_, e1_)-.15: continue
            if ((np.abs(us-u) < nr[:, 3]/2+w/2+.08)&(nr[:, 2]-nr[:, 4]/2 < zz+z+h+.05)&(nr[:, 2]+nr[:, 4]/2 > zz+z)).any() or any(abs(u-a) < (w+b)/2+.1 for a, b in used) or ((np.abs(ou-u) < w/2+.55)&(od[:, 2] < zz+z+h)&(od[:, 2] > zz+z-1.4)).any(): continue
            r = Polygon([q-t_*w/2+n_*.05, q+t_*w/2+n_*.05, q+t_*w/2+n_*d, q-t_*w/2+n_*d])
            cl = Polygon([q-t_*w/2+n_*.06, q+t_*w/2+n_*.06, q+t_*w/2+n_*1.3, q-t_*w/2+n_*1.3])      # 人が通れる空きがあること
            if _fb.intersects(cl) or any(foot[j].intersects(cl) for j in _ft.query(cl)) or _ways.intersects(r) or _bz.intersects(r) or WATER.intersects(r): continue
            used.append((u, w)); return q, zz
        return None
    eat = shop[i] and rb_.random() < .75
    for k, w, h, d, z, pr in (("bdoor", 1.25, 2.4, .7, 0, .62), ("lpg", 1.1, 1.7, .6, 0, .42 if not eat else .6), ("hoodd", .6, 2.5, .6, 2.25, .5 if eat else 0), ("crate", 1.05, 1., .55, 0, .45 if eat else .06), ("pbin", 1.4, 1.4, .6, 0, .45 if eat else .14)):
        if rb_.random() < pr and (s := slot(w, h, d, z)): prop(k, s[0]+n_*.02, s[1]+z, yw, int(rb_.integers(0, 4))); BK[k].append(i)
log("backs", {k: len(v) for k, v in BK.items()})
# 店の建物のうち、通りに面していない壁は店先にしない(対応表に「裏」の行を足して番号を振り替える)
_wt = OUT["wall_p"].reshape(-1, 3, 3).astype(float); _wx = OUT["wall_uv3"].reshape(-1, 3, 2); _wi = np.floor(_wx[:, 0, 0]*2048).astype(int); _fj = json.load(open(ROOT/"public/facades.json")); _nf = len(_fj); _cnt_b = 0
for i in np.flatnonzero(shop):
    k = np.flatnonzero(_wi == i)
    if not len(k): continue
    sh_w = np.zeros(len(k), bool); c = _wt[k].mean(1)
    for q in WP:
        if q[0] == i and SHOPW(i, q[1], q[2], q[3]): u = (c[:, :2]-q[1])@((q[2]-q[1])/q[6]); sh_w |= (np.abs((c[:, :2]-q[1])@q[3]) < .06)&(u > -.05)&(u < q[6]+.05)
    if sh_w.all(): continue
    f = list(_fj[i]); f[7] = 0; _fj.append(f); _wx[k[~sh_w], :, 0] = (len(_fj)-.5)/2048; _cnt_b += int((~sh_w).sum())
OUT["wall_uv3"] = _wx.reshape(-1, 3, 2); assert len(_fj) < 2048; json.dump(_fj, open(ROOT/"public/facades.json", "w")); log("shop backs", len(_fj)-_nf, "tris", _cnt_b)
# 脇道の道端: コンクリートぶたの側溝(所々グレーチング)と電柱・電線。位置は推定
_al = OFFT.difference(RX.buffer(7)).difference(TR.buffer(9)).difference(_KEEP).intersection(unary_union([RX, LOOPL]).buffer(80)); _no = unary_union([FOOT, RX.buffer(1.5), WATER.buffer(.5), _bz, LOOPL.buffer(1.5)]); shapely.prepare(_no); _wb = unary_union([WATER.buffer(9), dk.buffer(2.5)]); shapely.prepare(_wb); ng_ = 0; GUT = []; _GP = []
_ed = ROAD.boundary.intersection(_al.buffer(4.6)).difference(unary_union([RX.buffer(6), TR.buffer(8), TKS.buffer(3)]))
for ln in shapely.get_parts(shapely.line_merge(_ed) if _ed.geom_type == "MultiLineString" else _ed):
    if ln.geom_type != "LineString" or ln.length < 5: continue
    s_ = np.arange(0, ln.length, .62); P_ = shapely.get_coordinates(shapely.line_interpolate_point(ln, s_)); 
    if len(P_) < 6: continue
    d_ = np.gradient(P_, axis=0); d_ /= np.maximum(np.hypot(*d_.T), 1e-6)[:, None]; N_ = np.column_stack([-d_[:, 1], d_[:, 0]]); out = ~shapely.contains_xy(ROAD, *(P_+N_*.12).T); N_[~out] *= -1
    if np.median((N_[1:]*N_[:-1]).sum(1)) < .5: continue
    A_, B_ = P_-N_*.03, P_+N_*.36; za = np.asarray(surface(*(P_-N_*.1).T), float)+.022; zb = np.maximum(np.asarray(ground(*B_.T), float)+.02, za-.04); bad = shapely.contains_xy(_no, *B_.T) | shapely.contains_xy(_wb, *B_.T) | shapely.contains_xy(ROAD, *B_.T) | (np.abs(zb-za) > .22)
    for k in range(len(P_)-1):
        if bad[k] or bad[k+1] or N_[k]@N_[k+1] < .8 or abs(za[k+1]-za[k]) > .25: continue
        g_ = (k+ng_) % 17 == 0; f = .97; Z = [np.r_[A_[k], za[k]], np.r_[A_[k]*(1-f)+A_[k+1]*f, za[k]*(1-f)+za[k+1]*f], np.r_[B_[k]*(1-f)+B_[k+1]*f, zb[k]*(1-f)+zb[k+1]*f], np.r_[B_[k], zb[k]]]
        if (Z[1]-Z[0])[0]*(Z[3]-Z[0])[1]-(Z[1]-Z[0])[1]*(Z[3]-Z[0])[0] < 0: Z = Z[::-1]
        quad(*Z, 1 if g_ else 29); quad(Z[3]-[0, 0, .12], Z[2]-[0, 0, .12], Z[2], Z[3], 29); ng_ += 1; GUT.append([*(P_[k]+N_[k]*.17)])
_pp = np.array([q for _, q, _ in poles]); na_ = 0
for ln in sorted(shapely.get_parts(shapely.line_merge(_al) if _al.geom_type == "MultiLineString" else _al), key=lambda q: -q.length):
    if ln.geom_type != "LineString" or ln.length < 24: continue
    pv = None; best = None
    for sg in (1, -1):
        got = []
        for s in np.arange(5, ln.length-3, 3.):
            if got and s-got[-1][0] < 26: continue
            p = np.array(ln.interpolate(s).coords[0]); t = np.array(ln.interpolate(s+1).coords[0])-np.array(ln.interpolate(s-1).coords[0]); t /= max(np.hypot(*t), 1e-6); m = np.array([-t[1], t[0]])*sg
            o = next((o for o in np.arange(1., 5.5, .15) if not ROAD.contains(Point(p+m*o))), None)
            if o is None: continue
            q = p+m*(o+.62)
            if ROAD.distance(Point(q)) < .42 or WATER.distance(Point(q)) < 9 or GL.distance(Point(q)) < 4.5 or LineString(UQ).distance(Point(q)) < 5 or _no.contains(Point(q).buffer(.3)) or not Point(q).buffer(.3).disjoint(FOOT) or np.hypot(*(_pp-q).T).min() < 17: continue
            got.append((s, q, float(ground(*q)[0]), t))
        if best is None or len(got) > len(best): best = got
    for s, q, z, t in best or []:
        if np.hypot(*(_pp-q).T).min() < 17: continue
        _pp = np.vstack([_pp, q]); na_ += 1; prop("pole", q, z, round(along(t), 3)); m = np.array([-t[1], t[0]])
        if pv is not None and np.hypot(*(q-pv[0])) < 46:
            for o, h_ in ((-.75, 9.3), (0, 9.3), (.75, 9.3), (.1, 7.6), (.12, 6.3)): WIRES.append([v3(*(pv[0]+pv[2]*o), pv[1]+h_), v3(*(q+m*o), z+h_)])
        pv = (q, z, m)
        for i in sorted(range(nb), key=lambda i: np.hypot(*(cen[i]-q)))[:2]:
            e = np.array(shapely.ops.nearest_points(foot[i], Point(q))[0].coords[0]) if area[i] > 3 else q
            if 3 < np.hypot(*(e-q)) < 20: WIRES.append([v3(*q, z+6.5), v3(*e, min(float(bl[i, 3])-.5, z+6))])
np.save(DATA/"gutter.npy", np.array(GUT)); log("alley gutters", ng_, "poles", na_, "wires", len(WIRES))
