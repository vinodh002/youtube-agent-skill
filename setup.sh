#!/usr/bin/env bash
# One-time setup on a Linux machine or a Claude Code cloud session.
set -e
if ! command -v ffmpeg >/dev/null; then
  (sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg fonts-dejavu-core) || apt-get install -y -qq ffmpeg fonts-dejavu-core
fi
python3 -m pip install -q -r requirements.txt
echo "ready: python3, ffmpeg, edge-tts, pillow"
