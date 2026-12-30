from scipy.ndimage import gaussian_filter1d
"""PLATEAU CityGML + OSM + 航空写真 -> 材質別ジオメトリ data/build.npz, public/locations.json, public/scatter.json"""
import json, heapq, re, time, zlib, numpy as np, shapely, mapbox_earcut as earcut
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, linemerge
from scipy.interpolate import LinearNDInterpolator, RegularGridInterpolator
from scipy.ndimage import gaussian_filter, minimum_filter, distance_transform_edt, uniform_filter
from lxml import etree
from PIL import Image, ImageDraw
from geo import *
T0 = time.time()
def log(*a): print(f"[{time.time()-T0:5.1f}s]", *a, flush=True)
rng = np.random.default_rng(7); OUT = {}
def put(name, tris, uv=None, uv2=None, uv3=None):
    if uv3 is not None: OUT[name+"_uv3"] = np.asarray(uv3, np.float32).reshape(-1, 3, 2)
    tris = np.asarray(tris, np.float32).reshape(-1, 3, 3); OUT[name+"_p"] = tris
    if uv is not None: OUT[name+"_uv"] = np.asarray(uv, np.float32).reshape(-1, 3, 2)
    if uv2 is not None: OUT[name+"_uv2"] = np.asarray(uv2, np.float32).reshape(-1, 3, 2)
    log(name, len(tris), "tris")

# ---------- 地形 ----------
P = np.load(DATA/"dem_tris.npz")["p"].reshape(-1, 3)
_, ix = np.unique(np.round(P[:, :2], 2), axis=0, return_index=True); P = P[ix]
interp = LinearNDInterpolator(P[:, :2], P[:, 2])
def grid(b, s):
    xs = np.arange(b[0], b[2]+.1, s); ys = np.arange(b[1], b[3]+.1, s); X, Y = np.meshgrid(xs, ys)
    Z = interp(X, Y); 
    if np.isnan(Z).any():
        i = distance_transform_edt(np.isnan(Z), return_distances=False, return_indices=True); Z = Z[tuple(i)]
    return xs, ys, Z
cx, cy, CZ = grid(CORE, CSTEP); ox, oy, OZ = grid(OUTER, OSTEP); log("terrain grids", CZ.shape, OZ.shape)
H0 = float(interp(0, 0)); CZ -= H0; OZ -= H0

# ---------- OSM ----------
E = json.load(open(DATA/"osm.json", encoding="utf-8"))["elements"]
W = []
for e in E:
    if e["type"] == "way" and e.get("geometry"):
        g = np.array(fwd(np.array([p["lat"] for p in e["geometry"]]), np.array([p["lon"] for p in e["geometry"]]))).T
        W.append((e["id"], e.get("tags", {}), g, e.get("nodes", [])))
byid = {w[0]: w for w in W}
byid[1415134307][2][:] = np.linspace((438.2, 27.0), (453.9, 68.5), len(byid[1415134307][2]))      # 三枚橋の歩道橋: 車道橋に沿う直線にし、4.7m離す
corebox = box(*CORE)
def lines(k, vals=None): return [LineString(g) for _, t, g, _ in W if k in t and (vals is None or t[k] in vals)]
wpoly = [Polygon(g).buffer(0) for _, t, g, _ in W if t.get("natural") == "water" and t.get("water") == "river"]
wl = []
for _, t, g, _ in W:
    if t.get("waterway") == "river" and t.get("name") in ("早川", "須雲川"):
        wl.append(LineString(g).buffer(5.5 if t["name"] == "早川" else 4, cap_style="flat"))
WATER = unary_union(wpoly+wl).buffer(1).buffer(-1).intersection(corebox)
NSG = "{http://www.opengis.net/gml}"; G = NSG
rp = []
for m in ("77", "78", "87", "88"):
    for _, e in etree.iterparse(str(DATA/f"gml/523960{m}_tran_6697_op.gml"), tag=G+"Polygon"):
        r = [np.array(q.text.split(), float).reshape(-1, 3) for q in e.iter(G+"posList")]; r = [np.array(fwd(q[:, 0], q[:, 1])).T for q in r]
        rp.append(Polygon(r[0], r[1:]).buffer(0)); e.clear()
ROAD = unary_union(rp).intersection(corebox).simplify(.12); log("road m2", int(ROAD.area))
CZR = CZ.copy()
brl = unary_union([LineString(g) for _, t, g, _ in W if t.get("bridge") and (t.get("highway") or t.get("railway")) and LineString(g).distance(Point(-78, -42)) > 5]).buffer(9)
WATER = WATER.difference(ROAD.difference(brl).buffer(1.2)).buffer(-.4).buffer(.4)      # 川沿いの道路に水面を重ねない
CX, CY = np.meshgrid(cx, cy); inw = shapely.contains_xy(WATER.buffer(1.0), CX, CY)
WZ = gaussian_filter(minimum_filter(CZ, 7), 3)+.25
on = shapely.contains_xy(ROAD.difference(brl).buffer(.8), CX, CY).astype(float)      # 路面の横断方向の傾きをならす
for sg_ in (1.6, 2.0): sw = gaussian_filter(on, sg_); sz = gaussian_filter(CZ*on, sg_)/np.maximum(sw, 1e-6); CZ = np.where(on > 0, CZ*.05+sz*.95, CZ)
rd_, ri_ = distance_transform_edt(on < .5, return_indices=True); rd_ = rd_*CSTEP; rl_ = unary_union([LineString(g) for _, t, g, _ in W if t.get("railway") == "rail"]).buffer(2.5)
cut = (CX > -14)&(CX < 185)&(CY > 0)&(CY < 135)&(rd_ < 24); CZ = np.where(cut, np.minimum(CZ, CZ[tuple(ri_)]+.12+np.maximum(0, rd_-17)*1.7), CZ)      # 駅前は線路際まで平ら
# 道路の面が山側の斜面へ乗り上げないよう、車道の中心線の高さを基準に抑える
_car = ("trunk", "secondary", "tertiary", "unclassified", "residential", "service"); _cl = np.zeros(CZ.shape, bool)
for _, t, g, _ in W:
    if t.get("highway") in _car and not t.get("bridge") and not t.get("tunnel"):
        l_ = LineString(g); q_ = np.array([l_.interpolate(s_).coords[0] for s_ in np.arange(0, l_.length, .7)]); i_ = np.rint((q_[:, 0]-CORE[0])/CSTEP).astype(int); j_ = np.rint((q_[:, 1]-CORE[1])/CSTEP).astype(int); m_ = (i_ >= 0)&(j_ >= 0)&(i_ < len(cx))&(j_ < len(cy)); _cl[j_[m_], i_[m_]] = True
_cl &= ~inw; dc_, ci_ = distance_transform_edt(~_cl, return_indices=True); dc_ = dc_*CSTEP; _cap = CZ[tuple(ci_)]+.03+np.maximum(0, dc_-7)*.3; _m = (shapely.contains_xy(ROAD.buffer(1.2), CX, CY)&(dc_ < 10)|shapely.contains_xy(ROAD.buffer(CSTEP*1.6), CX, CY)&(dc_ < 7.5))&(CZ > _cap)&(CZ < _cap+4.5)
log("road cap cells", int((_m&(CZ > _cap+.3)).sum()), "max", round(float((CZ-_cap)[_m].max()), 2)); CZ = np.where(_m, _cap, CZ)
exec(open(ROOT/"scripts/station.py", encoding="utf-8").read().split("#==PART2")[0])      # 駅構内(線路・ホーム)の地盤
# 線路敷: 山裾で砂利がめくれ上がらないよう、縦断をならした平らな帯にして山側は擁壁の勾配で切る
from scipy.ndimage import grey_opening, gaussian_filter1d
_rz = np.full(CZ.shape, np.nan); _hc = RegularGridInterpolator((cy, cx), CZ, bounds_error=False, fill_value=None)
for l_ in shapely.get_parts(shapely.ops.linemerge([LineString(g) for _, t, g, _ in W if t.get("railway") == "rail" and not t.get("bridge") and not t.get("tunnel")]).intersection(corebox)):
    if l_.length < 8: continue
    q_ = np.array([l_.interpolate(s_).coords[0] for s_ in np.arange(0, l_.length, .7)]); z_ = gaussian_filter1d(grey_opening(_hc(q_[:, ::-1]), min(57, len(q_)), mode="nearest"), 12, mode="nearest"); i_ = np.rint((q_[:, 0]-CORE[0])/CSTEP).astype(int); j_ = np.rint((q_[:, 1]-CORE[1])/CSTEP).astype(int); m_ = (i_ >= 0)&(j_ >= 0)&(i_ < len(cx))&(j_ < len(cy)); _rz[j_[m_], i_[m_]] = z_[m_]
_rd, ri2_ = distance_transform_edt(np.isnan(_rz), return_indices=True); _rd = _rd*CSTEP; _t = _rz[tuple(ri2_)]; _ok = ~_in&~inw&~shapely.contains_xy(ROAD.buffer(CSTEP), CX, CY)
log("rail bed max cut", round(float((CZ-_t)[_ok&(_rd < 3.6)].max()), 1)); _ok |= (_rd < 3.1)&~_in&~inw&~shapely.contains_xy(ROAD, CX, CY); CZ = np.where(_ok&(_rd < 3.6), _t, np.where(_ok&(_rd < 14), np.clip(CZ, _t-np.maximum(0, _rd-3.6)*.8, _t+(_rd-3.6)*2.2), CZ))
CZ[inw] = np.minimum(CZ[inw], WZ[inw]-.55)
# 道の下に残る沢筋などの短いくぼみ: 中心線の縦断を16m幅で閉じ、路面をその高さまで埋める
from scipy.ndimage import grey_closing
_ll = shapely.ops.linemerge([LineString(g) for _, t, g, _ in W if t.get("highway") in _car and not t.get("bridge") and not t.get("tunnel")]); _cz = np.full(CZ.shape, np.nan); _hc = RegularGridInterpolator((cy, cx), CZ, bounds_error=False, fill_value=None)
for l_ in shapely.get_parts(_ll):
    q_ = np.array([l_.interpolate(s_).coords[0] for s_ in np.arange(0, l_.length, .7)]); 
    if len(q_) < 30: continue
    z_ = grey_closing(_hc(q_[:, ::-1]), 33, mode="nearest"); i_ = np.rint((q_[:, 0]-CORE[0])/CSTEP).astype(int); j_ = np.rint((q_[:, 1]-CORE[1])/CSTEP).astype(int); m_ = (i_ >= 0)&(j_ >= 0)&(i_ < len(cx))&(j_ < len(cy)); _cz[j_[m_], i_[m_]] = z_[m_]
dq_, qi_ = distance_transform_edt(np.isnan(_cz), return_indices=True); _t = _cz[tuple(qi_)]-.03; _rd = distance_transform_edt(~shapely.contains_xy(ROAD.buffer(1.2), CX, CY))*CSTEP; _t = _t-np.maximum(0, _rd-1.5)*.35; _m = (_rd < 6)&~inw&(dq_*CSTEP < 11)&(CZ < _t-.12)&(CZ > _t-3)
log("road dips filled", int(_m.sum()), "max", round(float((_t-CZ)[_m].max()), 2)); CZ = np.where(_m, _t, CZ)
# 擁壁際で路面が三角に尖るのを防ぐ: 路面の中では隣り合う高低差を勾配30%までに抑える
_r = shapely.contains_xy(ROAD.buffer(1.2).difference(brl.intersection(WATER.buffer(14))), CX, CY)&~inw&(np.hypot(CX+60, CY) < 260); _z = np.where(_r, CZ, 1e9)
for _ in range(30):
    for a_, b_ in ((0, 1), (1, 0), (1, 1), (1, -1)):
        for s_ in (1, -1): _z = np.where(_r, np.minimum(_z, np.roll(_z, (s_*a_, s_*b_), (0, 1))+.3*CSTEP*np.hypot(a_, b_)), 1e9)
_m = _r&(CZ > _z+.15); log("road spikes cut", int(_m.sum()), "max", round(float((CZ-_z)[_m].max()), 2) if _m.any() else 0); CZ = np.where(_m, _z, CZ)
_e, _ei = distance_transform_edt(~_r, return_indices=True); _m = ~_r&shapely.contains_xy(ROAD.buffer(CSTEP*1.45), CX, CY)&~inw&(np.hypot(CX+60, CY) < 260)&(_e < 1.6); CZ = np.where(_m, np.minimum(CZ, CZ[tuple(_ei)]+.3), CZ)      # 路面の三角形が擁壁側の格子点へ引っぱられないように
# 車道橋のたもと: 川岸へ落ち込む路面を橋の高さに保つ
_RS = {q.split('\n', 1)[0]: q.split('\n', 1)[1] for q in open(ROOT/'scripts/railway.py', encoding='utf-8').read().split('#==')[1:]}; _hc = RegularGridInterpolator((cy, cx), CZ, bounds_error=False, fill_value=None); _at0 = lambda q: _hc(np.asarray(q)[..., ::-1]); exec(_RS['TERRAIN'])
_GDS = {q.split('\n', 1)[0]: q.split('\n', 1)[1] for q in open(ROOT/'scripts/guard.py', encoding='utf-8').read().split('#==')[1:]}; exec(_GDS['TERRAIN'])      # 駅の西の鉄橋と坂道
_ends = []
for _, t, g, _ in W:
    if t.get("bridge") and t.get("highway") in ("trunk", "unclassified", "secondary", "service"):
        for e_, f_ in ((g[0], g[1]), (g[-1], g[-2])):
            if corebox.contains(Point(e_)) and not WATER.buffer(-1).contains(Point(e_)): u_ = e_+(e_-f_)/np.hypot(*(e_-f_))*2; _ends.append((e_, float(RegularGridInterpolator((cy, cx), CZ)([[u_[1], u_[0]]])[0])))
def lift(Z):
    Z = Z.copy()
    for e_, z_ in _ends: r_ = np.hypot(CX-e_[0], CY-e_[1]); q_ = z_-.05-np.maximum(0, r_-9)*.25; Z = np.where((r_ < 22)&(q_ > Z)&(q_ < Z+4.5), q_, Z)
    return Z
CZ = np.where(shapely.contains_xy(ROAD.buffer(.8), CX, CY)&~shapely.contains_xy(WATER, CX, CY), lift(CZ), CZ)
_LS = {q.split('\n', 1)[0]: q.split('\n', 1)[1] for q in open(ROOT/'scripts/loop.py', encoding='utf-8').read().split('#==')[1:]}; exec(_LS['TERRAIN'])
_FS = {q.split('\n', 1)[0]: q.split('\n', 1)[1] for q in open(ROOT/'scripts/falls.py', encoding='utf-8').read().split('#==')[1:]}; _GS = {q.split('\n', 1)[0]: q.split('\n', 1)[1] for q in open(ROOT/'scripts/garden.py', encoding='utf-8').read().split('#==')[1:]}; exec(_FS['TERRAIN']); CZ = np.where(shapely.contains_xy(Polygon([(-75.5, -56), (-71, -60), (-60.5, -49), (-65, -44)]).buffer(1), CX, CY), np.minimum(CZ, .88), CZ)      # 玉簾の滝
# 外縁を粗い格子へ線形補間し継ぎ目を消す
k = OSTEP//CSTEP; ocore = LinearNDInterpolator
def snap(edge):
    n = len(edge); base = np.arange(0, n, k); return np.interp(np.arange(n), base, edge[base])
CZ[0], CZ[-1] = snap(CZ[0]), snap(CZ[-1]); CZ[:, 0], CZ[:, -1] = snap(CZ[:, 0]), snap(CZ[:, -1]); CZ0[0], CZ0[-1], CZ0[:, 0], CZ0[:, -1] = CZ[0], CZ[-1], CZ[:, 0], CZ[:, -1]
i0 = int(round((CORE[0]-OUTER[0])/OSTEP)); j0 = int(round((CORE[1]-OUTER[1])/OSTEP))
nx = (CORE[2]-CORE[0])//OSTEP; ny = (CORE[3]-CORE[1])//OSTEP
OZ[j0:j0+ny+1, i0:i0+nx+1] = CZ[::k, ::k]
hcore = RegularGridInterpolator((cy, cx), CZ, bounds_error=False, fill_value=None)
hroad = RegularGridInterpolator((cy, cx), CZ0, bounds_error=False, fill_value=None); houter = RegularGridInterpolator((oy, ox), OZ, bounds_error=False, fill_value=None)
def ground(x, y):
    q = np.stack([np.ravel(y), np.ravel(x)], 1); c = (q[:, 1] >= CORE[0])&(q[:, 1] <= CORE[2])&(q[:, 0] >= CORE[1])&(q[:, 0] <= CORE[3])
    z = np.where(c, hcore(q), houter(q)); w = shapely.contains_xy(ROADW, q[:, 1], q[:, 0]); return np.where(w, hroad(q), z) if w.any() else z
exec(_GDS['GROUND'])
def gridtris(xs, ys, Z, hole=None):
    X, Y = np.meshgrid(xs, ys); V = np.stack([X, Y, Z], -1).reshape(-1, 3); n = len(xs)
    j, i = np.meshgrid(np.arange(len(ys)-1), np.arange(n-1), indexing="ij")
    if hole: m = ~((j >= hole[1])&(j < hole[1]+hole[3])&(i >= hole[0])&(i < hole[0]+hole[2])); j, i = j[m], i[m]
    a = (j*n+i).ravel(); F = np.concatenate([np.stack([a, a+1, a+n+1], 1), np.stack([a, a+n+1, a+n], 1)])
    return V, F
def uvof(p, b): return np.stack([(p[..., 0]-b[0])/(b[2]-b[0]), (p[..., 1]-b[1])/(b[3]-b[1])], -1)
Vc, Fc = gridtris(cx, cy, CZ); Vo, Fo = gridtris(ox, oy, OZ, (i0, j0, nx, ny))
put("terrain_core", Vc[Fc], uvof(Vc[Fc], CORE)); put("terrain_outer", Vo[Fo], uvof(Vo[Fo], OUTER))

# ---------- 建物 ----------
NS = {"b": "http://www.opengis.net/citygml/building/2.0", "g": "http://www.opengis.net/gml"}
G = "{http://www.opengis.net/gml}"; B = "{http://www.opengis.net/citygml/building/2.0}"
def ring(e):
    a = np.array(e.find(f".//{G}posList").text.split(), float).reshape(-1, 3)[:-1]; x, y = fwd(a[:, 0], a[:, 1])
    return np.stack([x, y, a[:, 2]-H0], 1)
def poly3(pg):
    r = [ring(pg.find(G+"exterior"))]+[ring(h) for h in pg.findall(G+"interior")]
    return r
def normal(r):
    q = np.roll(r, -1, 0); n = np.array([((r[:, 1]-q[:, 1])*(r[:, 2]+q[:, 2])).sum(), ((r[:, 2]-q[:, 2])*(r[:, 0]+q[:, 0])).sum(), ((r[:, 0]-q[:, 0])*(r[:, 1]+q[:, 1])).sum()])
    l = np.linalg.norm(n); return n/l if l > 1e-6 else None
def tess(rs):
    n = normal(rs[0])
    if n is None: return None, None
    a = np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0]); a /= np.linalg.norm(a); b = np.cross(n, a)
    V = np.concatenate(rs); f = earcut.triangulate_float64(np.stack([V@a, V@b], 1), np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1, 3)
    if len(f) == 0: return None, None
    t = V[f]; c = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    fl = (c@n) < 0; t[fl] = t[fl][:, ::-1]
    return t, n
WP = []; HS = []; ZB = []; wuv3 = []; rid = []; roofs, walls, wuv, wuv2, foot, bl = [], [], [], [], [], []; nl2 = 0
for m in ("77", "78", "87", "88"):
    for _, e in etree.iterparse(str(DATA/f"gml/523960{m}_bldg_6697_op.gml"), tag=B+"Building"):
        R, S = [], []
        for t, L in ((B+"RoofSurface", R), (B+"WallSurface", S)):
            for s in e.iter(t): L += [poly3(p) for p in s.iter(G+"Polygon")]
        if R: nl2 += 1
        else:
            for p in e.findall(f"{B}lod1Solid//{G}Polygon"):
                r = poly3(p); n = normal(r[0])
                if n is None: continue
                if abs(n[2]) < .5: S.append(r)
                else: R.append(r)
            if R: zt = max(r[0][:, 2].max() for r in R); R = [r for r in R if r[0][:, 2].max() > zt-.5]
        if not R: e.clear(); continue
        gid = e.get(G+"id"); h = (zlib.crc32(gid.encode())%9973)/9973
        z0 = min([r[0][:, 2].min() for r in S+R]); eave = np.median([r[0][:, 2].max() for r in S])-z0 if S else 3
        fp = unary_union([Polygon(r[0][:, :2]).buffer(0) for r in R]); foot.append(fp); c = fp.centroid
        zg = float(ground(c.x, c.y)[0])
        zb = float(np.clip(zg-.1, z0, max(z0, z0+eave-2.6))); ZB.append(zb); HS.append(h)   # 1階の床の高さ(地面に埋まる分を除く)
        bl.append((c.x, c.y, z0, z0+eave, fp.area, zg))
        for r in R:
            t, n = tess(r)
            if t is None: continue
            if n[2] < 0: t = t[:, ::-1]
            roofs.append(t); rid.append(np.full(len(t), len(foot)-1))
        for r in S:
            t, n = tess(r)
            if t is None: continue
            d = np.array([-n[1], n[0]]); d /= max(np.linalg.norm(d), 1e-6); u = t[..., :2]@d; u -= (r[0][:, :2]@d).min()
            ul = r[0][:, :2]@d; Lw = np.ptp(ul); wuv3.append(np.broadcast_to([(len(foot)-.5)/2048, min(Lw, 100)/100], t.shape[:2]+(2,)))
            if abs(n[2]) < .3 and Lw > 1: WP.append((len(foot)-1, r[0][ul.argmin(), :2], r[0][ul.argmax(), :2], n[:2]/np.linalg.norm(n[:2]), r[0][:, 2].min(), r[0][:, 2].max(), Lw, r[0][ul < ul.min()+.15, 2].max(), r[0][ul > ul.max()-.15, 2].max()))
            walls.append(t); wuv.append(np.stack([u, t[..., 2]-zb], -1)); wuv2.append(np.broadcast_to([h, min(max(z0+eave-zb, 2.6), 60)/60], t.shape[:2]+(2,)))
        e.clear()
# PLATEAUの不正な屋根面(1頂点だけ地面に落ちた三角形)を除き、駅ホームは scripts/station.py + parts_station.py で立体に作る
roofs, rid = np.concatenate(roofs), np.concatenate([np.atleast_1d(r) for r in rid]).astype(int); _n = np.cross(roofs[:, 1]-roofs[:, 0], roofs[:, 2]-roofs[:, 0]); _nz = abs(_n[:, 2])/np.maximum(np.linalg.norm(_n, axis=1), 1e-9); _lo = roofs[..., 2].min(1); _hi = roofs[..., 2].max(1); _z0 = np.array([b[2] for b in bl])[rid]
_bad = (_nz < .5)&(_hi-_lo > 6)&(_lo < _z0+.6)&(np.linalg.norm(_n, axis=1)/2 > 25); _bad |= (_nz < .6)&(_hi-_lo > 8)&(_lo < 0)&(np.hypot(roofs[..., 0].mean(1)-60, roofs[..., 1].mean(1)-60) < 60); log("bad roof faces", int(_bad.sum())); roofs, rid = roofs[~_bad], rid[~_bad]
incore = shapely.contains_xy(corebox, roofs[..., 0].mean(1), roofs[..., 1].mean(1))   # 屋根の書き出しは写真補正後
exec(open(ROOT/"scripts/station.py", encoding="utf-8").read().split("#==PART2")[1])      # 波形屋根の棟を元データから外し、立体の部品に置き換える

# 車道の真上に単独で建つ「建物」(元データの誤りとみられる)は除く
OVER = [k for k, f in enumerate(foot) if 25 < f.area < 160 and f.intersection(ROAD).area > .92*f.area and bl[k][3]-bl[k][5] > 9]+[k for k, f in enumerate(foot) if f.contains(Point(-70.6, -54.2)) or f.contains(Point(-66.5, -49.1))]      # +駅前の階段・エレベーター塔(建物ではなく yudeck.py で造形)
for k in OVER:
    log("removed (on road)", k, foot[k].centroid.coords[0], round(foot[k].area)); foot[k] = foot[k].centroid.buffer(.01); bl[k] = (*bl[k][:4], .01, bl[k][5])
_kp = [j for j in range(len(walls)) if int(wuv3[j].flat[0]*2048) not in OVER]; walls, wuv, wuv2, wuv3 = ([a_[j] for j in _kp] for a_ in (walls, wuv, wuv2, wuv3)); _kr = ~np.isin(rid, OVER); roofs, rid, incore = roofs[_kr], rid[_kr], incore[_kr]
WP = [q for q in WP if q[0] not in OVER]
exec(open(ROOT/"scripts/sounji.py", encoding="utf-8").read())      # 早雲寺一帯
_TS = {q.split('\n', 1)[0]: q.split('\n', 1)[1] for q in open(ROOT/'scripts/takumi.py', encoding='utf-8').read().split('#==')[1:]}; exec(_TS['CUT']); _KS = {q.split('\n', 1)[0]: q.split('\n', 1)[1] for q in open(ROOT/'scripts/kagosei.py', encoding='utf-8').read().split('#==')[1:]}; exec(_KS['CUT']); _NS = {q.split('\n', 1)[0]: q.split('\n', 1)[1] for q in open(ROOT/'scripts/tensei.py', encoding='utf-8').read().split('#==')[1:]}; exec(_NS['CUT']); _KT = {q.split('\n', 1)[0]: q.split('\n', 1)[1] for q in open(ROOT/'scripts/taki.py', encoding='utf-8').read().split('#==')[1:]}; exec(_KT['CUT'])      # 匠海・籠淸
put("wall", np.concatenate(walls), np.concatenate(wuv), np.concatenate(wuv2), np.concatenate(wuv3)); bl = np.array(bl)
log("buildings", len(foot), "LOD2", nl2, "基部と地形の差 median/5%/95%", np.percentile(bl[:, 2]-bl[:, 5], [50, 5, 95]).round(2))
FOOT = unary_union(foot+SJ_SOLID); footc = FOOT.intersection(corebox)

# ---------- 橋 ----------
width = dict(motorway=9.5, trunk=9, trunk_link=6, secondary=8, tertiary=6.5, unclassified=5, residential=4.5, service=4, pedestrian=4, footway=2.4, path=1.8, steps=2, track=3)
raised = set(); br = [(i, t, g, n) for i, t, g, n in W if t.get("bridge") and (t.get("highway") in width or t.get("railway") == "rail") and corebox.intersects(LineString(g))]
stc = Polygon(byid[235933667][2]).centroid
for i, t, g, n in br:      # 駅前の歩道橋群 (川を渡らない歩行者橋) は2階レベル
    if t.get("highway") in ("pedestrian", "footway") and LineString(g).distance(stc) < 130 and not LineString(g).intersects(WATER):
        raised |= {tuple(g[0].round(1)), tuple(g[-1].round(1))}; log("raised", i, t.get("name"), g[0].round(), g[-1].round())
chains = {}
for i, t, g, n in br:
    kind = t.get("highway") or "rail"; chains.setdefault((kind, "" if kind != "steps" else i), []).append(LineString(g))
deck, side, DECKS = [], [], []; DT, DU = [], []; rside = []; YDL, YST = [], []; _YS = {q.split('\n', 1)[0]: q.split('\n', 1)[1] for q in open(ROOT/'scripts/yudeck.py', encoding='utf-8').read().split('#==')[1:]}
exec(open(ROOT/'scripts/details.py', encoding='utf-8').read().split('#==PART2')[0])
for (kind, _), ls in chains.items():
    ml = linemerge(ls) if len(ls) > 1 else ls[0]
    for l in (ml.geoms if ml.geom_type == "MultiLineString" else [ml]):
        L = l.length
        if L < 3: continue
        ends = [np.array(l.coords[0]), np.array(l.coords[-1])]; ze = []
        dirs = [np.array(l.coords[1])-ends[0], np.array(l.coords[-2])-ends[1]]
        for p, d in zip(ends, dirs):
            q = p-d/np.linalg.norm(d)*2; z = float(ground(q[0], q[1])[0])
            if any(np.hypot(*(np.array(r)-p)) < 1.5 for r in raised): z = float(ground(p[0], p[1])[0])+5.6
            ze.append(z)
        n = max(2, int(L/3)+1); s = np.linspace(0, L, n); c = np.array([l.interpolate(q).coords[0] for q in s]); z = np.interp(s, [0, L], ze)
        z = np.maximum(z, ground(c[:, 0], c[:, 1])+.06) if kind != "steps" else z
        hw = (5 if kind == "rail" else width[kind])/2; d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1)
        red = kind == "footway" and LineString(c).intersects(WATER) and np.hypot(*(c.mean(0)-np.array([60, -62]))) < 60; hw = 2.7 if red else 3.55 if kind == "secondary" and np.hypot(*(c.mean(0)-np.array([451, 47]))) < 9 else hw
        a, b = c+nn*hw, c-nn*hw; v = lambda q, dz: np.column_stack([q, z+dz]); made = LineString(c).length > 20 and kind not in ('steps', 'rail')
        def strip(p, q, o): 
            for i in range(n-1): o += [[p[i], q[i], q[i+1]], [p[i], q[i+1], p[i+1]]]
        if kind == "rail" and l.distance(Point(-78, -42)) < 5: continue      # 駅の西の鉄橋は guard.py で作る
        if kind != "rail" and max(np.array(ze)-ground(np.array(ends)[:, 0], np.array(ends)[:, 1])) > 4: (YST if kind == 'steps' and l.distance(Point(8, 15)) < 25 else YDL if kind != 'steps' else []).append(l); DECKS.append((l, l.buffer(hw, cap_style="flat"), ze, L, kind)); continue
        keep_side, side = side, ([] if red else side)
        th = .35 if kind in ("footway", "steps", "path", "pedestrian") else .9
        strip(v(a, .07), v(b, .07), deck)
        if not made: strip(v(b, -th), v(a, -th), side); strip(v(a, -th), v(a, .07), side); strip(v(b, .07), v(b, -th), side)
        if kind not in ("rail",) and not made:
            pal_ = 8 if red else 0 if kind not in ("footway", "steps", "path", "pedestrian", "trunk", "motorway") else 3
            for q, sg in ((a, 1), (b, -1)): balustrade(q, q-nn*sg*.2, z, n, pal_)
        if False:
            for q, sg in ((a, 1), (b, -1)):       # 高欄
                qi = q-nn*sg*.18; strip(v(q, 0), v(q, 1.05), side) if sg > 0 else strip(v(q, 1.05), v(q, 0), side)
                strip(v(q, 1.05), v(qi, 1.05), side) if sg > 0 else strip(v(qi, 1.05), v(q, 1.05), side); strip(v(qi, 1.05), v(qi, 0), side) if sg > 0 else strip(v(qi, 0), v(qi, 1.05), side)
        if red: side = keep_side; log('ajisai bridge', c.mean(0).round())
        if False: DT.append(np.array(side)); DU.append(np.full((len(side), 3, 2), [(8+.5)/32, 0])); side = keep_side; log('red bridge', c.mean(0).round())
        DECKS.append((l, l.buffer(hw, cap_style="flat"), ze, L, kind))
exec(_YS['DECK'])      # 駅前の歩道橋と階段
put("bridge_deck", deck); put("bridge_side", side); log("bridges", len(DECKS))
BRN_ = dict(bra=(140.86, 17.57), brb=(-307.3, -195.33), brc=(-299.01, -304.61), brd=(-797.03, -22.35), bre=(-701.89, -22.19), brf=(-603.29, -36.86), brg=(-385.73, -114.53), brh=(-370.15, -127.07), bri=(-796.8, -728.11), brj=(-655.4, -677.02), brk=(-305.32, -197.63), brl=(50.4, -27.13), brm=(-749.64, -450.06), brn=(-797.2, -712.9), bro=(451.5, 47), brp=(447.5, 50))      # 造形する橋の中央の位置
def bridge_ids():
    """部品名 -> DECKS の番号"""
    o = {}; m_ = [np.array(q[0].interpolate(.5, normalized=True).coords[0]) for q in DECKS]
    for k_, p_ in BRN_.items():
        r_ = [(np.hypot(*(m-np.array(p_))), i) for i, m in enumerate(m_) if DECKS[i][3] > 15 and i not in o.values() and (k_ not in ("brk", "brl", "brp") or DECKS[i][4] == "footway") and (k_ in ("brk", "brl", "brp") or DECKS[i][4] != "footway")]; d_, i_ = min(r_)
        if d_ < 9: o[k_] = i_
        else: log("bridge not found", k_, round(d_, 1))
    return o
def deck_info():
    o = []; ids_ = {i: k for k, i in bridge_ids().items()}
    for i_, (l, pg, ze, L, kind) in enumerate(DECKS):
        t = np.linspace(0, L, 25); c = np.array([l.interpolate(q).coords[0] for q in t]); o.append(dict(name=ids_.get(i_, ''), kind=kind, L=round(L, 2), hw=round(pg.area/L/2, 2), z=[round(float(q), 2) for q in ze], c=c.round(2).tolist(), ge=[round(float(ground(*(l.coords[0]+e_*3.2))[0]), 2) for e_ in [(np.array(l.coords[0])-np.array(l.coords[1]))/np.hypot(*(np.array(l.coords[0])-np.array(l.coords[1])))]]+[round(float(ground(*(l.coords[-1]+e_*3.2))[0]), 2) for e_ in [(np.array(l.coords[-1])-np.array(l.coords[-2]))/np.hypot(*(np.array(l.coords[-1])-np.array(l.coords[-2])))]], g=ground(c[:, 0], c[:, 1]).round(2).tolist(), w=[bool(WATER.contains(Point(q))) for q in c]))
    return o
json.dump(deck_info(), open(ROOT/"data/decks.json", "w"))
def surface(x, y):
    z = ground(x, y); x, y = np.ravel(x), np.ravel(y)
    for l, pg, ze, L, kind in DECKS:
        if kind == "rail": continue
        for i in np.flatnonzero(shapely.contains_xy(pg.buffer(.3), x, y)):
            z[i] = max(z[i], np.interp(l.project(Point(x[i], y[i])), [0, L], ze)+.07)
    return z

# ---------- 道路・線路・水面 (地形三角形で切断し密着) ----------
Tc = Vc[Fc][..., :2]; TP = shapely.polygons(np.concatenate([Tc, Tc[:, :1]], 1)); TREE = shapely.STRtree(TP)
Oz = CZ
def drape(geom, zgrid, off):
    f = RegularGridInterpolator((cy, cx), zgrid, bounds_error=False, fill_value=None); out = []
    parts = shapely.get_parts(shapely.make_valid(geom)); parts = parts[shapely.get_type_id(parts) == 3]
    hit = TREE.query(parts, predicate="intersects"); shapely.prepare(parts); ful = shapely.covers(parts[hit[0]], TP[hit[1]])
    out.append(Tc[hit[1][ful]]); I = shapely.get_parts(shapely.intersection(parts[hit[0][~ful]], TP[hit[1][~ful]]))
    I = I[(shapely.get_type_id(I) == 3)&(shapely.area(I) > .004)]
    for p in I:
        r = [np.array(p.exterior.coords)[:-1]]+[np.array(h.coords)[:-1] for h in p.interiors]; V = np.concatenate(r)
        out.append(V[earcut.triangulate_float64(V, np.cumsum([len(q) for q in r]).astype(np.uint32)).reshape(-1, 3)])
    t = np.concatenate(out); a = (t[:, 1, 0]-t[:, 0, 0])*(t[:, 2, 1]-t[:, 0, 1])-(t[:, 1, 1]-t[:, 0, 1])*(t[:, 2, 0]-t[:, 0, 0]); t[a < 0] = t[a < 0][:, ::-1]; t = t[abs(a) > .002]
    # 高さは格子三角形の平面と一致させる(対角線 a->a+n+1)
    fx = np.clip((t[..., 0]-CORE[0])/CSTEP, 0, len(cx)-1.000001); fy = np.clip((t[..., 1]-CORE[1])/CSTEP, 0, len(cy)-1.000001); ctr = np.stack([fx.mean(1), fy.mean(1)], 1); i = np.floor(ctr[:, 0]).astype(int); j = np.floor(ctr[:, 1]).astype(int)
    u, w = fx-i[:, None], fy-j[:, None]; z00, z10, z01, z11 = (zgrid[j+q, i+p][:, None] for q, p in ((0, 0), (0, 1), (1, 0), (1, 1)))
    low = ((u-w).mean(1) >= 0)[:, None]; z = np.where(low, z00+(z10-z00)*u+(z11-z10)*w, z00+(z01-z00)*w+(z11-z01)*u)
    return np.concatenate([t, (z+off)[..., None]], -1)
dk = unary_union([d[1] for d in DECKS if d[4] not in ("steps",) and max(d[2]) < 1e9]); over = WATER.buffer(4)
_und = []      # 橋の下の河川敷へ落ち込む路面は取り除く
for l, pg, ze, L, kind in DECKS:
    if kind in ("steps", "rail") or L < 15 or not l.buffer(6).intersects(WATER): continue      # 道路をまたぐ歩道橋の下は路面を残す
    s_ = np.arange(0, L, 1.); q_ = np.array([l.interpolate(v).coords[0] for v in s_]); lo_ = np.interp(s_, [0, L], ze)-RegularGridInterpolator((cy, cx), CZ0, bounds_error=False, fill_value=None)(q_[:, ::-1]) > 1.1
    if lo_.any() and np.ptp(s_[lo_]) > 3: _und.append(shapely.ops.substring(l, s_[lo_].min(), s_[lo_].max()).buffer(pg.area/L/2+(8 if pg.area/L > 6.5 else 2.5), cap_style="flat"))
ROADG = ROAD.difference(unary_union(_und)).difference(dk.intersection(over)).difference(WATER).difference(unary_union([d[1] for d in DECKS if d[4] == "rail"]))
RZ = lift(CZ0); exec(_LS['LOTS']); exec(_GDS['ROAD'])
_rf = [drape(ROADG, RZ, .05)]
for l, pg, ze, L, kind in DECKS:      # 橋のたもとの、道路と橋面のすき間を橋の高さで埋める
    if kind in ("trunk", "unclassified", "secondary", "service"):
        for e_, z_ in ((l.coords[0], ze[0]), (l.coords[-1], ze[1])):
            q_ = ROAD.intersection(Point(e_).buffer(13)).difference(ROADG).difference(unary_union([d[1] for d in DECKS if d[4] != "rail"]))
            if q_.area > .5: _rf.append(drape(q_.buffer(.05), RZ, .055))
_rf.append(drape(LOTU, CZ, .04)); _rf.append(ustrip(-UWR-.05, UWL+.3, .05)); _rf = np.concatenate(_rf); _n = np.cross(_rf[:, 1]-_rf[:, 0], _rf[:, 2]-_rf[:, 0]); _ok = np.abs(_n[:, 2]) > .76*np.linalg.norm(_n, axis=1); _m = _rf.mean(1); _ok &= ~(shapely.contains_xy(LineString([(459.5, 68.8), (447, 36)]).buffer(16), _m[:, 0], _m[:, 1]) & (_m[:, 2] < -9.0)); log("steep road faces removed", int((~_ok).sum())); put("road", _rf[_ok])      # 斜面へ垂れた路面は地面を見せる
exec(_RS['TRACK'])
put("water", drape(WATER, WZ, 0))

# ---------- 写真の補正 / 地面用インペイント ----------
def dehaze(im, sc):
    a = im.astype(np.float32)/255; H, Wd = a.shape[:2]; q = 8     # かすみ・明るさムラは1/8解像度で推定
    sm = np.asarray(Image.fromarray(im).resize((Wd//q, H//q), Image.BOX), np.float32)/255
    up = lambda m: np.asarray(Image.fromarray(m.astype(np.float32)).resize((Wd, H), Image.BILINEAR))
    los = np.stack([gaussian_filter(minimum_filter(sm[..., c], 7), sc/q) for c in range(3)], -1); mu = gaussian_filter(np.clip(sm-los*.88, 0, 1).mean(-1), sc*1.5/q)
    a = np.clip(a-np.stack([up(los[..., c]) for c in range(3)], -1)*.88, 0, 1); gain = (.23/np.clip(up(mu), .06, 1))[..., None]**.75
    a = np.clip(a*np.clip(gain, .7, 3.2), 0, 1); g = a.mean(-1, keepdims=True); return np.clip(g+(a-g)*1.12, 0, 1)
def mask(geom, b, w, h):
    im = Image.new("L", (w, h)); d = ImageDraw.Draw(im); f = lambda c: [((x-b[0])/(b[2]-b[0])*w, (b[3]-y)/(b[3]-b[1])*h) for x, y in c]
    for p in shapely.get_parts(geom):
        if p.geom_type != "Polygon" or p.is_empty: continue
        d.polygon(f(p.exterior.coords), fill=255)
        for q in p.interiors: d.polygon(f(q.coords), fill=0)
    return np.asarray(im) > 127
ims = {}
for nm, b in (("core", CORE), ("outer", OUTER)):
    a = dehaze(np.asarray(Image.open(DATA/f"photo_{nm}.png")), 60); h, w = a.shape[:2]; ims[nm] = a
# 地面: 写真の色はそのまま貼らず、草地/舗装/土 の割合だけを読み取る(質感は画面側で描く)。R=舗装 G=緑 B=明るさ
for nm, b in (("core", CORE), ("outer", OUTER)):
    a = ims[nm]; h, w = a.shape[:2]; k_ = (b[2]-b[0])/w; ft_ = footc if nm == "core" else unary_union(list(foot)); bad = mask(ft_.buffer(1.6), b, w, h)|mask(ROAD.union(LOTU), b, w, h)
    g_ = a[..., 1]-np.maximum(a[..., 0], a[..., 2])*1.0; st_ = a.max(-1)-a.min(-1); lm = a.mean(-1); gw_ = 1/(1+np.exp(-(g_-.004)/.008)); br_ = 1/(1+np.exp(-(a[..., 0]-a[..., 2]-.055)/.012)); gy_ = (1-gw_)*(1-br_)
    ww = (~(bad|(mask(WATER.buffer(2), b, w, h)))).astype(np.float32); sg_ = 2.4/k_; dn_ = gaussian_filter(ww, sg_)+1e-4; dn2 = gaussian_filter(ww, sg_*4)+1e-4; o_ = []
    for c_, df in ((gy_, .5), (gw_, .3), (lm, .33)): near_ = gaussian_filter(c_*ww, sg_)/dn_; far__ = gaussian_filter(c_*ww, sg_*4)/dn2; q_ = np.clip(dn_*5, 0, 1); r_ = np.clip(dn2*5, 0, 1); o_.append(near_*q_+(far__*r_+df*(1-r_))*(1-q_))
    Image.fromarray((np.clip(np.stack(o_, -1), 0, 1)*255).astype(np.uint8)).save(DATA/f"class_{nm}.png")
log("textures")

# ---------- 屋根 (写真に樹木が写る=撮影時期違い等の屋根は無地瓦へ) ----------
A_ = np.abs(np.cross(roofs[:, 1]-roofs[:, 0], roofs[:, 2]-roofs[:, 0])[:, 2])/2; mc = roofs.mean(1); col = np.zeros((len(roofs), 3))
for nm, b, mk in (("core", CORE, incore), ("outer", OUTER, ~incore)):
    im = ims[nm]; hh, ww = im.shape[:2]; pts = np.concatenate([mc[:, None]*.5+roofs*.5, mc[:, None]], 1); uv = np.clip(uvof(pts, b), 0, .9999)
    col[mk] = im[((1-uv[..., 1])*hh).astype(int).clip(0, hh-1), (uv[..., 0]*ww).astype(int)].mean(1)[mk]
gw = np.array([np.bincount(rid, A_*col[:, k], len(foot)) for k in range(3)]).T/np.maximum(np.bincount(rid, A_, len(foot)), .01)[:, None]
for nm, b in (("core", CORE), ("outer", OUTER)):      # 屋根: 1棟ごとの平均色で塗る(写真の滲み・隣の影や樹木を持ち込まない)
    im = ims[nm]; h, w = im.shape[:2]; I_ = Image.new("I", (w, h), 0); D_ = ImageDraw.Draw(I_)
    for i_, F_ in enumerate(foot):
        for f_ in shapely.get_parts(F_): f_.geom_type == "Polygon" and D_.polygon([((x-b[0])/(b[2]-b[0])*w, (b[3]-y)/(b[3]-b[1])*h) for x, y in f_.exterior.coords], fill=i_+1)
    L_ = np.asarray(I_); ix_ = distance_transform_edt(L_ == 0, return_distances=False, return_indices=True); L_ = L_[tuple(ix_)]; c_ = np.vstack([[.3, .3, .3], gw]); y_ = c_.mean(1, keepdims=True); c_ = np.clip(y_, .16, .60)+(c_-y_)*np.where(c_.max(1, keepdims=True)-c_.min(1, keepdims=True) > .09, 1.15, .6); Image.fromarray((np.clip(c_, 0, 1)[L_]*255).astype(np.uint8)).save(DATA/f"roof_{nm}.png")
veg = (gw[:, 1] > gw[:, 0]*1.05)&(gw[:, 1] > gw[:, 2]*1.08)&(gw.mean(1) < .34) | (gw.mean(1) < .12); pl = veg[rid]; log("plain roofs", int(veg.sum()), "/", len(veg))
ROOFC = [[.30, .31, .33] if veg[k_] else np.clip(gw[k_], 0, 1).round(3).tolist() for k_ in range(len(foot))]      # 軒・棟瓦に使う屋根の平均色(details.py で facades.json へ書く)
put("roof_core", roofs[incore&~pl], uvof(roofs[incore&~pl], CORE)); put("roof_outer", roofs[~incore&~pl], uvof(roofs[~incore&~pl], OUTER)); put("roof_plain", roofs[pl])

# ---------- 樹木 ----------
s = 6.3; X, Y = np.meshgrid(np.arange(CORE[0]+4, CORE[2]-4, s), np.arange(CORE[1]+4, CORE[3]-4, s)); X = X+rng.uniform(-2.4, 2.4, X.shape); Y = Y+rng.uniform(-2.4, 2.4, Y.shape); X, Y = X.ravel(), Y.ravel()
a = ims["core"]; nh_, nw_ = a.shape[:2]; sa = np.stack([gaussian_filter(a[..., c], 3) for c in range(3)], -1); px = np.clip(((X-CORE[0])/(CORE[2]-CORE[0])*nw_).astype(int), 0, nw_-1); py = np.clip(((CORE[3]-Y)/(CORE[3]-CORE[1])*nh_).astype(int), 0, nh_-1); c = sa[py, px]
green = (c[:, 1] > c[:, 0]*1.06)&(c[:, 1] > c[:, 2]*1.04)&(c.mean(1) < .42)
bad = unary_union([footc.buffer(2.2), ROAD.buffer(1.6), WATER.buffer(1.5), rail.buffer(3.5), dk.buffer(2)]); shapely.prepare(bad)
ok = green & ~shapely.contains_xy(bad, X, Y); X, Y, c = X[ok], Y[ok], c[ok]; dB = shapely.distance(shapely.points(X, Y), footc)
hgt = np.clip(rng.normal(10.5, 2.4, len(X)), 5, 17)*np.where(dB < 25, .62, 1); Zt = ground(X, Y)
trees = np.column_stack([X*10, Zt*10, -Y*10, hgt*10, rng.uniform(0, 100, len(X)), np.clip(c*255, 0, 255)]).round().astype(np.int16); trees.tofile(ROOT/"public/trees.bin"); log("trees", len(trees))

# ---------- 経路 ----------
adj = {}; shapely.prepare(FOOT)
for i, t, g, nd in W:
    hw = t.get("highway")
    if not hw or hw.startswith("motorway") or hw == "trunk_link" or t.get("access") in ("private", "no") or t.get("foot") == "no": continue
    f = dict(steps=2.2, trunk=.6, path=1.6, track=1.6, service=1.5, footway=1.3).get(hw, 1)
    for p, q in zip(g[:-1], g[1:]):
        p, q = tuple(p.round(2)), tuple(q.round(2)); d = np.hypot(p[0]-q[0], p[1]-q[1]); d *= 1+5*FOOT.intersection(LineString([p, q])).length/max(d, .01) if d > .01 and corebox.contains(Point(p)) else 1; adj.setdefault(p, []).append((q, d*f)); adj.setdefault(q, []).append((p, d*f))
st = Polygon(byid[235933667][2]); goalp = Polygon(byid[1227363441][2])
# 最大連結成分に限定
comp, seen = [], set()
for v in adj:
    if v in seen: continue
    q, cc = [v], {v}
    while q:
        for y, _ in adj[q.pop()]:
            if y not in cc: cc.add(y); q.append(y)
    seen |= cc; comp = max(comp, list(cc), key=len)
N = np.array(comp); big = {v: 1 for i, t, g, nd in W if t.get("highway") in ("trunk", "unclassified", "residential", "secondary", "service", "pedestrian", "footway", "tertiary") for v in map(tuple, g.round(2))}
N = np.array([v for v in comp if tuple(v) in big and not FOOT.contains(Point(v))])
gc = goalp.centroid; A = tuple(N[np.hypot(N[:, 0]-24, N[:, 1]-37).argmin()]); Z_ = tuple(N[np.argmin(shapely.distance(shapely.points(N), goalp))])
D, prev, Q = {A: 0}, {}, [(0, A)]
while Q:
    d, v = heapq.heappop(Q)
    if v == Z_: break
    if d > D[v]: continue
    for u, w_ in adj[v]:
        if d+w_ < D.get(u, 1e9): D[u] = d+w_; prev[u] = v; heapq.heappush(Q, (d+w_, u))
path = [Z_]
while path[-1] != A: path.append(prev[path[-1]])
R = LineString(path[::-1]); _ok = unary_union([ROAD, dk.buffer(.1)]).buffer(-.9).difference(unary_union([f for k, f in enumerate(foot) if k not in OVER]).buffer(1.1)); shapely.prepare(_ok)      # 道の外・建物の角に入った点は道の内側へ
_q = np.array([R.interpolate(q).coords[0] for q in np.arange(0, R.length, 1)]+[R.coords[-1]]); _far = np.arange(len(_q)) < len(_q)-14; _mv = 0
for _k in np.flatnonzero(_far & (shapely.distance(shapely.points(_q), _ok) > .05)):
    _p = shapely.ops.nearest_points(_ok, Point(_q[_k]))[0]
    if _p.distance(Point(_q[_k])) < 9: _q[_k] = _p.coords[0]; _mv += 1
_s = np.stack([gaussian_filter1d(_q[:, k], 1.5, mode="nearest") for k in (0, 1)], 1); _s[0], _s[-1] = _q[0], _q[-1]; R = LineString(_s); log("route moved", _mv, "length", round(R.length)); rs = np.arange(0, R.length, 3); RP = np.array([R.interpolate(q).coords[0] for q in rs]+[R.coords[-1]]); RZ = surface(RP[:, 0], RP[:, 1])
log("route m", R.length, "start", A, "goal road", Z_, "inside bldg pts", [tuple(p.round()) for p in RP[shapely.contains_xy(FOOT, RP[:, 0], RP[:, 1])]])

# ---------- 街灯・提灯 ----------
lamps = []
for i, t, g, nd in W:
    hw = t.get("highway")
    if hw not in ("trunk", "secondary", "tertiary", "unclassified", "residential", "service", "pedestrian", "footway") or t.get("tunnel") or t.get("bridge"): continue
    l = LineString(g).intersection(corebox)
    for l in shapely.get_parts(l):
        for kk, q in enumerate(np.arange(8, l.length, 27)):
            p, p2 = np.array(l.interpolate(q).coords[0]), np.array(l.interpolate(q+.5).coords[0]); d = p2-p
            if np.hypot(*d) < .1: continue
            nrm = np.array([-d[1], d[0]])/np.hypot(*d)*(1 if kk%2 else -1); lamps.append(np.append(p+nrm*(width[hw]/2+.35), np.arctan2(-nrm[1], -nrm[0])))
def offroad(p, nrm, gap=.3, far=11):      # 車道に立たないよう外へずらす
    for s in np.arange(0, far, .3):
        q = Point(p+nrm*s)
        if ROAD.distance(q) > gap: return p+nrm*s
    return None
_l = []
for l in lamps:
    q = offroad(l[:2], -np.array([np.cos(l[2]), np.sin(l[2])]))
    if q is not None: _l.append([*q, l[2]])
for k_, q in enumerate(np.arange(6, 300, 24)):      # 駅前通りは歩道の上に街灯を両側交互に
    p, p2 = np.array(R.interpolate(q).coords[0]), np.array(R.interpolate(q+1).coords[0]); d = p2-p; nr = np.array([-d[1], d[0]])/np.hypot(*d)*(1 if k_ % 2 else -1); _l.append([*(p+nr*3.9), np.arctan2(-nr[1], -nr[0])])
lamps = np.array(_l); pt = shapely.points(lamps[:, :2]); m = (shapely.distance(pt, FOOT) > .5)&(shapely.distance(pt, FOOT) < 28)&~shapely.contains_xy(WATER, lamps[:, 0], lamps[:, 1])&~shapely.contains_xy(SJ_CLEAR, lamps[:, 0], lamps[:, 1])&~shapely.contains_xy(dk, lamps[:, 0], lamps[:, 1]); lamps = lamps[m]
keep = []
for l in lamps:
    if all((l[0]-q[0])**2+(l[1]-q[1])**2 > 14**2 for q in keep): keep.append(l)
lamps = np.array(keep); lz = ground(lamps[:, 0], lamps[:, 1])
lan = []
for q in np.arange(max(0, R.length-120), R.length-1, 18):     # 宿の手前は低い行灯
    p, p2 = np.array(R.interpolate(q).coords[0]), np.array(R.interpolate(q+.5).coords[0]); d = (p2-p)/np.hypot(*(p2-p))
    for sg in (1,):
        r = offroad(p+np.array([-d[1], d[0]])*sg*2.5, np.array([-d[1], d[0]])*sg, .25)
        if r is not None and not FOOT.contains(Point(r)): lan.append(r)
for q in np.arange(0, goalp.exterior.length, 6.5):
    r = np.array(goalp.buffer(1.2).exterior.interpolate(q).coords[0])
    if not FOOT.contains(Point(r)): lan.append(r)
lan = np.array(lan); laz = surface(lan[:, 0], lan[:, 1]); log("lamps", len(lamps), "lanterns", len(lan))
v3 = lambda x, y, z: [round(float(x), 2), round(float(z), 2), round(float(-y), 2)]
gi = np.argmin(np.hypot(bl[:, 0]-gc.x, bl[:, 1]-gc.y)); ll = lambda x, y: dict(zip(("lat", "lon"), [round(float(q), 6) for q in inv(x, y)]))
OB = FOOT.difference(goalp.buffer(2)); shapely.prepare(OB); best = (1e9, None)
rc = np.array([p for l in shapely.get_parts(shapely.intersection(shapely.linestrings([[(-600, y), (-380, y)] for y in range(-520, -370, 2)]), ROADG)) for q in [l] if not l.is_empty for u in shapely.get_parts(l) for p in [u.interpolate(.5, normalized=True).coords[0]]])
for p in rc:
    d = np.hypot(*(p-np.array([gc.x, gc.y])))
    if not 30 < d < 85 or p[1] < Z_[1]-8 or OB.distance(Point(p)) < 3.5: continue
    c = OB.intersection(LineString([p, (gc.x, gc.y)])).length*4+abs(d-48)*.5+max(0, bl[gi, 2]-surface(p[:1], p[1:])[0])*1.5
    if c < best[0]: best = (c, p)
vp = np.array(shapely.ops.nearest_points(ROAD.buffer(-1.2), Point(-486, -398))[0].coords[0]); log("view", best); sx = np.array(R.coords[0]); face = RP[4]-sx
loc = dict(crs="origin=station front; x=east, y=up, z=south; 1 unit = 1 m", origin=dict(lat=LAT0, lon=LON0, elevation=round(H0, 2)),
  start=dict(name="箱根湯本駅", position=v3(*sx, RZ[0]), heading=round(float(np.arctan2(-face[0], face[1])), 3), **ll(*sx), stationBuilding=v3(st.centroid.x, st.centroid.y, ground(st.centroid.x, st.centroid.y)[0])),
  goal=dict(name="月の宿 紗ら", position=v3(*Z_, RZ[-1]), building=v3(gc.x, gc.y, bl[gi, 2]), view=v3(vp[0], vp[1], surface(np.array(vp[:1]), np.array(vp[1:]))[0]), face=v3(-497, -423, RZ[-1]), roofY=round(float(bl[gi, 3]), 2), **ll(gc.x, gc.y)),
  route=[v3(p[0], p[1], z) for p, z in zip(RP, RZ)], routeLength=round(R.length, 1))
exec(open(ROOT/'scripts/details.py', encoding='utf-8').read().split('#==PART2')[1])
json.dump(loc, open(ROOT/"public/locations.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(dict(lamps=[v3(l[0], l[1], z)+[round(float(l[2]), 2)] for l, z in zip(lamps, lz)], lanterns=[v3(*l, z) for l, z in zip(lan, laz)], buildings=[[round(float(q), 1) for q in (b[0], b[2], -b[1], b[3])] for b in bl if corebox.contains(Point(b[:2]))]), open(ROOT/"public/scatter.json", "w"))
exec(_HS['END']); exec(_TS['END']); exec(_KS['END'])
exec(open(ROOT/"scripts/route_check.py", encoding="utf-8").read())
np.savez(DATA/"build.npz", **OUT); print({k: loc[k] for k in ("origin", "start", "goal", "routeLength")}); print("goal bldg match dist", np.hypot(bl[gi, 0]-gc.x, bl[gi, 1]-gc.y))
