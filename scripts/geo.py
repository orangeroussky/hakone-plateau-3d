"""共通座標系: 箱根湯本駅を原点とするローカル平面直角 (x=東, y=北, 単位m)"""
import json, pathlib, numpy as np
from pyproj import Transformer
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LAT0, LON0 = 35.2331000, 139.1037500   # 駅前(OSM駅舎のすぐ南側)。原点
PROJ = f"+proj=tmerc +lat_0={LAT0} +lon_0={LON0} +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m"
_f = Transformer.from_crs("+proj=longlat +ellps=GRS80", PROJ, always_xy=True)
_i = Transformer.from_crs(PROJ, "+proj=longlat +ellps=GRS80", always_xy=True)
def fwd(lat, lon): return _f.transform(lon, lat)
def inv(x, y):
    lon, lat = _i.transform(x, y); return lat, lon
OUTER = (-1800, -1248, 1104, 1248)      # xmin,ymin,xmax,ymax
CORE = (-852, -804, 348, 348)
CSTEP, OSTEP = 3, 12
