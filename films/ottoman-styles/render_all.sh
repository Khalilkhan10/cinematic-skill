#!/bin/bash
# Render each style to out/ottoman-<style>-1080p.mp4 with sound effects and burnt-in captions.
#   bash render_all.sh                 # all 12
#   bash render_all.sh map evidence    # just these
cd "$(dirname "$0")"
S=../../skills/cinematic-film/scripts
ALL="evidence whiteboard blueprint newspaper papercut flat map miniature chalkboard watercolour pixel silhouette"
for s in ${@:-$ALL}; do
  case $s in evidence|whiteboard) cap=highlighter;; newspaper) cap=paper;; *) cap=clean;; esac
  echo "== $s $(date +%T)"
  python3 $S/render.py --project $s --cues >/dev/null &&
  python3 $S/build_sfx.py --project $s >/dev/null &&
  python3 $S/mix_soundtrack.py --project $s >/dev/null 2>&1 || { echo "FAIL audio $s"; continue; }
  dur=$(python3 -c "import sys;sys.path.insert(0,'$S');sys.path.insert(0,'.');import engine,importlib.util as u;d=engine.Doc('$s');sp=u.spec_from_file_location('sc','$s/scene.py');m=u.module_from_spec(sp);sp.loader.exec_module(m);print(m.build_film(d).duration)")
  ffmpeg -y -loglevel error -i $s/audio/mix.m4a -af "apad=whole_dur=$dur" -c:a aac -b:a 192k $s/audio/mixpad.m4a
  python3 $S/render.py --project $s --size 1920x1080 --out out/draft.mp4 --audio audio/mixpad.m4a --workers 3 >$s/render.log 2>&1 || { echo "FAIL render $s"; tail -3 $s/render.log; continue; }
  python3 $S/burn_captions.py --project $s --video out/draft.mp4 --audio audio/mixpad.m4a --style $cap --out out/cap.mp4 >>$s/render.log 2>&1 || { echo "FAIL captions $s"; continue; }
  python3 $S/burn_captions.py --project $s --srt-only --out out/captions.srt >/dev/null 2>&1
  ffmpeg -y -loglevel error -i $s/out/cap.mp4 -c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart $s/out/ottoman-$s-1080p.mp4
  rm -rf $s/out/draft.mp4 $s/out/cap.mp4 $s/out/chunks $s/out/burn
  echo "ok $s $(du -h $s/out/ottoman-$s-1080p.mp4 | cut -f1)"
done
echo DONE
