# The Ottoman Empire in 30 seconds, twelve ways

The same 8-line narration (Kokoro TTS, voice `bm_george`, from `../ottoman-stickman`) animated in 12 styles.

| folder | style |
|---|---|
| evidence | evidence board: photos, red string, map, stamps |
| whiteboard | whiteboard marker drawing |
| blueprint | blueprint / technical drawing |
| newspaper | newspaper, halftone, headlines |
| papercut | paper cut-out |
| flat | flat infographic |
| map | animated map with a year counter |
| miniature | Ottoman miniature painting |
| chalkboard | chalkboard |
| watercolour | ink and watercolour |
| pixel | pixel art |
| silhouette | silhouettes at sunset |

`watercolour-ur` is the watercolour film in Urdu: Kokoro's Hindi voice `hm_omega` reads hand-checked phonemes
(script.json), the scene keys the same animation to the Urdu words, and the labels and captions are set in
Noto Nastaliq Urdu (see its scene.py and render_ur.sh). It runs about 40 s, because the Urdu narration is longer.

10 styles share one scene in `strip.py` (a horizontal strip the camera flies along, with a style table at the top);
`map` and `evidence` have their own `scene.py`.

    python3 setup_styles.py            # make the style folders from ../ottoman-stickman (audio, textures, fonts)
    bash probe_all.sh map evidence     # 640x360 stills per style
    bash render_all.sh                 # out/ottoman-<style>-1080p.mp4 for all 12 (about 7 min each)

Fonts in `fonts/` are from google/fonts (SIL Open Font License). Map extents: aourednik/historical-basemaps
(GPL-3.0, approximate). Photos in `evidence`: see `evidence/credits.md`.
