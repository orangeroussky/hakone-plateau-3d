#!/bin/sh
# 実物写真の撮影地点と同じ場所から撮る(10枚)
cd /c/dev/hakone-plateau-3d; export PATH="$PWD/.tools/node:$PATH"; rm -f shots/p_*.png shots/q_*.png; U=${1:-http://localhost:5173/}
for s in p q; do timeout 70 node scripts/shot.mjs $U $s 2>&1 | grep -v '^ *$' | cut -c1-500 & done; wait
.tools/py/Scripts/python - <<'P'
from PIL import Image;import glob
f=sorted(glob.glob('shots/[pq]_*.png'));W=Image.new('RGB',(5*392,2*680))
for i,p in enumerate(f):
    im=Image.open(p).convert('RGB');im=im.crop((0,int(im.height*.1),im.width,int(im.height*.87)));im=im.resize((390,int(390*im.height/im.width)));W.paste(im,(i%5*392,i//5*680))
W.save('shots/spots.jpg',quality=90)
P
