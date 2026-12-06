#!/usr/bin/env bash
set -euo pipefail
blender="./$1"
render() {
  local log=$1 script=$2
  shift 2
  "$blender" -b final08.blend --threads 4 --python-exit-code 1 -P winter09_prod_slots.py -P "$script" -- "$@" >"$log.log" 2>&1 || { tail -c 2600 "$log.log"; return 1; }
}
# A failed task can be repaired on this same allocation. Other completed tasks keep their outputs.
step() {
  local key=$1
  shift
  until "$@"; do
    echo "$key needs attention"
    touch "issue-$key"
    for ((n=0;n<180;n++)); do
      [[ -f "retry-$key" ]] && break
      sleep 3
    done
    [[ -f "retry-$key" ]] || return 1
    rm -f "issue-$key" "retry-$key"
  done
  touch "ok-$key"
}
render canary winter09_prod_passes.py canary
touch CANARY
for ((n=0;n<240;n++)); do
  [[ -f RELEASE ]] && break
  sleep 3
done
[[ -f RELEASE ]]
sha256sum final08.blend > result/production-source.sha256
native() { render "$1" winter_final_render26.py "$@"; }
states() { render "$1" winter_render26.py "$1" "$PWD/result" --native-states --meta production.json --manifest manifest.json --street-plan street-plan.json; }
phase() { render "phase-$1" winter_final_render26.py phases "$1" "$2"; }
(
 step static native static && step through native through && step wc native wc && step items states items &&
 step street states street && step doors states doors &&
 step catch render catch winter_mist26.py catch --final && step mistlight render mistlight winter_mist26.py light --final &&
 step props render props winter09_prod_passes.py props &&
 step cutouts render cutouts winter09_prod_passes.py cutouts && step festoon render festoon winter09_prod_passes.py festoon
) >statics.log 2>&1 & first=$!
( step off native off && step phasesA phase 0 17 && step phasesD phase 35 49 ) >phase-a.log 2>&1 & second=$!
( step phasesB phase 17 35 && step phasesE phase 35 49 ) >phase-b.log 2>&1 & third=$!
(
 step depth render depth winter_final_depth26.py && step sources render sources winter_final_light26.py &&
 step pollsurface render pollsurface winter09_prod_poll.py "$PWD/result/poll" surfaces &&
 step polllight render polllight winter09_prod_poll.py "$PWD/result/poll" lights &&
 step phasesF phase 35 49
) >depth-progress.log 2>&1 & fourth=$!
rc=0
for pid in "$first" "$second" "$third" "$fourth"; do wait "$pid" || rc=1; done
((rc==0)) || { tail -c 1800 statics.log phase-a.log phase-b.log depth-progress.log; exit 1; }
for ((i=0;i<49;i++)); do f=$(printf 'result/phase-%02d.png' "$i"); test -s "$f"; done
step nativecheck render nativecheck winter09_prod_nativecheck.py verify
python3 winter_final_archive26.py
