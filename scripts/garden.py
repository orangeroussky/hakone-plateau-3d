# 滝の庭の地面: 25cm格子の起伏(苔の盛り上がり・池の岸)、1枚ずつ切り出した敷石、石橋。形は parts_garden.py が立体にする
# (falls.py の途中から実行。敷石の並び・苔・小石の散らばりは推定)
#==TERRAIN
FGT = Polygon([f2w(FT_C, FT_N, FT_T, *q) for q in ((-3.2, -8), (-3.2, 5.5), (.2, 5.5), (1.25, 3), (1.35, -1), (1.3, -5), (.6, -8))]); FGP = [(FPOND.buffer(.75), FPO), (FHPOOL.buffer(.45), FPW), (FGT, FPW)]
g_gq = Polygon([(-834, -452), (-822, -461), (-790, -428), (-798, -416.5), (-812, -424), (-820, -429)]); FGIN = FPATH[0].intersection(box(-840, -470, -793, -410))
FGA = unary_union([g_gq.buffer(1.2), FHPOOL.buffer(2.6), FGIN.buffer(2.6), Polygon([f2w(FT_C, FT_N, FT_T, *q) for q in ((-1.7, -11.5), (-1.7, 9), (6, 9), (6, -11.5))])]).buffer(1).buffer(-1); FGA = max(FGA.geoms, key=lambda g: g.area) if hasattr(FGA, "geoms") else FGA
FGS = .25; g_b = FGA.bounds; fgx, fgy = np.arange(g_b[0]-.5, g_b[2]+.5, FGS), np.arange(g_b[1]-.5, g_b[3]+.5, FGS); GGX, GGY = np.meshgrid(fgx, fgy); g_p = shapely.points(GGX, GGY)
g_h0 = RegularGridInterpolator((cy, cx), CZ, bounds_error=False, fill_value=None); FGQ = _samp(FPATH[0], .5); g_z = gaussian_filter1d(g_h0(FGQ[:, ::-1]), 3, mode="nearest"); FGPZ = np.where(FGQ[:, 0] < -793, np.maximum(g_z, FGZ), g_z); FGPZ = gaussian_filter1d(FGPZ, 2, mode="nearest"); g_l0 = LineString(FGQ)
fpathz = lambda x, y: np.interp(shapely.line_locate_point(g_l0, shapely.points(x, y)), np.linspace(0, g_l0.length, len(FGQ)), FGPZ)
g_dp = shapely.distance(g_p, g_l0); g_ds = np.minimum(g_dp, 0)+9.; GGZ = g_h0(np.stack([GGY, GGX], -1)); g_calm = ss(1.2, 2.8, g_dp); GGZ = GGZ+((fbm(GGX*.55, GGY*.55, 11)-.45)*.30+(fbm(GGX*2.1, GGY*2.1, 12)-.5)*.07)*g_calm; g_wet = np.zeros(GGX.shape)
for pg, zw in FGP:
    d = np.where(shapely.contains(pg, g_p), -1, 1)*shapely.distance(g_p, pg.exterior); GGZ = np.minimum(GGZ, zw+np.interp(d, [-1.1, -.35, 0, .3, .9, 1.5, 2.2], [-.85, -.3, -.03, .17, .42, .75, 9])+(fbm(GGX*1.7, GGY*1.7, 13)-.5)*.12); g_ds = np.minimum(g_ds, d); g_wet = np.maximum(g_wet, ss(1.5 if pg is FGT else .75, .05, d))
g_w = ss(2.6, 1.15, g_dp); GGZ = GGZ*(1-g_w)+(fpathz(GGX, GGY)-.012)*g_w; GGZ += .03; fgz = RegularGridInterpolator((fgy, fgx), GGZ, bounds_error=False, fill_value=None)
g_de = shapely.distance(g_p, FGA.exterior); GGZ -= .16*ss(1.1, .1, g_de)
GMOSS = np.maximum(ss(3.2, 1.2, g_de), np.clip(ss(.40, .60, fbm(GGX*.30, GGY*.30, 21)*.7+fbm(GGX*1.3, GGY*1.3, 22)*.3+.10*ss(1.0, 3, g_dp))*ss(-.1, .5, g_ds), 0, 1)); GGRAV = ss(-1.0, -.1, g_ds)*np.clip(ss(1.75, 1.05, g_dp)*.55+ss(.9, .15, g_ds)+ss(.60, .72, fbm(GGX*.42, GGY*.42, 23))*.5, 0, 1); g_ntp = GGX*0+((GGX-FT_C[0])*FT_N[0]+(GGY-FT_C[1])*FT_N[1]); g_wet = np.maximum(g_wet, .75*ss(4.2, 1.2, g_ntp)*ss(10, 7, np.abs((GGX-FT_C[0])*FT_T[0]+(GGY-FT_C[1])*FT_T[1]+1)))
g_in = shapely.contains_xy(FGA.buffer(-4.3), CX, CY); CZ[g_in] -= .7      # 細かい地面の下に粗い地形を隠す
#==MESH
g_gp0 = shapely.points(GGX, GGY); g_gok = shapely.contains(FGA, g_gp0)&~shapely.contains(FOOT.buffer(-.1), g_gp0); g_c = lambda a: a[:-1, :-1]&a[1:, :-1]&a[:-1, 1:]&a[1:, 1:]
def g_vor(cor, wob, gap, seed, r0=.40):
    """通路の中に大小の敷石を並べる: 角を丸めた多角形の一覧"""
    r = np.random.default_rng(seed); area = cor.buffer(.55); b = area.bounds; pts = []; cell = {}
    for _ in range(int((b[2]-b[0])*(b[3]-b[1])*26)):
        q = np.array([r.uniform(b[0], b[2]), r.uniform(b[1], b[3])]); k = tuple(np.floor(q/r0).astype(int)); d = r0*r.uniform(.8, 1.5)
        if any(np.hypot(*(q-o)) < d for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) for o in cell.get((k[0]+i, k[1]+j), ())) or not area.contains(Point(q)): continue
        cell.setdefault(k, []).append(q); pts.append(q)
    out = []
    for g in shapely.voronoi_polygons(shapely.MultiPoint(np.array(pts))).geoms:
        c = g.centroid
        if not cor.contains(c): continue
        g = g.intersection(cor.buffer(wob)).buffer(-gap-.045, join_style="mitre").buffer(.045, quad_segs=2).simplify(.012)
        if g.geom_type == "Polygon" and g.area > .035: q = np.array(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]; out.append(q)
    return out
g_sin = g_vor(FPATH[0].buffer(.98, cap_style="flat").difference(unary_union([FPATH[1].buffer(.9, cap_style="flat").intersection(Point(-812, -428.9).buffer(.0)), FOOT.buffer(.1)])), .10, .017, 5)
g_st = [dict(p=np.round(q, 3).tolist(), z=np.round(fpathz(q[:, 0], q[:, 1])+.045, 3).tolist()) for q in g_sin]
g_bq = _samp(FPATH[1], .2); g_bl = LineString(g_bq); FBZ = lambda s: FGZ+.05+.42*np.sin(np.pi*np.clip(s*1.02, 0, 1)); g_br = []; g_bs = np.r_[.95, np.arange(2.1, g_bl.length-.5, 1.18), g_bl.length]
for i in range(len(g_bs)-1):
    for j, (w0, w1) in enumerate(((-.86, -.02), (.02, .86)) if i % 2 else ((-.86, -.24), (-.2, .28), (.32, .86))):
        a, b = np.array(g_bl.interpolate(g_bs[i]+.012).coords[0]), np.array(g_bl.interpolate(g_bs[i+1]-.012).coords[0]); t = (b-a)/np.hypot(*(b-a)); n = np.array([-t[1], t[0]]); s0, s1 = g_bs[i]/g_bl.length, g_bs[i+1]/g_bl.length; q = np.array([a-n*-w0, b-n*-w0, b+n*w1, a+n*w1]); g_br.append(dict(p=np.round(q, 3).tolist(), z=[round(float(FBZ(k))+.02, 3) for k in (s0, s1, s1, s0)]))
np.savez(ROOT/"data/garden.npz", x=fgx, y=fgy, z=GGZ, ok=g_gok, moss=GMOSS, grav=GGRAV, wet=g_wet, ds=g_ds, dp=g_dp, s=FGS); json.dump(dict(st=g_st, br=g_br, o=[-815., -438., FGZ]), open(ROOT/"data/garden.json", "w"))
# 見えない歩行面
g_i = 3; g_X, g_Y, g_Z, g_K = GGX[::g_i, ::g_i], GGY[::g_i, ::g_i], GGZ[::g_i, ::g_i], g_gok[::g_i, ::g_i]; g_V = np.stack([g_X, g_Y, g_Z], -1); g_f = g_c(g_K); g_T = np.concatenate([np.stack([g_V[:-1, :-1][g_f], g_V[:-1, 1:][g_f], g_V[1:, 1:][g_f]], 1), np.stack([g_V[:-1, :-1][g_f], g_V[1:, 1:][g_f], g_V[1:, :-1][g_f]], 1)])
def g_ribbon(q, z, w): t, n = nrm(q); L, R = np.column_stack([q+n*w, z]), np.column_stack([q-n*w, z]); return np.concatenate([np.stack([R[:-1], R[1:], L[1:]], 1), np.stack([R[:-1], L[1:], L[:-1]], 1)])
g_bz = np.array([FBZ(k) for k in np.linspace(0, 1, len(g_bq))])+.02; put("hfloor", np.concatenate([OUT["hfloor_p"].reshape(-1, 3, 3), g_T, g_ribbon(FGQ, fpathz(FGQ[:, 0], FGQ[:, 1])+.045, 1.0), g_ribbon(g_bq, g_bz, .85)]))
STATION["gdn"] = [-815., FGZ, 438., 0, -815., 438.]; log("garden", int(g_gok.sum()), "stones", len(g_st), len(g_br))
