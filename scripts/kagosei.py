# 籠淸 みつき店(湯本702 みつきビル): 1階の揚げかまぼこ売り場と、湯悠デッキから入る2階「かまぼこ横丁」。形は parts_kagosei.py
# 資料: 店頭と店内の写真(箱根ナビ・ウォーカープラスの記事), Mapillary(2026-02-23, 早朝の外観), OSMの店の位置。間取り・什器の配置・1階の奥は推定
#==CUT
KGO, KGD, KGN = np.array([-64.36, -73.28]), np.array([.7203, .6937]), np.array([-.6937, .7203]); KGZ, KG2 = .90, 6.20; kq = lambda x, y: KGO+KGD*x+KGN*y; kl = lambda p: ((np.asarray(p)[..., :2]-KGO)@KGD, (np.asarray(p)[..., :2]-KGO)@KGN)
kg_i = min(range(len(foot)), key=lambda i: foot[i].distance(Point(-60, -74))); KGF = [((0, 0), (10.9, 0)), ((10.9, 0), (10.9, -13.05)), ((0, -6.83), (10.9, -6.83))]; kg_n = 0
def kg_on(c, tol=.2):      # 外す壁の上にある三角形
    x, y = kl(c); r = np.zeros(len(x), bool)
    for (a0, b0), (a1, b1) in KGF: L = np.hypot(a1-a0, b1-b0); u, v = (x-a0)*(a1-a0)/L+(y-b0)*(b1-b0)/L, np.abs((x-a0)*(b1-b0)/L-(y-b0)*(a1-a0)/L); r |= (v.max(1) < tol)&(u.min(1) > -tol)&(u.max(1) < L+tol)
    return r
for _j in range(len(walls)):
    if int(wuv3[_j].flat[0]*2048) != kg_i: continue
    _k = ~kg_on(walls[_j]); kg_n += int((~_k).sum()); walls[_j], wuv[_j], wuv2[_j], wuv3[_j] = walls[_j][_k], wuv[_j][_k], wuv2[_j][_k], wuv3[_j][_k]
_k = [_j for _j in range(len(walls)) if len(walls[_j])]; walls, wuv, wuv2, wuv3 = ([a_[_j] for _j in _k] for a_ in (walls, wuv, wuv2, wuv3)); kg_w = [q for q in WP if q[0] == kg_i and kg_on(np.array([[q[1], q[2], q[2]]], float)).any()]; WP = [q for q in WP if not any(q is r for r in kg_w)]; log("kagosei", kg_i, kg_n, len(kg_w))
#==MESH
KGS = unary_union([LineString([kq(*a), kq(*b)]) for a, b in KGF[:2]]); TKS = unary_union([TKS, KGS]); TKC = unary_union([TKC, Polygon([kq(*q) for q in ((-.3, .2), (11, .2), (11, 1.7), (-.3, 1.7))])]); kg_s0 = len(SIGN)
_v = lambda x, y, z: np.r_[kq(x, y), z]; kg_f = []
def kfl(x0, x1, y0, y1, z0, z1=None): z1 = z0 if z1 is None else z1; a, b, c, d = _v(x0, y0, z0), _v(x1, y0, z0), _v(x1, y1, z1), _v(x0, y1, z1); kg_f.extend([[a, b, c], [a, c, d]])
kfl(.1, 10.8, -6.7, -.15, KGZ); kfl(.4, 10.6, -.15, .75, KGZ, KGZ-.12); kfl(.1, 10.95, -12.9, -.1, KG2); kfl(10.9, 12.1, -5.2, -2.2, KG2); put("hfloor", np.concatenate([OUT["hfloor_p"].reshape(-1, 3, 3), np.array(kg_f)]))
def kw(z, *q): [coll(kq(*a), kq(*b), z, z, 2.5) for a, b in zip(q, q[1:])]
kw(KGZ-.2, (0, 0), (1.0, 0), (1.0, -.05), (6.1, -.05), (6.1, -3.5), (.2, -3.5)); kw(KGZ-.2, (10.0, 0), (10.9, 0), (10.9, -6.5), (0, -6.5), (0, 0)); kw(KGZ, (7.1, -2.0), (8.5, -2.0), (8.5, -4.6), (7.1, -4.6), (7.1, -2.0)); kw(KGZ-.2, (10.9, -6), (10.9, -13.05), (0, -13.05)); kw(KGZ, (9.2, -1.3), (10.8, -1.3)); kw(KGZ, (9.2, -1.3), (9.2, -6.4))
kw(KG2, (10.9, -2.35), (10.9, -.1), (0, -.1), (0, -12.95), (10.9, -12.95), (10.9, -5.05)); kw(KG2, (10.9, -5.05), (12.0, -5.2)); kw(KG2, (10.9, -2.35), (12.0, -2.2)); kw(KG2, (.6, -.95), (9.9, -.95)); kw(KG2, (2.55, -4.0), (2.55, -10.2)); kw(KG2, (0, -4.0), (2.55, -4.0)); kw(KG2, (0, -10.2), (2.55, -10.2)); kw(KG2, (3.6, -11.75), (10.8, -11.75)); kw(KG2, (3.6, -11.75), (3.6, -12.9))
for x, y in ((5.2, -3.4), (8.0, -7.4), (5.4, -6.4)): kw(KG2, (x-.4, y-.4), (x+.4, y-.4), (x+.4, y+.4), (x-.4, y+.4), (x-.4, y-.4))
STATION["kgs"] = [float(KGO[0]), KGZ, -float(KGO[1]), along(KGD), float(kq(5.5, -3)[0]), -float(kq(5.5, -3)[1])]
def ks(t, x, y, z, w, h, st, n="f"): sign(t, kq(x, y), KGZ+z, {"f": KGN, "b": -KGN, "r": KGD, "l": -KGD}[n], w, h, st, 0)
KSK = ("籠てまり", "たまねぎ棒", "じゃがバター棒", "明太マヨ棒", "もろこし棒")
for i, t in enumerate(KSK): x = 1.6+.98*(4-i); ks(t, x, -.536, 1.590, .56, .115, 14); ks("500円(税込)", x, -.536, 1.500, .42, .07, 14)
F2 = KG2-KGZ; ks("かまぼこ横丁", 4.6, .055, F2+.52, 4.6, .62, 15); ks("小田原 籠清", 9.35, .055, F2+.50, 1.9, .34, 15); ks("みつき", 7.7, .11, 11.4, 2.5, .95, 9)
ks("お品書き", 5.35, -1.020, 2.60, .7, .13, 14); [ks(t, 1.55+.94*(4-i), -1.020, 2.16, .78, .11, 14) for i, t in enumerate(KSK)]; ks("|小田原 籠清", .55, .62, 1.35, .46, 1.75, 18); ks("|うり坊", 10.35, .50, 1.30, .46, 1.6, 19); ks("|燻製たまご", 9.75, .30, 1.30, .42, 1.6, 20); ks("揚げかまぼこ", 3.5, .082, 3.0, 2.6, .34, 14); ks("箱根みやげ", 8.0, .082, 3.0, 2.0, .34, 14)
ks("かまぼこ", 9.18, -3.8, 2.42, 1.5, .3, 15, "l"); ks("お会計", 1.35, -.40, 1.99, .4, .12, 14)
ks("かまぼこ横丁", 2.655, -7.1, F2+2.36, 2.7, .42, 13, "r"); [ks(t, 2.292, -8.92+.98*i, F2+1.53, .56, .115, 14, "r") for i, t in enumerate(KSK)]; ks("小田原 籠清", 7.2, -12.82, F2+2.42, 2.6, .46, 1); ks("|籠清", .30, -11.55, F2+1.62, .4, .9, 15, "r"); ks("小田原かまぼこ", 7.2, -12.25, F2+1.86, 2.0, .20, 15)
ks("小田原かまぼこ", 11.02, -5.62, F2+1.30, .62, .12, 14, "r"); ks("|籠清", 11.02, -5.62, F2+.82, .34, .72, 14, "r"); ks("かまぼこ横丁  2F入口", 11.06, -3.7, F2+2.62, 2.6, .30, 13, "r"); ks("お席  ご自由にどうぞ", 4.6, -.16, F2+2.62, 1.8, .18, 14, "b")
ks("|揚げたて", 2.62, -4.05, F2+1.35, .24, .95, 3, "r"); [ks(t, .20, -1.35-.62*i, F2+1.62, .40, .10, 14, "r") for i, t in enumerate(("板かまぼこ", "伊達巻", "ちくわ", "はんぺん"))]
kg_own = SIGN[kg_s0:]
def kg_sign(S): return [s for s in S if any(s is o for o in kg_own) or KGS.distance(Point(s[1], -s[3])) > 1.6]
#==END
def kg_del(n_, f):
    p = OUT[n_+"_p"].reshape(-1, 3, 3); x, y = kl(p); m = ~f(x, y, p[..., 2]); log("kagosei clears", n_, int((~m).sum()))
    for s_ in ("_p", "_uv", "_uv2", "_uv3"):
        if n_+s_ in OUT: q = OUT[n_+s_]; OUT[n_+s_] = q.reshape(len(m), 3, -1)[m].reshape(-1, q.shape[-1])
kg_rail = lambda x, y, z: (x.min(1) > 11.3)&(x.max(1) < 12)&(y.min(1) > -5.5)&(y.max(1) < -1.9)&(z.min(1) > 6.22)&(z.max(1) < 7.5)
kg_del("detail", lambda x, y, z: kg_rail(x, y, z) | (x.mean(1) > -.12)&(x.mean(1) < 11.35)&(y.mean(1) > -13.2)&(y.mean(1) < .95)&((z.mean(1) < 4.15) | (np.abs(z.mean(1)-9.8) < 4.7)&(y.max(1) < 1.2)&(x.max(1) < 11.35))); kg_del("glass", kg_rail)
