#!/bin/sh
# 写真と同じ地点(p,q)と昼夜(n,v)を2本並列で撮り、一覧にする
cd /c/dev/hakone-plateau-3d; export PATH="$PWD/.tools/node:$PATH"; U=${1:-http://localhost:5173/}; rm -f shots/[npq]_*.png
(timeout 60 node scripts/shot.mjs $U p; timeout 60 node scripts/shot.mjs $U n) 2>&1 | grep -iE "err|fail|warn" | head -4 | cut -c1-200 &
(timeout 60 node scripts/shot.mjs $U q; timeout 60 node scripts/shot.mjs $U v) 2>&1 | grep -iE "err|fail|warn" | head -4 | cut -c1-200 & wait
.tools/py/Scripts/python - <<'P'
from PIL import Image;import glob
f=sorted(glob.glob('shots/[npq]_*.png'));W=Image.new('RGB',(6*326,3*560))
for i,p in enumerate(f):
    im=Image.open(p).convert('RGB');im=im.crop((0,int(im.height*.1),im.width,int(im.height*.87)));im=im.resize((324,int(324*im.height/im.width)));W.paste(im,(i%6*326,i//6*560))
W.save('shots/mix.jpg',quality=88);print(len(f),[x[6:9] for x in f])
P
