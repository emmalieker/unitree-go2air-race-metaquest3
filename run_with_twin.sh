#!/usr/bin/env bash
# run_with_twin.sh - run the race referee go2_race_metaquest3.py against the digital twin (one twin per player).
#
# Usage:  PYTHON=~/.venvs/go2/bin/python ./run_with_twin.sh
#         (optional) TWIN_DIR=/path/to/twin
#         PYTHON also runs the steering scripts (STEERING_PYTHON None), so it needs their packages too.
#
# How: puts the twin's twin_shim/ first on PYTHONPATH (so `import unitree_webrtc_connect` loads
# the twin stand-in), sets GO2_TWIN=1 (applies TWIN_PRESET in the script: DRY_RUN False, mode move)
# and GO2_TWIN_DIR. The script then starts one go2_twin.py per player with race_world.py
# (TWIN_AUTOSTART; MuJoCo windows via mjpython on macOS) and stops them when you quit. The steering
# scripts it starts inherit this environment, so they talk to the twins too.
# Needs the twin v1.11.0 or newer (twin_modules/race.py, --world / --port flags) and its shim v1.2.0 (ip "host:port").
#
# Author: Emma L. D. Lieker, 2026-12-08, Version 1.1.0

# ---- MASTER VALUES ------------------------------------------------------------
HERE="$(cd "$(dirname "$0")" && pwd)"
TWIN_DIR="${TWIN_DIR:-$HERE/../unitree-go2air-digital-twin}"   # sibling folder in Robotics/
PY="${PYTHON:-python3}"
SCRIPT="go2_race_metaquest3.py"
# -------------------------------------------------------------------------------

if [ ! -d "$TWIN_DIR/twin_shim/unitree_webrtc_connect" ]; then
  echo "Twin shim not found in $TWIN_DIR/twin_shim (set TWIN_DIR=...)"; exit 1
fi
if [ ! -f "$TWIN_DIR/twin_modules/race.py" ]; then
  echo "The twin in $TWIN_DIR is older than v1.11.0 (no twin_modules/race.py). Update the twin first."; exit 1
fi
TWIN_DIR="$(cd "$TWIN_DIR" && pwd)"
cd "$HERE" || exit 1
GO2_TWIN=1 GO2_TWIN_DIR="$TWIN_DIR" PYTHONPATH="$TWIN_DIR/twin_shim${PYTHONPATH:+:$PYTHONPATH}" exec "$PY" "$SCRIPT" "$@"
