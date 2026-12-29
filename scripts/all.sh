#!/bin/sh
# 起動確認 -> 34地点の撮影(3本並列)
cd /c/dev/hakone-plateau-3d; export PATH="$PWD/.tools/node:$PATH"
timeout 60 node scripts/shot.mjs http://localhost:5173/ r > shots/smoke.log 2>&1; grep -iE "FAIL|error|warning" shots/smoke.log | grep -v REQFAIL | head -3 | cut -c1-200 | grep . && exit 1
sh scripts/walk.sh > shots/walk.log 2>&1 & sh scripts/mix.sh > shots/mix.log 2>&1 & wait; cat shots/walk.log shots/mix.log | grep -iE "fail|err|warn" | grep -v REQFAIL | head -4 | cut -c1-160; tail -1 shots/mix.log
