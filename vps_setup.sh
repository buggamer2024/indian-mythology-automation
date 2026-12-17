#!/usr/bin/env bash
# Always-on Ubuntu/Debian VPS setup for Indian Mythology 9:16 Automation
set -e
sudo apt-get update && sudo apt-get install -y ffmpeg python3 python3-pip
pip3 install --upgrade edge-tts
echo "VPS dependencies installed. Run: python3 vps_pipeline.py"
