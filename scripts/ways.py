# 路面・地面の材質を決める地図 (street.py の最後に実行): public/ways.png  R=舗装の縁からの距離 G=車線の中心からの距離 B=道のり(64mで一巡)
from scipy.spatial import cKDTree as _KT
Nw, Nh = 2560, 2048; _px = (CORE[2]-CORE[0])/Nw; _gx = CORE[0]+(np.arange(Nw)+.5)*_px; _gy = CORE[3]-(np.arange(Nh)+.5)*(CORE[3]-CORE[1])/Nh; _pave = unary_union([ROAD.difference(footc), LOTU.buffer(.1)]).buffer(.05)
_S = 2; _im = mask(_pave, CORE, Nw*_S, Nh*_S); _sd = distance_transform_edt(_im)-distance_transform_edt(~_im); _sd = np.asarray(Image.fromarray(_sd.astype(np.float32)).resize((Nw, Nh), Image.BOX))*_px/_S
_C, _N, _I = [], [], []
def _addc(c, i): i = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; t = np.gradient(c, axis=0); t /= np.hypot(*t.T)[:, None]+1e-9; _C.append(c); _N.append(np.stack([-t[:, 1], t[:, 0]], 1)); _I.append(i % 64*4)
for k_, s_ in enumerate(SEC): _addc(np.column_stack([np.interp(np.arange(0, len(s_[0])-1, .5), np.arange(len(s_[0])), s_[0][:, j]) for j in (0, 1)]), 40+k_*7)
for i, t, g, _ in W:
    if t.get("highway") in _car[1:] and LineString(g).intersects(corebox): _addc(np.array([LineString(g).interpolate(q).coords[0] for q in np.arange(0, LineString(g).length+.4, .5)]), zlib.crc32(str(t.get("name", i)).encode())%256)
_C, _N, _I = np.concatenate(_C), np.concatenate(_N), np.concatenate(_I); _m = _sd > -2; _j, _i = np.nonzero(_m); _q = np.column_stack([_gx[_i], _gy[_j]]); _d, _k = _KT(_C).query(_q); _o = np.abs(((_q-_C[_k])*_N[_k]).sum(1)); _o = np.where(_d-_o > 3, np.minimum(_d, 8), _o)
G_ = np.full((Nh, Nw), 8.); G_[_j, _i] = _o; B_ = np.zeros((Nh, Nw)); B_[_j, _i] = _I[_k]; _far = mask(unary_union(LOT), CORE, Nw, Nh); G_[_far] = 8; B_[_far] = 0
Image.fromarray(np.stack([128+np.clip(_sd, -10, 10)*12.5, np.clip(G_, 0, 8)*31.8, B_], -1).round().clip(0, 255).astype(np.uint8)).save(ROOT/"public/ways.png", optimize=True); log("ways.png", (ROOT/"public/ways.png").stat().st_size)
# 歩く順の散歩道 (画面の案内・草や落ち葉の配置・歩行テスト用)
_wk = [np.array([[31.6, 37.7], [24, 10], [27.5, -5]]), _samp(_lp(130424049), 3), _samp(_lp(1415134329), 3), _samp(_lp(1415134305), 3)[:11], _samp(SDOWN, 3), _samp(shapely.ops.substring(SPATH, 0, SPATH.project(Point(119, -2))), 4)[::-1], _samp(LineString(TQ), 3)[::-1], np.array([[409.5, 29.6], [420, 27.6], [438, 24.5]]), _samp(FB3, 3), WC[::-1][4::6]+WN[::-1][4::6]*4.6]
_wz = np.array([float(sz_(p)) for p in np.concatenate(_wk)]); _wm = np.array([np.median(_wz[max(0, i-2):i+3]) for i in range(len(_wz))]); _wz = np.where(_wz-_wm > 3, _wm, _wz)      # 頭上の橋の高さを拾った点を直す
loc["loop"] = [v3(p[0], p[1], z) for p, z in zip(np.concatenate(_wk), _wz)]
