#!/bin/sh
# One-time setup in a fresh session. Run from anywhere: sh pipeline/setup.sh
set -e
D=$(cd "$(dirname "$0")" && pwd)
pip install --break-system-packages -q kokoro-onnx soundfile cairocffi pillow numpy 2>&1 | grep -v WARNING || true
mkdir -p "$D/tts"
for f in kokoro-v1.0.int8.onnx voices-v1.0.bin; do
  [ -s "$D/tts/$f" ] || curl -sL -o "$D/tts/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done
fc-list | grep -qi "comic relief" || echo "WARNING: Comic Relief font missing; captions fall back to another font"
which ffmpeg >/dev/null || echo "ERROR: ffmpeg missing"
ls -la "$D/tts"
