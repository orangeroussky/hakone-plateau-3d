#!/bin/sh
# 部品を並列に造形してまとめる: sh scripts/parts.sh [部品名...] (省略時は全部)
cd /c/dev/hakone-plateau-3d; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; S=C:/dev/hakone-plateau-3d/scripts/blender_parts.py
[ $# = 0 ] && set -- car0,car4 car1,car2 car5,car6,bra,brb,brc,brd,vend,ac,vent,meter,manhole,tank,antenna,duct,guide,hydrant,postbox,rrail,lamp2 car3,bre,brf,brg,brh bri,brj,brk,brl,brm,brn,stt,bro,brp,bfence,redrail,bollard,lamp3,wrail,slp,rpole,fumi,relay,signal,hedge,reed,drain sh0,sh1 fl0,ash,shr fern,toro,tkm gdn,kgs yd0 yd1 yd2 tk0 tk1,tk2 koi,dkm,dkf,dkw,tsi st0,stp sj1 sj2,sj3 bdoor,lpg,crate,pbin,hoodd,ggird,gsign
i=0; for g in "$@"; do i=$((i+1)); "$B" -b --python-exit-code 1 --python $S -- "$g" > shots/parts$i.log 2>&1 & done; wait
grep -hE "Error|line [0-9]" shots/parts[0-9]*.log | tail -8; "$B" -b --python-exit-code 1 --python $S -- pack > shots/parts.log 2>&1; grep -E "PART|Error" shots/parts.log | sed 's/PART //' | paste -sd'|' -; ls -la public/parts.bin.gz
