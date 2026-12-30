# 箱根海鮮丼 匠海(湯本729-7)と両隣の正面: PLATEAUの建物の道路側の壁を外し、parts_takumi.py の立体に置き換える
# 資料: Mapillary(2026-02-23, 休業時の外観)とOSMの住所。営業中のようすと店内は推定
#==CUT
_ti = min((i for i in range(len(foot)) if foot[i].distance(Point(-285, -150)) < .5), key=lambda i: foot[i].distance(Point(-285, -150)))
_tw = sorted((q for q in WP if q[0] == _ti and q[3][1] < -.75), key=lambda q: min(q[1][0], q[2][0])); TKF = []
for q in _tw:
    a, b, za, zb = (q[1], q[2], q[7], q[8]) if q[1][0] < q[2][0] else (q[2], q[1], q[8], q[7]); (b[0] > -303.5 and a[0] > -304 and not any(np.allclose(a, f[0]) for f in TKF)) and TKF.append((np.array(a), np.array(b), float(za), float(zb)))
_n = 0
for _j in range(len(walls)):
    if int(wuv3[_j].flat[0]*2048) != _ti: continue
    _c = walls[_j][..., :2]; _k = np.ones(len(_c), bool)
    for a, b, _, _ in TKF: d = (b-a)/np.hypot(*(b-a)); o = np.abs((_c-a)@np.array([-d[1], d[0]])).max(1); s = (_c-a)@d; _k &= ~((o < .12)&(s.min(1) > -.12)&(s.max(1) < np.hypot(*(b-a))+.12))
    _n += int((~_k).sum()); walls[_j], wuv[_j], wuv2[_j], wuv3[_j] = walls[_j][_k], wuv[_j][_k], wuv2[_j][_k], wuv3[_j][_k]
_k = [_j for _j in range(len(walls)) if len(walls[_j])]; walls, wuv, wuv2, wuv3 = ([a_[_j] for _j in _k] for a_ in (walls, wuv, wuv2, wuv3)); WP = [q for q in WP if not any(q is r for r in _tw)]
TKZ = 8.52; TKP = min(TKF, key=lambda f: abs(f[0][0]+290.8))[0]; log("takumi", _ti, _n, [(f[0].round(1).tolist(), f[1].round(1).tolist(), round(f[2], 1), round(f[3], 1)) for f in TKF])
json.dump(dict(o=TKP.tolist(), z=TKZ, f=[[*(a-TKP).tolist(), *(b-TKP).tolist(), za-TKZ, zb-TKZ] for a, b, za, zb in TKF]), open(ROOT/"data/takumi.json", "w"))
#==MESH
_tb = next(f for f in TKF if f[0] is TKP); _td = (_tb[1]-_tb[0])/np.hypot(*(_tb[1]-_tb[0])); _tn = np.array([-_td[1], _td[0]]); _tq = lambda x, y: TKP+_td*x+_tn*y; _tL = float(np.hypot(*(_tb[1]-_tb[0])))
_hf = [[np.r_[_tq(*q), TKZ] for q in t] for t in (((.1, -.25), (_tL-.1, -.25), (_tL-.1, 7)), ((.1, -.25), (_tL-.1, 7), (.1, 7)))]; _hf += [[np.r_[_tq(x, y), z] for x, y, z in t] for t in (((4, -1.1, TKZ-.12), (6, -1.1, TKZ-.12), (6, -.25, TKZ)), ((4, -1.1, TKZ-.12), (6, -.25, TKZ), (4, -.25, TKZ)))]
put("hfloor", np.concatenate([OUT["hfloor_p"].reshape(-1, 3, 3), np.array(_hf)]))
def tw(a, b, h=2.5): coll(_tq(*a), _tq(*b), TKZ, TKZ, h)
for f in TKF: f[0] is not TKP and coll(f[0], f[1], TKZ-.8, TKZ-.8, 4)
for a, b in (((0, 0), (4.25, 0)), ((5.45, 0), (_tL, 0)), ((.25, 0), (.25, 6.8)), ((.25, 6.7), (_tL-.2, 6.7)), ((_tL-.25, 0), (_tL-.25, 6.8)), ((.2, 4.15), (7.4, 4.15)), ((7.4, 4.15), (7.4, 6.8)), ((6.75, .9), (9.9, .9)), ((6.75, .2), (6.75, .9)), *[s for x, y in ((1.7, 1.7), (8.5, 2.5)) for s in (((x-.75, y-.4), (x+.75, y-.4)), ((x+.75, y-.4), (x+.75, y+.4)), ((x+.75, y+.4), (x-.75, y+.4)), ((x-.75, y+.4), (x-.75, y-.4)))]): tw(a, b)
TKS = unary_union([LineString([f[0], f[1]]) for f in TKF]); TKC = TKS.buffer(1.7, cap_style="flat")
def tsn(t, x, y, z, w, h, st): sign(t, _tq(x, y), TKZ+z, -_tn, w, h, st, 0)
for a in (("朝獲れ鮮魚", 4.0, -.345, 3.62, 2.0, .3, 9), ("箱根海鮮丼 匠海", 5.35, -.345, 3.17, 4.6, .56, 9), ("営業中", 6.45, -.33, 1.75, .3, .16, 3), ("抹茶", 9.35, -.36, 3.2, .62, .32, 9), ("焼肉", 5.1, -.12, 6.75, 1.5, .6, 13 if False else 0), ("匠海", 4.85, -.17, 2.02, .8, .36, 1), ("海鮮丼 まぐろ丼 いくら丼", 3.0, 6.55, 2.32, 3.4, .28, 0), ("本日のおすすめ", 1.5, -.95, 1.02, .5, .13, 7 if False else 0)): tsn(*a)
for x_ in (2.5, 8.6):
    for s_ in (1, -1): sign("|海鮮丼", _tq(x_+.27, -1.0), TKZ+1.42, -_tn*s_, .5, 1.5, 3 if x_ > 5 else 4, .012)
_fa = next(f for f in TKF if f[0][0] < TKP[0]-5); _da = (_fa[1]-_fa[0])/np.hypot(*(_fa[1]-_fa[0])); _pa = _fa[0]+_da*6.6+np.array([-_da[1], _da[0]])*1.55; PR["car"].append([*v3(*_pa, TKZ+.27), along(_da), 0, PR["car"][0][5]])
#==END
def _tkin(p, z): return (shapely.distance(shapely.points(p), TKS) < .95)&(z > TKZ-1)&(z < TKZ+np.interp(p[:, 0], [f[0][0] for f in TKF]+[TKF[-1][1][0]], [f[2]-TKZ for f in TKF]+[TKF[-1][3]-TKZ])-.45)
_c = OUT["detail_p"].reshape(-1, 3, 3).mean(1); m_ = ~_tkin(_c[:, :2], _c[:, 2]); log("takumi clears", int((~m_).sum()))
for s_ in ("_p", "_uv", "_uv2", "_uv3"):
    if "detail"+s_ in OUT: q = OUT["detail"+s_]; OUT["detail"+s_] = q.reshape(len(m_), 3, -1)[m_].reshape(-1, q.shape[-1])
