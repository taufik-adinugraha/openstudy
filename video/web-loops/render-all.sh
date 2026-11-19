#!/bin/bash
# Render the silent web loops cut from the videos' own 3D scenes (video/web-loops; NOTES.md says what each one is), one render at
# a time, then cut and encode them for the web: WebM (VP9) and MP4 (H.264, +faststart) and a still WebP poster for each loop.
# video/overnight.sh runs this after the three video re-renders when web-loops/READY exists (log: web-loops/render.log).
#
#   ev-cable       one render, 18 s:  0-10 s -> out/ev-cable.*        (the electric-car page's hero, 1280 x 720, 10 s)
#                                    10-18 s -> out/ev-cable-card.*   (the home page's case card, 5:3, 800 x 480, 8 s),
#                                               then copied to openstudy/public/tiles/electric-car.{webm,mp4} and
#                                               electric-car-poster.webp once all three pass their checks
#   elnino-states  one render, 20 s:  0-10 s -> out/elnino-normal.*   (a normal year, 1280 x 720, 10 s)
#                                    10-20 s -> out/elnino-nino.*     (an El Niño year, the same camera, 1280 x 720, 10 s)
#
# Rules (the laptop is shared): never two renders at once, so it waits while another HyperFrames render or a guide recording
# (t3-guide) runs; it never kills a process and never runs `vk clean` (another session uses the same kit). Renders go through
# `vk render` (lint, one worker at nice 10, then a flash count); encodes run at nice 15 and wait for the laptop too.
set -u
set -o pipefail
HERE=$HOME/Documents/MyWork/Demo/demo-lab/video/web-loops
K=$HOME/Documents/MyWork/explainer-video-kit
TILES=$HOME/Documents/MyWork/Demo/demo-lab/openstudy/public/tiles
OUT=$HERE/out
MAXWAIT=${MAXWAIT:-21600}                       # give up after 6 hours of waiting for the laptop to be free
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"     # uv (vk's numpy and pillow), ffmpeg, python3
cd "$HERE" || exit 1
mkdir -p "$OUT"
for v in $(env | grep -o '^CONDA_[A-Z_]*'); do unset "$v"; done
log() { echo "$(date '+%F %H:%M:%S') $*"; }
busy() { pgrep -f "hyperframes render" >/dev/null || pgrep -f "t3-guide" >/dev/null; }
wait_free() {
  local waited=0
  while busy; do
    if [ "$waited" -ge "$MAXWAIT" ]; then log "gave up after ${waited}s: another render or recording is still running"; return 1; fi
    log "waiting: another render or recording is running"; sleep 300; waited=$((waited + 300))
  done
  return 0
}
json() { python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(eval('d' + sys.argv[2]))" "$1" "$2"; }

# render <composition folder>: build, a silent sound track (vk render wants one; the loops drop it), then vk render (one retry: a
# first attempt can fail on Chrome's start-up check). Succeeds only when out/<slug>.mp4 is new and as long as the story.
render() {
  local d=$1 slug total stamp
  slug=$(json "$d/video.json" "['slug']") || return 1
  total=$(json "$d/assets/story.json" "['total']") || return 1
  # REUSE=1: keep a render already in out/ when it has the story's length (re-encode only; nothing is rendered again)
  if [ "${REUSE:-0}" = 1 ] && [ -f "$d/out/$slug.mp4" ]; then
    local have
    have=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$d/out/$slug.mp4") || return 1
    if python3 -c "import sys; sys.exit(0 if abs(float('$have') - float('$total')) < 0.1 else 1)"; then
      log "$d: reusing $d/out/$slug.mp4 ($have s)"; return 0
    fi
  fi
  wait_free || return 1
  log "== $d: build"
  "$K/bin/vk" build "$d" || { log "$d: BUILD FAILED"; return 1; }
  nice -n 10 ffmpeg -hide_banner -loglevel error -y -f lavfi -i "anullsrc=r=48000:cl=stereo" -t "$total" -c:a pcm_s16le "$d/film/assets/sound.wav" \
    || { log "$d: SILENT SOUND FAILED"; return 1; }
  stamp="$HERE/$d/.render-started"; : > "$stamp"
  wait_free || return 1
  log "$d: render ($total s)"
  if ! "$K/bin/vk" render "$d"; then
    log "$d: render failed once, retrying"
    wait_free || return 1
    "$K/bin/vk" render "$d" || { log "$d: RENDER FAILED"; return 1; }
  fi
  [ "$d/out/$slug.mp4" -nt "$stamp" ] || { log "$d: RENDER FAILED: no new out/$slug.mp4"; return 1; }
  local got
  got=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$d/out/$slug.mp4") || return 1
  python3 -c "import sys; sys.exit(0 if abs(float('$got') - float('$total')) < 0.1 else 1)" \
    || { log "$d: RENDER WRONG LENGTH: $got s, not $total s"; return 1; }
  log "$d: rendered $d/out/$slug.mp4 ($got s)"
}

# seam <clip>: how far the last frame is from the first, against the clip's usual step from one frame to the next (160 x 90 grey).
# A clean loop's last-to-first step is an ordinary step. Fails (exit 3) when it is a jump.
seam() {
  python3 - "$1" <<'PY'
import subprocess, sys
W, H = 160, 90
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-an", "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                     check=True, capture_output=True).stdout
n = len(raw) // (W * H)
fr = [raw[i * W * H:(i + 1) * W * H] for i in range(n)]
d = lambda a, b: sum(abs(x - y) for x, y in zip(a, b)) / (W * H)
steps = sorted(d(fr[i], fr[i + 1]) for i in range(n - 1))
med, wrap = steps[len(steps) // 2], d(fr[-1], fr[0])
print(f"    seam: {n} frames; step median {med:.2f}, largest {steps[-1]:.2f}; last-to-first {wrap:.2f} ({wrap / max(med, 0.01):.1f} x the median)")
sys.exit(0 if wrap <= max(3 * med, 1.05 * steps[-1], 0.5) else 3)
PY
}

# cut <rendered mp4> <first frame> <frames> <crop filter or -> <width> <height> <name> <VP9 CRF> <H.264 kbit/s> <max bytes per file>
# Two-pass VP9 at constant quality (CRF, -b:v 0) and two-pass H.264 at the given rate. While a file is over the limit, the CRF goes
# up by 4 and the H.264 rate down by a fifth, and both are done again (three tries). The poster is the loop's first frame, so a
# player that starts on it shows no jump. Written to $OUT only when everything passed.
# Why CRF: the first overnight run (19 Nov 2026) encoded VP9 at a target rate with -minrate/-maxrate; libvpx undershot to ~100
# kbit/s and gave every loop a 1 KB first frame, so each lap began as a blur for two to three seconds in Chrome and Firefox,
# which play the WebM. The first frame must carry real detail: the check below fails a WebM whose first frame is under 4 KB.
cut() {
  local src=$1 f0=$2 n=$3 crop=$4 w=$5 h=$6 name=$7 crf=$8 hk=$9 max=${10}
  local tmp="$OUT/.tmp-$name" cf="" vf try sw sh first
  wait_free || return 1                                      # encodes give way to another session's render too
  rm -rf "$tmp"; mkdir -p "$tmp"
  [ "$crop" != "-" ] && cf=",$crop"
  vf="trim=start_frame=$f0:end_frame=$((f0 + n)),setpts=PTS-STARTPTS$cf,scale=$w:$h:flags=lanczos,format=yuv420p"
  for try in 1 2 3; do
    log "  $name: VP9 CRF $crf, H.264 ${hk}k (try $try)"
    nice -n 15 ffmpeg -hide_banner -loglevel error -y -i "$src" -vf "$vf" -an -map_metadata -1 -c:v libvpx-vp9 -crf "$crf" -b:v 0 \
      -g 60 -row-mt 1 -deadline good -cpu-used 4 -pass 1 -passlogfile "$tmp/vp9" -f null /dev/null \
    && nice -n 15 ffmpeg -hide_banner -loglevel error -y -i "$src" -vf "$vf" -an -map_metadata -1 -c:v libvpx-vp9 -crf "$crf" -b:v 0 \
      -g 60 -row-mt 1 -deadline good -cpu-used 1 -auto-alt-ref 1 -lag-in-frames 25 -pass 2 -passlogfile "$tmp/vp9" "$tmp/$name.webm" \
    || { log "  $name: VP9 ENCODE FAILED"; return 1; }
    first=$(ffprobe -v error -select_streams v:0 -show_frames -read_intervals "%+#1" -show_entries frame=pkt_size -of csv=p=0 "$tmp/$name.webm")
    [ "${first:-0}" -ge 4000 ] || { log "  $name: WEBM FIRST FRAME ONLY ${first:-0} BYTES: each lap would start blurred"; return 1; }
    nice -n 15 ffmpeg -hide_banner -loglevel error -y -i "$src" -vf "$vf" -an -map_metadata -1 -c:v libx264 -preset slow -profile:v high -b:v "${hk}k" \
      -maxrate "$((hk * 3 / 2))k" -bufsize "$((hk * 2))k" -g 60 -pass 1 -passlogfile "$tmp/x264" -f null /dev/null \
    && nice -n 15 ffmpeg -hide_banner -loglevel error -y -i "$src" -vf "$vf" -an -map_metadata -1 -c:v libx264 -preset slow -profile:v high -b:v "${hk}k" \
      -maxrate "$((hk * 3 / 2))k" -bufsize "$((hk * 2))k" -g 60 -pass 2 -passlogfile "$tmp/x264" -movflags +faststart "$tmp/$name.mp4" \
    || { log "  $name: H.264 ENCODE FAILED"; return 1; }
    sw=$(stat -f %z "$tmp/$name.webm"); sh=$(stat -f %z "$tmp/$name.mp4")
    log "  $name: webm $sw bytes, mp4 $sh bytes (limit $max)"
    [ "$sw" -le "$max" ] && [ "$sh" -le "$max" ] && break
    [ "$try" = 3 ] && { log "  $name: STILL OVER THE SIZE LIMIT after three tries"; return 1; }
    crf=$((crf + 4)); hk=$((hk * 4 / 5))
  done
  nice -n 15 ffmpeg -hide_banner -loglevel error -y -i "$src" -vf "trim=start_frame=$f0:end_frame=$((f0 + 1)),setpts=PTS-STARTPTS$cf,scale=$w:$h:flags=lanczos" \
    -frames:v 1 -c:v libwebp -quality 82 -compression_level 6 "$tmp/$name-poster.webp" || { log "  $name: POSTER FAILED"; return 1; }
  local f
  for f in webm mp4; do
    local fr wh dur
    fr=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$tmp/$name.$f")
    wh=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$tmp/$name.$f")
    dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$tmp/$name.$f")
    log "  $name.$f: $wh, $fr frames, $dur s"
    [ "$fr" = "$n" ] && [ "$wh" = "${w}x${h}" ] || { log "  $name.$f: WRONG SHAPE (want ${w}x${h}, $n frames)"; return 1; }
  done
  seam "$tmp/$name.mp4" || { log "  $name: SEAM CHECK FAILED: the loop jumps where it repeats"; return 1; }
  "$K/bin/vk" flash "$tmp/$name.mp4" || { log "  $name: FLASH CHECK FAILED: a single-frame flash would show on every lap"; return 1; }
  mv -f "$tmp/$name.webm" "$tmp/$name.mp4" "$tmp/$name-poster.webp" "$OUT/" && rm -rf "$tmp"
  log "  $name: done -> $OUT/$name.webm, .mp4, -poster.webp"
}

log "web loops: start"
EV_OK=0; EL_OK=0; CARD_OK=0
if render ev-cable; then
  cut ev-cable/out/ev-cable.mp4 0 300 - 1280 720 ev-cable 32 1500 2000000 && EV_OK=1
  # the card: the close camera sees past the studio's backdrop above row ~140 (black), so the crop starts at row 144; it keeps
  # the car and its battery sign (x 540-1480, y 198-900 in the render) with the cubes and cable coming in from the left
  cut ev-cable/out/ev-cable.mp4 300 240 "crop=1560:936:230:144" 800 480 ev-cable-card 32 360 400000 && CARD_OK=1
fi
if render elnino-states; then
  N1=0; N2=0
  cut elnino-states/out/elnino-states.mp4 0 300 - 1280 720 elnino-normal 32 1500 2000000 && N1=1
  cut elnino-states/out/elnino-states.mp4 300 300 - 1280 720 elnino-nino 32 1500 2000000 && N2=1
  [ "$N1" = 1 ] && [ "$N2" = 1 ] && EL_OK=1
fi

# the home page's card: all three files checked above; moved into place one by one under a temporary name, the poster last (the
# page uses the video only when all three exist). electric-car.svg is left as it is.
if [ "$CARD_OK" = 1 ]; then
  ok=1
  for p in "ev-cable-card.webm:electric-car.webm" "ev-cable-card.mp4:electric-car.mp4" "ev-cable-card-poster.webp:electric-car-poster.webp"; do
    s=${p%%:*}; t=${p##*:}
    cp "$OUT/$s" "$TILES/.$t.tmp" && mv -f "$TILES/.$t.tmp" "$TILES/$t" || { ok=0; log "card: COPY FAILED for $t"; break; }
  done
  [ "$ok" = 1 ] && log "card: written to $TILES/electric-car.webm, electric-car.mp4, electric-car-poster.webp"
else
  log "card: not written to $TILES (its loop did not pass); the page keeps electric-car.svg"
fi

{
  echo "web loops, $(date '+%F %H:%M'): hero ev-cable $([ $EV_OK = 1 ] && echo ok || echo FAILED), card $([ $CARD_OK = 1 ] && echo ok || echo FAILED), El Niño pair $([ $EL_OK = 1 ] && echo ok || echo FAILED)"
  ls -l "$OUT"/*.webm "$OUT"/*.mp4 "$OUT"/*.webp 2>/dev/null
  [ "$CARD_OK" = 1 ] && ls -l "$TILES"/electric-car.*
} > "$OUT/summary.txt"
cat "$OUT/summary.txt"
log "web loops: finished"
[ "$EV_OK" = 1 ] && [ "$CARD_OK" = 1 ] && [ "$EL_OK" = 1 ]
