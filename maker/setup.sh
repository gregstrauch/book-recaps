#!/bin/sh
# Installs what add_books.py needs. Run from anywhere.
set -e
cd "$(dirname "$0")"
npm install --no-save --no-package-lock --silent @iconify-json/game-icons@1.2.4 || npm install --no-save --no-package-lock --silent @iconify-json/game-icons
pip install -q --break-system-packages kokoro-onnx soundfile
command -v ffmpeg >/dev/null || { apt-get update -qq; apt-get install -y -qq ffmpeg; }
mkdir -p models; B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s models/$f ] || curl -fL --retry 3 -o models/$f $B/$f; done
echo ready
