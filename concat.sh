#!/usr/bin/env bash
# Concatenate MP4 clips into one file using ffmpeg's concat filter (re-encode).
# Re-encoding (vs the concat demuxer with -c copy) avoids non-monotonic-DTS warnings
# and audio glitches at clip boundaries.
#
# Usage: concat.sh <output.mp4> <clip1.mp4> <clip2.mp4> ...
# Auto-detects bundled imageio-ffmpeg if Homebrew ffmpeg is broken.

set -euo pipefail

if [ "$#" -lt 3 ]; then
  echo "Usage: $0 <output.mp4> <clip1.mp4> <clip2.mp4> [<clip3.mp4> ...]" >&2
  exit 1
fi

OUT="$1"
shift
CLIPS=("$@")
N=${#CLIPS[@]}

# Pick ffmpeg: try Homebrew first, fall back to imageio-ffmpeg bundled binary.
FFMPEG=$(command -v ffmpeg 2>/dev/null || true)
if [ -n "$FFMPEG" ]; then
  if ! "$FFMPEG" -version >/dev/null 2>&1; then
    FFMPEG=""
  fi
fi
if [ -z "$FFMPEG" ]; then
  FFMPEG=$(python3 -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())" 2>/dev/null || true)
fi
if [ -z "$FFMPEG" ]; then
  echo "No working ffmpeg found. Install with: pip3 install imageio-ffmpeg" >&2
  exit 1
fi

# Build -i flags and the concat filter expression.
INPUTS=()
FILTER=""
for i in "${!CLIPS[@]}"; do
  INPUTS+=(-i "${CLIPS[$i]}")
  FILTER+="[$i:v][$i:a]"
done
FILTER+="concat=n=$N:v=1:a=1[v][a]"

echo "Using ffmpeg: $FFMPEG" >&2
echo "Concatenating $N clips → $OUT" >&2

"$FFMPEG" -hide_banner -y \
  "${INPUTS[@]}" \
  -filter_complex "$FILTER" \
  -map "[v]" -map "[a]" \
  -c:v libx264 -preset medium -crf 20 \
  -c:a aac -b:a 192k \
  "$OUT"

echo "Done: $OUT" >&2
"$FFMPEG" -hide_banner -i "$OUT" 2>&1 | grep -E "Duration|Stream"
