#!/usr/bin/env bash
set -euo pipefail
trap 'touch FAILED' EXIT
ulimit -c 0
sha256sum --quiet -c INPUTS.sha256
# The headless compositor still loads EGL. The base image used for job 25 omitted it.
if ! ldconfig -p | grep 'libEGL.so.1 ' >/dev/null; then
  export DEBIAN_FRONTEND=noninteractive
  # Only the OS archive supplies these libraries. An unrelated expired CUDA
  # repository key must not interrupt this one allocation.
  printf '%s\n' 'deb https://archive.ubuntu.com/ubuntu focal main universe' 'deb https://archive.ubuntu.com/ubuntu focal-updates main universe' 'deb https://security.ubuntu.com/ubuntu focal-security main universe' >/tmp/winter-ubuntu.list
  apt_source=(-o Dir::Etc::sourcelist=/tmp/winter-ubuntu.list -o Dir::Etc::sourceparts=- -o Acquire::Retries=3)
  apt-get "${apt_source[@]}" -qq update
  apt-get "${apt_source[@]}" -qq -y install --no-install-recommends libegl1 libegl-mesa0 libgl1 libgl1-mesa-dri
fi
ldconfig -p | grep 'libEGL.so.1 ' >/dev/null
export EGL_PLATFORM=surfaceless
export LIBGL_ALWAYS_SOFTWARE=1
runtime=blender-5.2.3-linux-x64
curl -fsSL --retry 2 --max-time 180 "https://download.blender.org/release/Blender5.2/$runtime.tar.xz" -o runtime.xz
echo '78486c018b4443efe5e75ab54c290ed8c15abafd249b862c2c9ce2530a918eec  runtime.xz' | sha256sum -c -
tar -xJf runtime.xz
mkdir -p result
if [[ ${1:-} == final ]]; then
  bash winter_final_worker26.sh "$runtime/blender"
  touch DONE
  trap - EXIT
  exit 0
fi
if [[ ${1:-} == fix-crops || ${1:-} == tree-crops ]]; then
  script=winter_fix05.py
  if [[ $1 == tree-crops ]]; then script=winter_tree06.py; fi
  if [[ -f winter_fixes08.py ]]; then
    script=winter_fixes08.py
  elif [[ -f winter_fixes07.py ]]; then
    script=winter_fixes07.py
  elif [[ -f winter_probe07.py ]]; then
    "./$runtime/blender" -b winter.blend --threads 4 --python-exit-code 1 -P winter_probe07.py >probe.log 2>&1 || { tail -c 1700 probe.log; exit 1; }
    tar cf result.tar result
    touch DONE
    trap - EXIT
    exit 0
  fi
  for mode in exterior tree; do
    "./$runtime/blender" -b winter.blend --threads 4 --python-exit-code 1 -P "$script" -- "$mode" >"$mode.log" 2>&1 &
    if [[ $mode == exterior ]]; then exterior=$!; else tree=$!; fi
  done
  rc=0
  wait "$exterior" || { tail -c 1700 exterior.log; rc=1; }
  wait "$tree" || { tail -c 1700 tree.log; rc=1; }
  ((rc==0))
  if [[ -f winter_fixes08.py ]]; then
    if ! /usr/bin/python3 -c 'import PIL,numpy' 2>/dev/null; then
      apt-get "${apt_source[@]}" -qq -y install --no-install-recommends python3-pil python3-numpy
    fi
    # Keep successful native renders available for recovery if the image assembly fails.
    /usr/bin/python3 winter_review08.py 2>result/assembly.log || tail -c 1000 result/assembly.log
  fi
  tar cf result.tar result
  touch DONE
  trap - EXIT
  exit 0
fi
worker() {
  local mode="$1" log="$2"
  shift 2
  "./$runtime/blender" -b winter.blend --threads 4 --python-exit-code 1 -P winter_render26.py -- "$mode" "$PWD/result" --meta production.json --manifest manifest.json "$@" >"$log" 2>&1 || { tail -c 1400 "$log"; return 1; }
}
# A native-resolution, final-quality timing followed by concurrent full-duration cheap passes.
worker benchmark benchmark.log
date +%s >result/parallel-start
worker loop loop-a.log --start 0 --stop 24 & p1=$!
worker loop loop-b.log --start 24 --stop 49 & p2=$!
worker doors doors.log & p3=$!
rc=0
for pid in "$p1" "$p2" "$p3"; do wait "$pid" || rc=1; done
((rc==0))
worker off off.log --street-plan street-plan.json
worker street street.log --street-plan street-plan.json
date +%s >result/parallel-end
sha256sum --quiet -c INPUTS.sha256
tar cf result.tar result
touch DONE
trap - EXIT
