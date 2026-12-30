#!/bin/sh
# 形状の再生成 -> GLB -> 検査用の警告だけ表示
cd /c/dev/hakone-plateau-3d; export PATH="$PWD/.tools/node:$PATH"
PYTHONIOENCODING=utf-8 .tools/py/Scripts/python scripts/build_geometry.py > shots/build.log 2>&1 || { tail -5 shots/build.log; exit 1; }
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python-exit-code 1 --python C:/dev/hakone-plateau-3d/scripts/blender_build.py > shots/blender.log 2>&1 || { tail -5 shots/blender.log; exit 1; }
cmp -s data/decks.json shots/decks.last || { echo "橋の形が変わったので部品も作り直します"; sh scripts/parts.sh bra,brb,brc,brd bre,brf,brg,brh bri,brj,brk,brl brm,brn,bro,brp > shots/parts_br.log 2>&1 && cp data/decks.json shots/decks.last; }
.tools/py/Scripts/python scripts/grassmask.py  # 草を生やさない所
tail -1 shots/build.log; ls -la public/*.glb public/props.json
