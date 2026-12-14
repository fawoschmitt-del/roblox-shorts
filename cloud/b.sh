#!/usr/bin/env bash
# b.sh <skript.py> args...   -> Blender ohne Bildschirm, bricht bei Python-Fehlern ab
L=$(mktemp)
xvfb-run -a -s "-screen 0 1280x1024x24" blender -b --factory-startup --gpu-backend opengl --python-exit-code 1 -P "$@" > "$L" 2>&1
c=$?
grep -E '^(SZENE|MUSIK|PEGEL|VIDEO|FERTIG)' "$L"
if [ $c -ne 0 ] || ! grep -q '^FERTIG' "$L"; then echo "BLENDER-FEHLER ($c)"; tail -n 40 "$L"; exit 1; fi
