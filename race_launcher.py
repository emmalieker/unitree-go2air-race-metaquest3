"""
race_launcher.py - starts the Quest race with the digital twin (Mac, Windows, Linux), one command.

What it does
  Finds the twin repo next to this one, sets what run_with_twin.sh / run_with_twin.bat set
  (GO2_TWIN=1, GO2_TWIN_DIR, the twin shim first on PYTHONPATH, PYTHONUTF8=1) and runs
  go2_race_metaquest3.py with the same Python that runs this file. The race then starts both
  twins, the spectator view and the projector page (http://localhost:8447/show).
  MODE "real" runs the race for real dogs instead (no twin, no shim).

Run:      <venv python> race_launcher.py          (Windows desktop shortcut "Go2 Race" from setup_go2air.ps1)
Inputs   : master values below; extra arguments are passed on to the race.
Outputs  : none of its own (the race writes logs/).
Requires : the twin repo (unitree-go2air-digital-twin) next to this repo, or TWIN_DIR set.

Author: Emma L. D. Lieker, 2026-12-11, Version 1.0.0
"""

# =============================================================================
# MASTER VALUES  (edit only this block)
# =============================================================================
MODE        = "twin"                              # "twin" = digital twin | "real" = real dogs
TWIN_REPO   = "../unitree-go2air-digital-twin"    # relative = next to this repo; environment TWIN_DIR wins
RACE_SCRIPT = "go2_race_metaquest3.py"
# =============================================================================

import os
import subprocess
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    env = dict(os.environ, PYTHONUTF8="1")
    if MODE == "twin":
        twin = os.path.abspath(os.path.expanduser(os.environ.get("TWIN_DIR") or os.path.join(_HERE, TWIN_REPO)))
        if not os.path.isdir(os.path.join(twin, "twin_shim", "unitree_webrtc_connect")):
            sys.exit(f"Twin shim not found in {twin} (set TWIN_DIR=...)")
        if not os.path.isfile(os.path.join(twin, "twin_modules", "race.py")):
            sys.exit(f"The twin in {twin} is older than v1.11.0 (no twin_modules/race.py). Update the twin first.")
        old = env.get("PYTHONPATH")
        env.update(GO2_TWIN="1", GO2_TWIN_DIR=twin,
                   PYTHONPATH=os.path.join(twin, "twin_shim") + (os.pathsep + old if old else ""))
    elif MODE != "real":
        sys.exit('MODE must be "twin" or "real"')
    try:
        sys.exit(subprocess.call([sys.executable, os.path.join(_HERE, RACE_SCRIPT)] + sys.argv[1:], cwd=_HERE, env=env))
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()
