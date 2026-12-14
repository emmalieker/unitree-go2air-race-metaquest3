"""
race_world.py - The race track for the twin: a thin wrapper around the twin's race module.

What it does
  Since digital twin v1.11.0 the lane world lives in the twin repo as
  twin_modules/race.py, so the twin, this race script and any other robot's twin all use
  one copy. This file only:
    - finds the twin repo (TWIN_DIR, environment GO2_TWIN_DIR, or ../unitree-go2air-digital-twin),
    - asks the twin to load the race module alone (GO2_TWIN_MODULES = "race"),
    - re-exports what go2_race_metaquest3.py needs (layout, NOSE_M, PLAYER_RGB, lane helpers),
    - keeps the twin settings used while racing (TWIN_OVERRIDES).
  go2_twin.py --world race_world.py still works and gives a twin with only the lanes.
  Track shape (TRACK "oval" | "straight"), LAPS, obstacles and ghost settings are master
  values in twin_modules/race.py (twin v1.12.0+: race module v2.0.0, oval with laps).

Inputs   : environment GO2_TWIN_DIR (twin repo), GO2_RACE_LANE (1 = left lane, 2 = right).
Outputs  : layout() and the lane helpers (pure Python, no MuJoCo needed);
           build() / World for the twin.
v2.2.0: oval track (twin race module v2.0.0): exports to_track / pose_at / START_SIDE_OFFSET_M.
Requires : the twin repo next to this one; mujoco + numpy only on the twin side.

Author: Emma L. D. Lieker, 2026-12-07, Version 2.2.0
"""
import os
import sys

# =============================================================================
# MASTER VALUES - edit these; everything below is derived from them.
# =============================================================================
TWIN_DIR         = "../unitree-go2air-digital-twin"   # relative = next to this repo; env GO2_TWIN_DIR wins
TWIN_VIDEO_SIZE  = (1024, 576)              # dog camera and chase camera (two twins render 4 views)
TWIN_CHASE_FPS   = 15                       # chase camera frames per second
# the race script's PERFORMANCE preset passes its own chase size / fps (GO2_RACE_CHASE_SIZE "W,H", GO2_RACE_CHASE_FPS)
_cs = os.environ.get("GO2_RACE_CHASE_SIZE")
if _cs:
    TWIN_VIDEO_SIZE = tuple(int(v) for v in _cs.split(","))[:2]
TWIN_CHASE_FPS = int(os.environ.get("GO2_RACE_CHASE_FPS") or TWIN_CHASE_FPS)
TWIN_OVERRIDES   = {"BALL_ON": False, "WORLD_ON_START": "race", "ASK_PLAYER_NAME": False,
                    "COMPETITION_ON_VIDEO": False, "CAMERA_SIZE": TWIN_VIDEO_SIZE,
                    "CHASE_SIZE": TWIN_VIDEO_SIZE, "CHASE_FPS": TWIN_CHASE_FPS}

# =============================================================================
# Derived
# =============================================================================
_HERE = os.path.dirname(os.path.abspath(__file__))
_TWIN = os.environ.get("GO2_TWIN_DIR") or os.path.join(_HERE, TWIN_DIR)
_TWIN = os.path.abspath(os.path.expanduser(_TWIN))
if _TWIN not in sys.path:
    sys.path.insert(0, _TWIN)
os.environ.setdefault("GO2_TWIN_MODULES", "race")     # this twin builds the lanes only

try:
    from twin_modules.race import (                    # noqa: F401  (re-exported)
        layout, to_track, pose_at, own_lane, other_offset, build as build_race, World as RaceWorld,
        NOSE_M, LANE_WIDTH_M, PLAYER_RGB, GHOST_ALPHA, SEESAW_BOARD_M, START_SIDE_OFFSET_M)
except ImportError as e:                               # pragma: no cover
    raise ImportError(
        f"the digital twin repo was not found at {_TWIN}: set GO2_TWIN_DIR or TWIN_DIR "
        f"to the folder that holds twin_modules/ ({e})") from e

COMPETITION    = False                      # the race script does the timing, not the twin
DEFAULT_PLAYER = "player"
MODULES        = ("race",)

def _load_loader():
    """The twin's twin_world.py, loaded under its own name: go2_twin.py imports THIS file
    as "twin_world", so a plain import would find this file again."""
    import importlib.util
    path = os.path.join(_TWIN, "twin_world.py")
    spec = importlib.util.spec_from_file_location("twin_world_loader", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("twin_world_loader", mod)
    spec.loader.exec_module(mod)
    return mod


try:                                        # twin side only (needs mujoco)
    _loader = _load_loader()
    build, World, fmt_time = _loader.build, _loader.World, _loader.fmt_time
except Exception:                           # the race script on a computer without mujoco
    build = World = fmt_time = None


if __name__ == "__main__":
    print(__doc__)
    print(layout())
