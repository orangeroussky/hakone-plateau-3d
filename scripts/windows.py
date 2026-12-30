# 立体の窓枠・庇・手すり: 壁シェーダー(materials.js wall2)と同じ窓割りを再現し、道・川の近くの窓へ付ける。あわせて雨樋・換気フード・メーター等
_f = np.float32
def h21_(x, y):
    fr = lambda v: v-np.floor(v); a, b = fr(_f(x)*_f(.1031)), fr(_f(y)*_f(.1030)); d = a*(b+_f(33.33))+b*(a+_f(33.33)); a, b = a+d, b+d; return float(fr((a+b)*a))
fr1 = lambda v: v-np.floor(v); WIN = []; rw = np.random.default_rng(5); NEARL = unary_union([RX, LineString([(30, -8), (70, -46)])])
for q_ in WP:
    i, p0, p1, n_, zl, zh = q_[:6]; Lw = q_[6]; zt = min(q_[7], q_[8]); S_ = style[i][0]; mid = (p0+p1)/2
    dN = NEARL.distance(LineString([p0, p1])); h = HS[i]; ev = min(max(hh_[i], 2.6), 60); L_ = min(max(Lw, .5), 100)
    if dN > 75 or Lw < 1.5 or S_ in (2, 3, 4, 9): continue
    nF_ = int(nF[i]); fh = ev/nF_; cw = {1: 3.7, 5: 5.2, 6: 4.6, 7: 1.85, 8: 2.5, 10: 3.1, 11: 3.6, 12: 3.4, 13: 4.2, 14: 4.6}.get(S_, 2.1+1.2*fr1(h*17.3)); nc = max(1, int(L_/cw)); cw = L_/nc; t_ = (p1-p0)/np.hypot(*(p1-p0)); yw = face_(n_); acc = [v**1.2 for v in style[i][2]]
    zg_ = float(ground(*(mid+n_*.4)[:, None])[0]); hid = [unary_union([foot[j] for j in FT.query(LineString([p0, p1]).buffer(1.5)) if j != i])][0]
    for fy in range(nF_):
        for fx in range(nc):
            gf = fy == 0; sh_ = gf and SHOPW(i, p0, p1, n_); r1 = h21_(fx+np.floor(h*971), fy+np.floor(h*971)); ex, kind, col = True, 0, acc
            if sh_: rc, kind, col = (.03, .02, .97, .8), 5 if S_ == 7 else 1, acc if S_ == 7 else [.1, .09, .08]
            elif S_ == 0: k = fr1(h*7.1); rc = (.06, .36, .94, .76) if k < .35 else (.2, .34, .8, .78) if k < .7 else (.3, .28, .7, .8); ex = r1 >= .1; kind = 3 if k < .35 else 0
            elif S_ == 1: rc = (.05, .03, .95, .74); kind = 4
            elif S_ == 5: rc = (.12, .4, .88, .8); ex = r1 >= .35
            elif S_ == 6: rc, kind, col = (.05, .34, .95, .78), 3, [.02]*3
            elif S_ == 13: rc = (.3, .42, .7, .86); ex = r1 >= .25
            elif S_ == 14: rc, kind = (.06, .34, .94, .86), 3
            elif S_ == 11 and L_ > 11 and fx < nc-1.5: rc, kind, col = (.06, .34, .94, .86), 3, [.42, .43, .44]
            elif S_ == 8: rc, kind = (.18, .24, .82, .84), 4
            elif S_ == 10: rc = (.22, .1, .78, .8) if gf else (.26, .34, .74, .78); ex = r1 >= .38; kind = 2; col = [.45]*3 if fr1(h*3.3) < .4 else [.05, .045, .04]
            else: continue
            x0, x1, y0, y1 = (fx+rc[0])*cw, (fx+rc[2])*cw, (fy+rc[1])*fh+B0[i], (fy+rc[3])*fh+B0[i]
            c_ = p0+t_*(x0+x1)/2
            if ex and y1 < zt-.05 and y0 > zl-.6 and not hid.contains(Point(c_+n_*.12)) and y1 > zg_+.8: WIN.append([c_[0], (y0+y1)/2, -c_[1], yw, x1-x0, y1-y0, *col, kind+(4 if kind == 2 and not gf and r1 > .62 else 0), fr1(r1*9.7)])
            r_ = rw.random(); qq = p0+t_*(fx*cw+.12); zz = B0[i]+(fy+.86)*fh       # 換気フード
            if not sh_ and r_ < .3 and zl < zz < zt-.3 and not hid.contains(Point(qq+n_*.15)) and dN < 45: prop("vent", qq+n_*.02, zz, yw)
    if dN < 45:
        for e_, z1 in ((p0+t_*.13, q_[7]), (p1-t_*.13, q_[8])):     # 雨樋
            b_ = max(zl, float(ground(*(e_+n_*.2)[:, None])[0]))
            if z1-b_ > 2.4 and not hid.contains(Point(e_+n_*.15)) and rw.random() < .62: PR.setdefault("pipev", []).append([*v3(*(e_+n_*.07), b_), round(float(z1-b_-.1), 2), int(rw.integers(0, 3))])
        if Lw > 4 and rw.random() < .5 and not SHOPW(i, p0, p1, n_): qq = p0+t_*rw.uniform(.8, Lw-.8); Point(qq+n_*.3).within(hid) or prop("meter", qq+n_*.02, float(ground(*(qq+n_*.3)[:, None])[0])+rw.uniform(.9, 1.3), yw)
np.asarray(WIN, np.float32).tofile(ROOT/"public/windows.bin"); log("windows", len(WIN), "pipes", len(PR.get("pipev", [])), "vents", len(PR.get("vent", [])))
for i in range(nb):       # 屋上の設備
    if hh_[i] > 9 and area[i] > 130 and foot[i].distance(NEARL) < 160 and style[i][0] not in (3, 9):
        c_ = foot[i].buffer(-3.2); 
        if c_.is_empty: continue
        for nm in ("tank", "antenna", "duct"):
            if rw.random() < .7:
                b = c_.bounds; q = np.array([rw.uniform(b[0], b[2]), rw.uniform(b[1], b[3])]); k = np.flatnonzero((rid == i)); T_ = roofs[k]
                if not c_.contains(Point(q)) or not len(T_): continue
                hit = [t for t in T_ if Polygon(t[:, :2]).buffer(.01).contains(Point(q))]
                if hit and np.ptp(hit[0][:, 2]) < .4: prop(nm, q, float(hit[0][:, 2].mean())-.02, rw.uniform(0, 6.28))
