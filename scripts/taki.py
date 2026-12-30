# 滝通りの入口: 道をまたぐコンクリートの覆い・彌榮館・その先の民家。形は parts_taki.py
# 資料: Mapillary(2026-04-29)の街角写真とOSM/PLATEAUの敷地。寸法・家の裏側・敷地の奥は推定
#==CUT
TK_GONE = [min(range(len(foot)), key=lambda k: foot[k].distance(Point(q))+foot[k].area*1e-6) for q in ((-300, -335), (-313, -346), (-340, -377.5), (-347, -381), (-344, -384.5), (-352, -387), (-358, -389))]      # 道にはみ出す箱・木の高さを拾った箱を、立体に置き換える
for k in TK_GONE: log("taki removes", k, foot[k].centroid.coords[0], round(foot[k].area)); foot[k] = foot[k].centroid.buffer(.01); bl[k] = (*bl[k][:4], .01, bl[k][5])
_kp = [j for j in range(len(walls)) if int(wuv3[j].flat[0]*2048) not in TK_GONE]; walls, wuv, wuv2, wuv3 = ([a_[j] for j in _kp] for a_ in (walls, wuv, wuv2, wuv3)); _kr = ~np.isin(rid, TK_GONE); roofs, rid, incore = roofs[_kr], rid[_kr], incore[_kr]; WP = [q for q in WP if q[0] not in TK_GONE]
class TkF:
    """原点と進む向きの座標: x=宿の方へ y=山側"""
    def __init__(s, o, e, z): s.o = np.array(o, float); s.d = np.array(e, float)-s.o; s.d /= np.hypot(*s.d); s.l = np.array([-s.d[1], s.d[0]]); s.z = z
    def __call__(s, x, y): return s.o+s.d*x+s.l*y
    def box(s, x0, x1, y0, y1): return Polygon([s(x0, y0), s(x1, y0), s(x1, y1), s(x0, y1)])
    def st(s, x, y): c = s(x, y); return [float(s.o[0]), s.z, -float(s.o[1]), along2(s.d), float(c[0]), -float(c[1])]
along2 = lambda d: float(np.arctan2(d[1], d[0]))
TK0, TK1, TK2 = TkF((-333, -364), (-340.5, -373), 13.42), TkF((-299.3, -328.7), (-311.5, -342.1), 10.35), TkF((-336.3, -373.2), (-345.2, -377.6), 12.72)
TK_SOLID = [TK1.box(-7.5, 9, .9, 9), TK1.box(9, 16.5, 1.2, 6), TK1.box(-6, 7, 9, 14), TK2.box(0, 9.9, 0, 5.5), TK2.box(10.4, 15.6, .3, 5.6)]; SJ_SOLID = SJ_SOLID+TK_SOLID
#==MESH
TKC = unary_union([TKC, *[g.buffer(1.4) for g in TK_SOLID], TK0.box(-9.5, 9.5, -4.6, 9), TK1.box(-8, 19, -.6, 1.5), TK2.box(15.6, 30, .5, 6)])
def tk_w(F, z, h, *q): [coll(F(*a), F(*b), F.z+z, F.z+z, h) for a, b in zip(q, q[1:])]
tk_r = lambda x0, x1, y0, y1: ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))
tk_w(TK0, 0, 3.2, (-9.3, 4.3), (-2.2, 3.6), (7.3, 3.6), (9.2, 4.4)); [tk_w(TK0, 0, 2.5, *tk_r(x-.32, x+.32, -2.1, -1.6)) for x in (-1.85, 6.95)]
tk_w(TK1, 0, 3, (-7.5, 3), (-7.5, .9), (-6, .9), (-6, 0), (18.6, 0), (18.6, 1.8)); tk_w(TK1, 0, 3, (-7.5, .9), (-7.5, 9), (-6, 9), (-6, 14), (7, 14), (7, 9), (9, 9), (9, 6), (16.5, 6), (16.5, 1.2))
tk_w(TK2, -.2, 3, *tk_r(0, 9.9, 0, 5.5)); tk_w(TK2, -.2, 3, *tk_r(10.4, 15.6, .3, 5.6)); tk_w(TK2, -.2, 3, (15.6, 5.0), (20.6, 5.2), (20.6, 1.75), (29.5, 2.5))
STATION.update(tk0=TK0.st(2, 0), tk1=TK1.st(3, 4), tk2=TK2.st(13, 2))
tk_s = lambda F, t, x, y, z, n, w, h, st: sign(t, F(x, y), F.z+z, {"b": -F.d, "f": F.d, "r": -F.l}[n], w, h, st, 0)
tk_s(TK0, "|これより滝通り温泉郷", -2.215, -1.85, 2.45, "b", .40, 1.65, 0); tk_s(TK0, "御案内図", -2.215, -1.85, 1.46, "b", .40, .2, 20); tk_s(TK0, "|頭上注意", -2.24, 4.25, 2.5, "b", .42, 1.3, 18); tk_s(TK0, "滝通り温泉郷 案内図", 2.75, 3.53, 2.72, "r", 2.6, .24, 14)
#==PROP
_rr = [p for p in PR["rrail"] if -9.4 < (np.array([p[0], -p[2]])-TK0.o)@TK0.d < 8.6 and abs((np.array([p[0], -p[2]])-TK0.o)@TK0.l+4) < 1.6]; PR["rrail"] = [p for p in PR["rrail"] if not any(p is q for q in _rr)]
_e = []      # 川側の柵を、写真のとおり覆いの前後だけ壁にする
for p in _rr:
    L_ = 2*(p[5] if len(p) > 5 else 1); a = np.array([p[0], -p[2]]); b = a+np.array([np.cos(p[3]), np.sin(p[3])])*L_
    for q in (a, b): _e.append([float((q-TK0.o)@TK0.d), float((q-TK0.o)@TK0.l), sz_(q)+.13-TK0.z])
_e = sorted(_e); _e = [q for k, q in enumerate(_e) if k == 0 or q[0]-_e[k-1][0] > .25]
_gz = lambda F, xs, y: [round(sz_(F(x, y))-F.z, 3) for x in xs]
json.dump(dict(par=_e, z0=_gz(TK0, range(-13, 11), -2.05), z1=_gz(TK1, range(-9, 20), -.1), z2=_gz(TK2, range(0, 31), -.2)), open(ROOT/"data/taki.json", "w")); log("taki rail", len(_rr), len(_e), [round(q, 2) for q in _gz(TK0, range(-3, 9, 2), 0)])
for x0, x1 in zip(_e, _e[1:]): coll(TK0(*x0[:2]), TK0(*x1[:2]), TK0.z+x0[2], TK0.z+x1[2], 1.3)
for a, b in ((-13, -2.2), (-1.5, 6.6), (7.3, 10)): coll(TK0(a, -1.95), TK0(b, -1.95), TK0.z-.1, TK0.z-.3, 1.2)
# 橋のたもとから覆いの手前まで、川沿いの歩道と柵をつなぐ
_wa = np.array([-303.2, -319.6]); _wb = min((np.array([p[0], -p[2]]) for p in PR["rrail"]), key=lambda q: np.hypot(*(q-_wa))); log("taki walk joins", _wb); _wb = _wb+np.array([-.079, .062]); _wn = int(np.hypot(*(_wb-_wa)))+1
_wt = sorted((q for q in (np.array([p[0], -p[2]]) for p in PR["rrail"]) if 1 < np.hypot(*(q-_wb)) < 7.5 and (q-_wb)@TK0.d > 0), key=lambda q: (q-_wb)@TK0.d); _wc = np.array([*(_wa+(_wb-_wa)*np.linspace(0, 1, _wn)[:, None]), *_wt]); _wm = len(_wc)
_wd = np.gradient(_wc, axis=0); _wd /= np.hypot(*_wd.T)[:, None]; _wq = np.stack([_wd[:, 1], -_wd[:, 0]], 1); _wr = _wq[0]      # _wr=川側
_o1 = np.zeros(_wm); _sfb = surface; surface = lambda x, y: _sfb(x, y)+.012; _a, _b, _za, _zb = sidewalk(_wc, _wd, -_wq, -1, _o1-1.85, _o1, np.ones(_wm, bool), 1); surface = _sfb
for k in range(0, _wn-1, 2):
    w_ = min(k+2, _wn-1); q0, q1, h0, h1 = _b[k]-_wr*.1, _b[w_]-_wr*.1, _zb[k], _zb[w_]; prop("rrail", q0, h0, along(q1-q0), round(float(np.arctan2(h1-h0, np.hypot(*(q1-q0)))), 3), round(float(np.linalg.norm([*(q1-q0), h1-h0])/2), 3)); coll(q0, q1, h0, h1, 1.3)
LAN2.append([*(_b[10]-_wr*.35), _zb[10], np.arctan2(-_wr[1], -_wr[0])])
PR["grass"] += [[*v3(*TK0(rs_.uniform(-2, 7.1), rs_.uniform(-2.7, 7.5)), TK0.z+4.24), round(float(rs_.uniform(.16, .34)), 2)] for _ in range(110)]
_tk_t = [[TK1(17.4, 2.2), 4.4, 62, (104, 36, 42)], [TK1(12, 8.5), 9, 74, (70, 100, 42)], [TK1(17, 7), 10, 78, (62, 92, 40)], [TK0(-5, 9.5), 8.5, 80, (78, 112, 44)], [TK0(1.5, 10.5), 9, 80, (66, 98, 40)], [TK0(8.2, 8), 7.5, 70, (80, 114, 46)], [TK2(6, 9), 9, 78, (60, 90, 40)], [TK2(18, 7.6), 8, 74, (70, 104, 44)], [TK2(26, 4.6), 5.5, 72, (54, 84, 38)]]
TKTREE = [[q[0]*10, float(ground(*q)[0])*10-3, -q[1]*10, h*10, w, *c_] for q, h, w, c_ in _tk_t]
for _ in range(34):      # 覆いの両脇の斜面の蔦と低木
    x, t = (rs_.uniform(-8.6, -2.6) if rs_.random() < .75 else rs_.uniform(7.6, 9.2)), rs_.uniform(.12, .95); q = TK0(x, 3.9+4.4*t); TKTREE.append([q[0]*10, (TK0.z-.55+(1-(1-t)**2.1)*(1.8+3.6*min(1, (x+9.4)/3 if x < 0 else (9.6-x)/1.6)))*10, -q[1]*10, rs_.uniform(8, 17), rs_.uniform(70, 110), *[int(v*rs_.uniform(.8, 1.1)) for v in (64, 98, 38)]])
for x in np.arange(.5, 9.6, .75): q = TK2(x, -.5); TKTREE.append([q[0]*10, (TK2.z+.12)*10, -q[1]*10, rs_.uniform(6, 9), 80, 58, 92, 40])
# 路面や地面の三角形が歩道の面を突き抜ける所は、歩道のほうをなだらかに持ち上げる
_rt = np.concatenate([OUT[k].reshape(-1, 3, 3) for k in ("road_p", "terrain_core_p") if k in OUT]).astype(float); _rt = _rt[(np.abs(_rt[:, :, 0]+315) < 45).any(1)&(np.abs(_rt[:, :, 1]+345) < 45).any(1)]
def tk_road(x, y):
    a, b, c_ = _rt[:, 0], _rt[:, 1], _rt[:, 2]; D = (b[:, 0]-a[:, 0])*(c_[:, 1]-a[:, 1])-(c_[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1]); D = np.where(abs(D) < 1e-9, np.inf, D); u = ((x-a[:, 0])*(c_[:, 1]-a[:, 1])-(c_[:, 0]-a[:, 0])*(y-a[:, 1]))/D; v = ((b[:, 0]-a[:, 0])*(y-a[:, 1])-(x-a[:, 0])*(b[:, 1]-a[:, 1]))/D; m = (u > -.02)&(v > -.02)&(u+v < 1.02)&np.isfinite(D)
    return float((a[:, 2]+u*(b[:, 2]-a[:, 2])+v*(c_[:, 2]-a[:, 2]))[m].max()) if m.any() else -99.
from scipy.ndimage import maximum_filter1d
_wv = np.concatenate([np.asarray(t).reshape(-1, 3) for t in walk]); _wx, _wy = (_wv[:, :2]-TK0.o)@TK0.d, (_wv[:, :2]-TK0.o)@TK0.l; _ws = (_wx > -46)&(_wx < 12)&(_wy > -8)&(_wy < -.5); _gx = np.arange(-46, 12.1, .5); _gh = np.full(len(_gx), -99.)
for k, x in enumerate(_gx):
    y_ = _wy[_ws&(abs(_wx-x) < 1.1)]
    if len(y_): _gh[k] = max(tk_road(*TK0(x, y)) for y in np.arange(y_.min(), y_.max()-.1, .2))
_gt = np.array([_wv[_ws&(abs(_wx-x) < .8), 2].max() if (_ws&(abs(_wx-x) < .8)).any() else np.nan for x in _gx]); _gd = np.where((_gh > 0)&~np.isnan(_gt), np.maximum(0, _gh+.05-(_gt-.17)), 0); _gd = gaussian_filter1d(maximum_filter1d(_gd, 5), 2.); tk_up = lambda x: np.interp(x, _gx, _gd, 0, 0)
for t in walk:
    q = np.asarray(t).reshape(-1, 3); o_ = q[:, :2]-TK0.o; y_ = o_@TK0.l; q[:, 2] += np.where((y_ > -8)&(y_ < -.5), tk_up(o_@TK0.d), 0)
for p in PR["rrail"]:
    o_ = np.array([p[0], -p[2]])-TK0.o
    if -8 < o_@TK0.l < -.5: h0, h1 = (float(tk_up((o_+np.array([np.cos(p[3]), np.sin(p[3])])*v)@TK0.d)) for v in (0, 2*p[5])); p[1] = round(p[1]+h0, 2); p[4] = round(p[4]+float(np.arctan2(h1-h0, 2*p[5])), 3)
log("taki walk lifted", _gd.max().round(2), _gx[_gd > .1])
