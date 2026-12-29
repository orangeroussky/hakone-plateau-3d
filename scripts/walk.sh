#!/bin/sh
# 歩く目線の18地点を2本並列で撮り、1枚の一覧にする
cd /c/dev/hakone-plateau-3d; export PATH="$PWD/.tools/node:$PATH"; rm -f shots/w_*.png; U=${1:-http://localhost:5173/}
(timeout 70 node scripts/shot.mjs $U w; timeout 70 node scripts/shot.mjs $U y) 2>&1 | grep -v '^ *$' | cut -c1-900 &
timeout 70 node scripts/shot.mjs $U x 2>&1 | grep -v '^ *$' | cut -c1-900 & wait
.tools/py/Scripts/python - <<'P'
from PIL import Image;import glob
f=sorted(glob.glob('shots/w_*.png'));W=Image.new('RGB',(6*326,3*560))
for i,p in enumerate(f):
    im=Image.open(p).convert('RGB');im=im.crop((0,int(im.height*.1),im.width,int(im.height*.87)));im=im.resize((324,int(324*im.height/im.width)));W.paste(im,(i%6*326,i//6*560))
W.save('shots/walk.jpg',quality=88)
P
