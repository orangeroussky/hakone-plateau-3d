"""PLATEAU DEM(TIN) を範囲抽出しローカル座標の三角形 npz にする"""
import re, sys, numpy as np
from geo import *
rx = re.compile(rb"<gml:posList>([^<]+)</gml:posList>")
la0, lo0 = inv(OUTER[0]-60, OUTER[1]-60); la1, lo1 = inv(OUTER[2]+60, OUTER[3]+60)
out = []; tail = b""
with open(DATA/"gml/dem_55.gml", "rb") as f:
    while True:
        b = f.read(1 << 25)
        if not b: break
        b = tail + b; k = b.rfind(b"</gml:posList>")
        if k < 0: tail = b; continue
        k += 14; tail = b[k:]
        a = np.array(b" ".join(rx.findall(b[:k])).split(), dtype="S24").astype(float).reshape(-1, 4, 3)[:, :3]
        m = (a[..., 0] > la0) & (a[..., 0] < la1) & (a[..., 1] > lo0) & (a[..., 1] < lo1)
        out.append(a[m.any(1)])
t = np.concatenate(out); x, y = fwd(t[..., 0].ravel(), t[..., 1].ravel())
p = np.stack([x, y, t[..., 2].ravel()], 1).reshape(-1, 3, 3)
np.savez(DATA/"dem_tris.npz", p=p); print("dem tris", p.shape, "z", p[..., 2].min(), p[..., 2].max())
