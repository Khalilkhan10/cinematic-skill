#!/bin/bash
# probe stills for each style and build one contact sheet (a row per style)
T=${T:-4.5,9.0,11.6,15.2,18.6,22.6,25.6,31.0}
R=../../skills/cinematic-film/scripts/render.py
for s in "$@"; do
  rm -rf $s/out/probe
  python3 $R --project $s --probe $T --size 640x360 >/dev/null 2>$s/probe.err || { echo "FAIL $s"; tail -5 $s/probe.err; }
done
