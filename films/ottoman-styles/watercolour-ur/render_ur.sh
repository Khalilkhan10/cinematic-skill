#!/bin/bash
# Urdu watercolour film -> out/ottoman-watercolour-urdu-1080p.mp4
# Setup, once: copy assets/ and fonts/ from ../watercolour (python3 ../setup_styles.py makes it), then
#   cp ../fonts/NotoNastaliqUrdu.ttf fonts/
#   python3 ../kokoro_voice.py --project . --models ~/kokoro --voice hm_omega --speed 1.15   (reads "phonemes")
#   python3 ../../../skills/cinematic-film/scripts/build_narration.py --project .
#   bash render_ur.sh
set -e
cd "$(dirname "$0")"
S=../../../skills/cinematic-film/scripts
python3 $S/render.py --project . --cues >/dev/null
python3 $S/build_sfx.py --project . >/dev/null
python3 $S/mix_soundtrack.py --project . >/dev/null 2>&1
dur=$(python3 -c "import json;d=json.load(open('audio/timing.json'));print(d['segments'][-1]['end']+2.2)")
ffmpeg -y -loglevel error -i audio/mix.m4a -af "apad=whole_dur=$dur" -c:a aac -b:a 192k audio/mixpad.m4a
python3 $S/render.py --project . --size 1920x1080 --out out/draft.mp4 --audio audio/mixpad.m4a --workers 3 >render.log 2>&1
python3 make_captions.py      # out/captions.srt (the captions are already drawn into the frames by scene.py)
ffmpeg -y -loglevel error -i out/draft.mp4 -c:v libx264 -crf 24 -preset slow \
  -pix_fmt yuv420p -c:a copy -movflags +faststart out/ottoman-watercolour-urdu-1080p.mp4
rm -rf out/draft.mp4 out/chunks
ls -la out/ottoman-watercolour-urdu-1080p.mp4
