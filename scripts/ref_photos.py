"""Commonsの現地写真を参考用(data/ref, 非公開)に取得し一覧画像を作る"""
import json, sys, subprocess, urllib.parse, io, concurrent.futures as cf
from PIL import Image, ImageDraw
ids = sys.argv[2].split(','); fetch = lambda u: subprocess.run(["curl", "-sSfL", "-m", "40", "--retry", "2", "-A", "hakone-3d-builder/1.0", u], capture_output=True, check=True).stdout
u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", pageids="|".join(ids), prop="imageinfo", iiprop="url", iiurlwidth=960, format="json"))
P = json.loads(fetch(u))["query"]["pages"]
def get(i):
    try:
        im = Image.open(io.BytesIO(fetch(P[i]["imageinfo"][0]["thumburl"]))).convert("RGB"); im.save(f"data/ref/{i}.jpg"); return i, im
    except Exception as e: print(i, e); return i, None
W = Image.new("RGB", (1950, 490*((len(ids)+2)//3))); d = ImageDraw.Draw(W)
with cf.ThreadPoolExecutor(3) as ex:
    for k, (i, im) in enumerate(ex.map(get, ids)):
        if im: im.thumbnail((646, 486)); W.paste(im, (k%3*650, k//3*490)); d.text((k%3*650+6, k//3*490+6), i, fill="red")
W.save(f"data/ref/{sys.argv[1]}.jpg", quality=85)
