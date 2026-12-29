# 経路が道路・橋から外れたり建物を横切ったりしていないか(build_geometryの末尾からexecされる)
_pts = shapely.points(RP); _in = shapely.distance(_pts, ROAD) > .3; _dk = shapely.distance(_pts, dk) > .3; _bl = shapely.contains_xy(unary_union([f for k, f in enumerate(foot) if k not in OVER]), RP[:, 0], RP[:, 1])
log("route off-road", [(i, RP[i].round().tolist()) for i in np.flatnonzero(_in & _dk)], "in building", [(i, RP[i].round().tolist()) for i in np.flatnonzero(_bl)])
for _i in np.flatnonzero(_bl):
    for _j, _f in enumerate(foot):
        if _f.contains(Point(RP[_i])): log("  hit", _j, "area", round(_f.area), "road overlap", round(_f.intersection(ROAD).area), "z", bl[_j, 2:4].round(1), "ground", round(float(RZ[_i]), 1), "bounds", np.round(_f.bounds), "clear", round(_ok.distance(Point(RP[_i])), 1))
