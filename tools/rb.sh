#!/bin/sh
# 빌드 → 에뮬 재시작 → 메인메뉴 저장(kmenu)
cd "$(dirname "$0")/.." && export PYTHONUTF8=1
python tools/build.py | tail -1 || exit 1
python tools/boot.py stop; sleep 2
python tools/boot.py work/k.cue && python tools/go.py && python tools/t.py "sv kmenu"
