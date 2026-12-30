# 造形した部品(門前の敷石・階段・建物など)の真上から見た範囲 = 草を生やさない所。 public/nograss.png (0.5m/画素)
import gzip, json, struct, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parents[1]; b = gzip.decompress((R/"public/parts.bin.gz").read_bytes()); n = struct.unpack("<I", b[:4])[0]; H = json.loads(b[4:4+n]); P = json.loads((R/"public/props.json").read_text(encoding="utf-8"))
im = Image.new("L", (2880, 2304)); d = ImageDraw.Draw(im); tot = 0
for k, l in P["bridge"].items():
    h = H.get(k+"_lo") or H[k]; q = 4+n+h["o"]; v = h["v"]; p = np.frombuffer(b, "<i2", v*4, q).reshape(-1, 4)[:, :3]*h["s"]; e = np.frombuffer(b, "u1", v*4, q+v*12).reshape(-1, 4)[:, 3]
    I = np.frombuffer(b, "<u4" if h["b"] else "<u2", h["i"], q+v*16).reshape(-1, 3); c, s = np.cos(l[3]), np.sin(l[3]); w = np.stack([l[0]+p[:, 0]*c+p[:, 2]*s, p[:, 1], l[2]-p[:, 0]*s+p[:, 2]*c], 1); t = w[I]; nn = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); ln = np.linalg.norm(nn, axis=1)+1e-9
    ok = (np.abs(nn[:, 1])/ln > .4) & (np.abs(nn[:, 1]) > .004) & (e[I[:, 0]] != 20); tot += ok.sum()
    for a in ((t[ok][:, :, [0, 2]]-[-852, -348])*2): d.polygon([tuple(x) for x in a], fill=255)
for x, y in np.load(R/"data/gutter.npy"): d.point((int((x+852)*2), int((348-y)*2)), fill=255)      # 側溝のふたの上
for a in P["bdoor"]+P["lpg"]: d.point((int((a[0]+852+.35*np.sin(a[3]))*2), int((a[2]+348+.35*np.cos(a[3]))*2)), fill=255)
im.convert("1").save(R/"public/nograss.png", optimize=True); print("nograss", tot, (np.asarray(im) > 0).sum()/4, "m2")
