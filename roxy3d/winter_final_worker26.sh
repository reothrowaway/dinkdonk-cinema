#!/usr/bin/env bash
set -euo pipefail
blender="./$1"
render() {
  local log=$1 scene=$2 script=$3
  shift 3
  "$blender" -b "$scene" --threads 4 --python-exit-code 1 -P "$script" -- "$@" >"$log.log" 2>&1 || { tail -c 1900 "$log.log"; return 1; }
}
render prepare winter.blend winter_final_render26.py prepare
native() { render "$1" final08.blend winter_final_render26.py "$@"; }
states() {
  render "$1" final08.blend winter_render26.py "$1" "$PWD/result" --native-states --meta production.json --manifest manifest.json --street-plan street-plan.json
}
phase_range() {
  render "phase-$1-$BASHPID" final08.blend winter_final_render26.py phases "$1" "$2"
}
# Front-load static passes so their files can be assembled and checked while the loop runs.
(
  native static && native through && native wc && states items && states street && states doors &&
  render catch final08.blend winter_mist26.py catch --final &&
  render light final08.blend winter_mist26.py light --final &&
  phase_range 32 49
) > static-progress.log 2>&1 & first=$!
( native off && phase_range 0 16 && phase_range 32 49 ) > phase-a-progress.log 2>&1 & second=$!
( phase_range 16 32 && phase_range 32 49 ) > phase-b-progress.log 2>&1 & third=$!
(render depth final08.blend winter_final_depth26.py && render lightpieces final08.blend winter_final_light26.py && phase_range 40 49) > depth-progress.log 2>&1 & depth=$!
failed=0
for task in "$first" "$second" "$third" "$depth"; do wait "$task" || failed=1; done
if ((failed)); then
  tail -c 1200 static-progress.log phase-a-progress.log phase-b-progress.log
  touch result/INCOMPLETE
fi
python3 winter_final_archive26.py
