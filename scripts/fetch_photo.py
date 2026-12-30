"""地理院タイル(全国最新写真)を取得しローカル座標へリサンプル"""
import io, math, urllib.request, concurrent.futures as cf, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from geo import *
def tile(lat, lon, z):
    n = 2**z; return (lon+180)/360*n, (1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n
def get(a):
    z, x, y = a; p = DATA/f"photo/{z}_{x}_{y}.jpg"
    if not p.exists():
        r = urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg", headers={"User-Agent": "hakone-3d-builder/1.0"})
        p.write_bytes(urllib.request.urlopen(r, timeout=30).read())
    return a, np.asarray(Image.open(p).convert("RGB"))
def make(b, z, w, h, name):
    X, Y = np.meshgrid(b[0]+(np.arange(w)+.5)/w*(b[2]-b[0]), b[3]-(np.arange(h)+.5)/h*(b[3]-b[1]))
    la, lo = inv(X.ravel(), Y.ravel()); tx, ty = tile(np.array(la), np.array(lo), z)
    x0, x1, y0, y1 = int(tx.min()), int(tx.max()), int(ty.min()), int(ty.max())
    M = np.zeros(((y1-y0+1)*256, (x1-x0+1)*256, 3), np.uint8)
    with cf.ThreadPoolExecutor(6) as ex:
        for (_, i, j), im in ex.map(get, [(z, i, j) for i in range(x0, x1+1) for j in range(y0, y1+1)]):
            M[(j-y0)*256:(j-y0+1)*256, (i-x0)*256:(i-x0+1)*256] = im
    c = [(ty-y0)*256-.5, (tx-x0)*256-.5]
    o = np.stack([map_coordinates(M[..., k], c, order=1, mode="nearest") for k in range(3)], 1).reshape(h, w, 3)
    Image.fromarray(o).save(DATA/name, quality=95); print(name, M.shape)
(DATA/"photo").mkdir(exist_ok=True)
make(CORE, 18, 2560, 2048, "photo_core.png"); make(OUTER, 17, 2048, 1760, "photo_outer.png")
