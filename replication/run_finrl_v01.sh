#!/bin/sh
# FinRL v0.1 시범 학습 40회. 몇 번을 다시 실행해도 된다: 끝난 실행은 건너뛰고 끊긴 실행만 처음부터 다시 한다.
#   sh replication/run_finrl_v01.sh     # 백그라운드 시작(이미 돌면 아무것도 안 함)
#   tail -f .t3env/logs/v01.log
# 덮개를 닫으면 멈췄다가 열면 이어진다. 재부팅하면 이 명령을 다시 실행한다.
ROOT=$(cd "$(dirname "$0")/.." && pwd); E=$ROOT/.t3env; O=$ROOT/replication/finrl_v01; PY="$ROOT/replication/finrl_v01_pilot.py"
export PYTHONPATH="$E/pylib"
if [ "$1" != "--fg" ]; then
  if [ -f "$E/logs/v01.pid" ] && kill -0 "$(cat "$E/logs/v01.pid")" 2>/dev/null; then echo "이미 실행 중"; exit 0; fi
  mkdir -p "$O"
  nohup caffeinate -i sh "$0" --fg >> "$E/logs/v01.log" 2>&1 < /dev/null &
  echo $! > "$E/logs/v01.pid"; echo "시작 (pid $!)"; exit 0
fi
rm -f "$O"/*.tmp
echo "== $(date '+%F %T') 시작"
[ -f "$O/gate.json" ] || python3 "$PY" gate 2>&1 | grep "관문\|Error"
grep -q '"passed": true' "$O/gate.json" 2>/dev/null || { echo "관문 실패, 중단"; exit 1; }
[ -f "$O/returns_W4.csv" ] || python3 "$PY" returns 2>&1 | grep "^W\|Error"
for pass in 1 2; do
  for a in ddpg td3 ppo a2c; do for w in W3 W4; do for s in 0 1 2 3 4; do
    [ -f "$O/${a}_${w}_b_s${s}.csv" ] || echo "$a $s $w"
  done; done; done | xargs -P 2 -n 3 sh -c '
    F=$(df -k / | tail -1 | awk "{print \$4}"); D=$(df -k "'"$ROOT"'" | tail -1 | awk "{print \$4}")
    [ "$D" -lt 2097152 ] && { echo "디스크 2GB 미만, 건너뜀"; exit 0; }
    python3 "'"$PY"'" train "$0" "$1" "$2" 2>&1 | grep "분 \|오류\|한도"'
done
echo "== $(date '+%F %T') 종료, 결과 $(ls "$O"/*_b_s?.csv 2>/dev/null | wc -l | tr -d ' ')/40"
