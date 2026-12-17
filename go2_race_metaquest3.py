"""
go2_race_metaquest3.py - Go2 obstacle RACE referee for Meta Quest 3 players (twin first).

How it works
  This script is the referee: it does NOT steer. Each player drives with a standalone steering
  script (STEERING_SCRIPTS: "handheld" = controller sticks, "tilt" = head tilt), which this
  script starts for them; a new steering method = one more line in STEERING_SCRIPTS plus the
  small race hook (race_link.py) in that script.
  1. Race menu (lobby) in the Quest browser, a flat page you click with the controller:
     NAME (pick a name used before or type a new one), LAPS (LAP_CHOICES), OPPONENT
     (SOLO, MY BEST = your best run, TOP RIVAL = the best run of anyone else, LIVE = the other
     headset; greyed out when there is none), STEERING. "READY UP" starts your steering script
     and opens its headset page (press its "Enter" button once to go into VR).
  2. On the track the race display is added to the steering page (race_hud.js): hold BOTH
     triggers (grips also work; head tilt too: its clutch stays locked until GO) until the text is
     filled = ready; READY? 3-2-1 GO!; clock, lap counter, checkpoints, progress, results,
     top 5, confetti. Click BOTH sticks = back to the race menu.
  3. Steering is locked during the countdown; twin: the dog jumps back to the start. Each
     run is recorded (pose + 12 joints); the ghost replays the best matching run.
  Records (plain CSV, editable): RANKING_FILE (rank, name, time, seconds, penalties, laps,
  steering, opponent, result, course, date_time; ranked separately per course + laps +
  steering) and RUNS_DIR/runs.csv. A ghost is only taken from runs with the same course,
  laps and steering.

Race rules
  Laps: lap 1 = start line -> finish line, every further lap = finish line -> finish line.
  Checkpoints in every lap (slalom on alternating sides, seesaw, either split beam, tube);
  each miss adds MISSED_PENALTY_S. No finish within TIMEOUT_PER_LAP_S x laps = DNF.
  LIVE: both players choose LIVE; player 1's laps count.

Mac race desk: http://localhost:LOBBY_PORTS[0]/race (players, ranking, both headset mirrors).
  Keys there and in this terminal: 0 = DAMPING all dogs (L2+B), 1 = Reset / Stand up all dogs
  (L2+X), g = start now (players that are on the track), r = cancel, x = forget headsets (FORGET_KEY),
  q = quit; n1 NAME / n2 NAME.

Quest link: USB cable (adb reverse for the race menu AND the steering pages) or Wi-Fi
  (https, accept each self-signed certificate once). Head tilt uses its own QUEST_LINK.

Safety: real dogs only in a clear, fenced area, the physical remote in hand (L2+B), Mac key 0.
Watching a turning video while standing still can cause motion sickness: stop at once if so.
Limits: twin first. Real dogs: positions from each dog's odometry (zeroed at GO, drifts); no
ghost or teleport; untested.

Requires: pip install aiohttp   (the steering scripts and the twin have their own requirements)
Run:      ./run_with_twin.sh   (digital twin; starts the twins and the steering scripts)

v2.0.2 (2026-12-09): after the results the old time / DNF is cleared (it stayed on screen until the next GO).
v2.0.1 (2026-12-09): every Quest on USB gets every player's ports (a single Quest was set up as P2
  only, so localhost:8447 had no link); adb reverse repeats every ADB_REFRESH_S; race menu shows the
  connection, reacts at once to a tap, never rebuilds a button while the trigger is held, SAVE button for names.
v2.0.0 (2026-12-08): referee only; steering scripts plug in (race_link.py + race_hud.js);
  race menu with names, laps 1-3, opponent, steering; trigger counts from a half pull; records
  with laps + steering. Earlier: v1.4.0 oval + laps, v1.3.0 low preset, v1.2.0 start screen.
v2.8.0 (2026-12-14): RESULT_WAIT "button": the results stay with a NEW RACE button in the headset (trigger;
  RESULT_TIMEOUT_S 120 s, then the menu by itself); RESULT_RECORD "NEW RECORD!" in the headset and on the
  projector; RESULT_CLIPS: the projector results play a pre-rendered clip (winner dances, loser Damping,
  make_result_clips.py); the single QR card has no player colour.
v2.7.3 (2026-12-14): HOW TO PLAY card starts below the subtitle on any screen shape (overlapped it on 16:10).
v2.7.2 (2026-12-14): projector timer cards show the penalty so far in red (+5 s per missed obstacle,
  all laps counted; the headset clock gets the same number).
v2.7.1 (2026-12-14): /show buttons (still only on mouse move): DAMPING all first and big; Player cards back at the top.
v2.7.0 (2026-12-14): JOIN_REMEMBER: each headset's browser remembers its Player 1 / Player 2 tap on /join,
  so the next scan goes straight to that player (chooser only when nothing is saved); JOIN_SWITCH link
  "switch player" in the race menu; FORGET_KEY x (terminal, /race, /show button) forgets all headsets.
  /show control buttons are small, above the title.
v2.6.0 (2026-12-14): SHOW_JOIN "one": ONE QR on the projector (the Quest scanner read the wrong one of two);
  it opens /join with a big Player 1 / Player 2 button. The leaderboards stretch up to it.
v2.5.4 (2026-12-14): head tilt is READY with both triggers too (grips still work); steering stays locked until GO.
  Holding the trigger through GO keeps the clutch on, with "neutral" = the head pose when it was pressed.
v2.5.3 (2026-12-14): text card: bigger font, photos of both taped sets fill the rest.
v2.5.2 (2026-12-14): text and pictogram card have the same size; the leaderboards fill the space up to the QR codes.
v2.5.1 (2026-12-14): the pictogram card reaches up to just below the title (bigger pictures, one row per step).
v2.5.0 (2026-12-14): pictograms are the default (HOW_STYLE "pictos"; controllers in first-person view) and
  the card is shorter; HOW_LANG "en" | "de" | "jp" for the projector texts; one leaderboard per steering
  (BOARD_TOP_N 3, smaller); NEW_RECORD_FX: "NEW RECORD!" + confetti on the projector (it updates live).
v2.4.0 (2026-12-14): HOW TO PLAY also as photo pictograms of the taped headsets/controllers
  (make_pictograms.py, docs/howto/); HOW_STYLE "switch" alternates text and pictures every HOW_SWITCH_S
  (key h flips). The penalty shown now comes from MISSED_PENALTY_S (the card said +10 s, the race adds 5 s).
v2.3.2 (2026-12-14): a phone that scanned the QR code became Player 1: HEADSET_ONLY (race menus open only in
  the Quest Browser or on this computer), ONE_CONTROLLER (a second device only watches), SHOW_CONTROLS_LOCAL
  (START / RESET / DAMPING of /show and /race only on this computer).
v2.3.1 (2026-12-14): the projector shows no IP address: SHOW_JOIN "qr" = QR codes only (address text
  removed, also from the page data); "off" hides the join cards, "both" = old look.
v2.3.0 (2026-12-11): projector page http://localhost:8447/show (first screen for bystanders):
  attract video of two twins racing, start/cancel/e-stop buttons, headset status per side, top 5,
  Wi-Fi QR codes, how to play; during a race the bird's-eye spectator view (race_spectator.py, both
  dogs) with the headset views lower left/right; toggles SPECTATOR / PLAYER VIEWS. Data protection:
  the projector shows "Player 1"/"Player 2", never names (SHOW_NAMES False; mirrors use ?anon=1).
v2.2.4 (2026-12-11): LIVE_WAIT_S 20: a lone LIVE player sees a countdown, then races LIVE_FALLBACK
  ("rival" = best run of anyone, the Computer if none) with the note "No live opponent joined ...".
v2.2.3 (2026-12-11): the steering scripts get the race's QUEST_LINK: head tilt served USB only, so
  READY UP over Wi-Fi stayed in the race menu (needs head tilt 1.2.7).
v2.2.2 (2026-12-11): the old "player 1"/"player 2" runs show as Anonymous in the top lists and ghost labels.
v2.2.1 (2026-12-11): ANONYMOUS_NAME "Anonymous" is the first name in the menu and every player's
  start name (no one has to type a name); old "player 1"/"player 2" are hidden (HIDDEN_NAMES).
  Started without run_with_twin.sh = REAL-DOG mode: the start now says so loudly
  (no twin is started); when a steering script stops, the race menu shows its last log line (e.g.
  'Robot not found') and, in real-dog mode, how to start the twin instead.
v2.2.0 (2026-12-11): race menu INSIDE VR on the steering page (VR_MENU): sticks choose, trigger selects,
  letter grid for new names; the headset stays in VR from player to player (a steering change still
  opens the other script's page once).
v2.1.0 (2026-12-11): demo loop: the race menu comes back after every run (MENU_AFTER_RUN), the next
  player starts unnamed; steering locked from joining until GO; READY puts the dog on its start
  (TELEPORT_ON_READY) and re-centres the screen; the trigger no longer re-centres in the race;
  COMPUTER opponent (simulated runs in COMPUTER_RUNS_DIR, make_computer_runs.py), name reserved.
v2.0.3 (2026-12-11): Windows-ready: twins open their MuJoCo window with plain python, steering scripts
  are stopped with Ctrl+Break (own process group), Wi-Fi certificate without openssl ('cryptography').
v2.10.0 (2026-12-17): /show Cancel (and Mac key r) sends BOTH players straight back to the race menu;
  hold left X QUIT_HOLD_S in the headset = quit to the race menu ("hold X to quit" in red, upper left,
  Japanese QUIT_TEXT_JA by MENU_LANG;
  X = inset/teleport of the steering scripts is off in the race); /show shows each headset view as soon
  as it connects, stacked under the Player cards (VIEWS_STACK_VW) outside the race.
v2.9.0 (2026-12-17): MENU_LANG "en" | "ja" | "both" (default, user's request): race menu labels NAME,
  LAPS, OPPONENT, STEERING and READY UP in English and/or Japanese (MENU_JA); names stay as typed.
v2.8.4 (2026-12-17): "low" keeps the left Y button (screen head-centred <-> room-fixed, user's request);
  steering scripts gyro 1.4.0 / handheld 1.6.0 recentre on the trigger between GO and the finish.
Author: Emma L. D. Lieker, 2026-12-08 (2.1.0-2.3.0: 2026-12-11, 2.3.1-2.8.3: 2026-12-14, 2.8.4-2.10.0: 2026-12-17), Version 2.10.0
"""

# =============================================================================
# MASTER VALUES  (edit only this block)
# =============================================================================
# ---- Race ----
LAP_CHOICES    = (1, 2, 3)      # laps offered in the race menu (first = default)
LIVE_WAIT_S    = 20             # a lone LIVE player waits this long (countdown shown), then races LIVE_FALLBACK; None = wait forever
LIVE_FALLBACK  = "rival"        # "rival" = best run of anyone (the Computer if none) | "computer" | "mine" | "solo"
FALLBACK_NOTE_S = 8             # how long "no live opponent ..." stays on the headset
MENU_LANG      = "both"         # race menu labels: "en" | "ja" | "both" (English + Japanese); names stay as typed
MENU_JA        = {"NAME": "名前", "LAPS": "周回数", "OPPONENT": "対戦相手", "STEERING": "操作方法",
                  "READY UP": "準備OK"}          # Japanese labels (same words as the head-tilt cheat sheet)
OPPONENT_LABELS = {"solo": "SOLO", "mine": "MY BEST", "rival": "TOP RIVAL", "computer": "COMPUTER", "live": "LIVE"}
DEFAULT_OPPONENT = "rival"      # preselected if available, else solo (TOP RIVAL falls back to the Computer run)
COUNTDOWN_S    = 3              # READY? 3-2-1-GO, steering locked
TIMEOUT_PER_LAP_S = 150         # no finish within this x laps = DNF
END_AT_FIRST   = True           # live race ends when the first player finishes (False: wait for both)
CHECKPOINTS    = True           # every obstacle must be passed (else + MISSED_PENALTY_S each)
MISSED_PENALTY_S = 5.0
CP_MARGIN_M    = 0.10           # checkpoint tolerance beside the seesaw / beam / tube
START_HOLD_S   = 1.0            # hold both ready buttons this long = ready
TELEPORT_ON_START = True        # twin: dogs back to their start when the countdown begins
RESULT_SHOW_S  = 12.0           # winner banner + top N + confetti (RESULT_WAIT "timer")
RESULT_WAIT    = "button"       # "button" = results stay until the player pulls a trigger on NEW RACE (then the menu)
                                # | "timer" = RESULT_SHOW_S, then the menu (old behaviour, with "hold = race again")
RESULT_TIMEOUT_S = 120          # "button": nobody pressed -> back to the menu by itself (None = wait forever)
RESULT_BUTTON_DELAY_S = 1.5     # NEW RACE answers only after this (a trigger still held at the finish doesn't count)
RESULT_RECORD  = True           # "NEW RECORD!" on the results (headset + projector) when a run sets the best time
RESULT_CLIPS   = True           # projector results: winner Dance / loser Damping clip (make_result_clips.py)
CLIP_DIR       = "docs/results" # p1_wins.mp4, p2_wins.mp4, p1_solo_win.mp4 ... + clips.json
RANKING_TOP_N  = 5
RANKING_FILE   = "data/race_rankings.csv"   # relative = next to this script
RUNS_DIR       = "data/runs"
RECORD_HZ      = 20
GHOST_HZ       = 20             # ghost updates sent to the twins
CONFETTI       = True
CONFETTI_S     = 4.0
ANONYMOUS_NAME = "Anonymous"    # first name in the menu and every player's start name: no need to type a name
HIDDEN_NAMES   = ("player 1", "player 2")   # old default names: kept in the records, not offered in the menu
NAME_MAX_CHARS = 20
NAMES_IN_MENU  = 12             # names from the records offered as buttons (newest first)
COMPUTER_NAME  = "Computer"     # simulated ghost (make_computer_runs.py); no player may take this name
COMPUTER_RUNS_DIR = "computer_runs"   # the public Computer runs (data/ with the players' runs stays private)
MENU_AFTER_RUN = True           # after the results each headset goes back to the race menu (demo queue)
NAME_RESET_AFTER_RUN = True     # ... and the next player starts as ANONYMOUS_NAME until they pick a name
TELEPORT_ON_READY = True        # twin: READY puts the dog back on its start (locked until GO)
VR_MENU        = True           # race menu inside VR on the steering page (no "Enter VR" per run); False = flat page
MENU_REPEAT_S  = 0.25           # in-VR menu: a held stick repeats this often
KEYBOARD_KEYS  = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-"   # in-VR letter grid for a new name (+ space, aA, delete, OK)

# ---- Steering scripts (each a standalone repo; relative = next to this repo) ----
STEERING_SCRIPTS = {
    "handheld": "../unitree-go2air-control-metaquest3-handheld/go2_metaquest3_handheld.py",
    "tilt":     "../unitree-go2air-control-metaquest3-gyro/go2_metaquest3_gyro.py",
}
STEERING_LABELS = {"handheld": "HANDHELD", "tilt": "HEAD TILT"}
READY_BUTTONS  = {"handheld": ("trigger", "grip"),   # first = the one named on screen
                  "tilt": ("trigger", "grip")}       # head tilt too: the clutch is locked until GO anyway
READY_TEXT     = {"trigger": "HOLD BOTH TRIGGERS", "grip": "HOLD BOTH GRIPS"}
DEFAULT_STEERING = "handheld"
STEERING_PYTHON = None          # None = the Python running this script
STEERING_OVERRIDES = {}         # extra master values for every steering script, e.g. {"PANEL_HFOV_DEG": 60}
RACE_STEER_VALUES = {"RECENTER_ON_TRIGGER": False,  # always in the race: the trigger means READY, not re-centre
                     "BTN_INSET": 99}              # left X = quit (QUIT_HOLD_S), not inset / teleport
QUIT_HOLD_S    = 1.0            # hold left X this long in the headset = quit to the race menu (None = off)
QUIT_TEXT      = "hold X to quit"   # red, upper left of the headset view (hidden on projector mirrors)
QUIT_TEXT_JA   = "Xボタン長押しで終了"   # Japanese (MENU_LANG "ja" / "both": under the English line); draft, not native-checked
STEER_START_TIMEOUT_S = 40

# ---- Players / ports ----
N_PLAYERS      = 2              # race menus served (live races need 2)
QUEST_SERIALS  = None           # None = every Quest on USB gets every player's ports (open 8447 = P1, 8457 = P2);
                                # or a tuple of adb serials to limit it to those headsets
ADB_REFRESH_S  = 10             # repeat adb reverse this often (Quest plugged in late or rebooted); 0 = once
LOBBY_PORTS    = (8447, 8457)   # race menu, USB: http://localhost:<port>
LOBBY_WIFI_PORTS = (8448, 8458) # race menu, Wi-Fi: https://<Mac IP>:<port>
STEER_PORTS    = ((8471, 8472), (8481, 8482))   # steering page per player: (USB http, Wi-Fi https)
LINK_PORT      = 8490           # steering scripts <-> referee (this computer only)
PLAYER_COLORS  = ("#2e8cff", "#ff8c1a")      # same as the twin's PLAYER_RGB
DOG_IPS        = (None, None)   # real dogs: IP of each dog (None = the steering script discovers it)
DOG_SERIALS    = (None, None)   # real dogs: serial number of each dog
TWIN_PORTS     = (8765, 8775)   # twin: one go2_twin.py per player
TWIN_PANEL_PORTS = (8766, 8776)
TWIN_AUTOSTART = True           # twin: start the twins from here
TWIN_VIEWER    = True           # twin: MuJoCo windows (macOS needs mjpython; else headless)
TWIN_START_TIMEOUT_S = 40
TWIN_CHASE_SIZE = (1024, 576)   # twin: 3rd-person camera size
TWIN_CHASE_FPS = 15

# ---- Safety ----
DEFAULT_MODE   = "stationary"   # steering scripts start in this mode ("stationary" | "move" | "freeze"),
                                # approved once here with 'yes'
ESTOP_KEY      = "0"
RESET_KEY      = "1"

# ---- Links / logs ----
QUEST_LINK     = "both"         # race menu: "usb" | "wifi" | "both"
OPEN_DESK      = False          # open the race desk (operator page) at start
# ---- Projector page /show (first screen for bystanders) ----
OPEN_SHOW      = True           # open http://localhost:8447/show at start (projector: F11 = full screen)
SHOW_NAMES     = False          # False = projector shows "Player 1"/"Player 2", no names (data protection)
BOARD_NAMES    = True           # leaderboards show the chosen names (players pick names for the board)
LOST_LABEL     = "Lost"         # shown instead of "DNF" (no finish in time / stopped)
SPECTATOR_ON   = True           # bird's-eye view of both dogs (race_spectator.py); toggle on the page
SPECTATOR_PORT = 8496           # spectator MJPEG: http://127.0.0.1:8496/stream.mjpg (this computer only)
SPECTATOR_SIZE = (1280, 720)
SPECTATOR_FPS  = 15
SPECTATOR_HZ   = 20             # poses sent to the spectator per second
PLAYER_VIEWS_ON = True          # headset views lower left (Player 1) / lower right (Player 2); toggle on the page
VIEWS_STACK_VW = 22             # outside the race: each headset view (once connected) stacked under the Player cards, width in vw (0 = off)
PLAYER_SIDES   = ("left", "right")   # where Player 1 / Player 2 stand (label the headsets the same way)
BOARD_TOP_N    = 3              # best runs per leaderboard on the projector (one board per steering)
NEW_RECORD_FX  = True           # projector: "NEW RECORD!" + confetti when a run becomes the best of its board
NEW_RECORD_S   = 6.0
HEADSET_ONLY   = True           # race menus open only in the Quest Browser (or on this computer); a phone gets "use the headset"
ONE_CONTROLLER = True           # one device per player menu; a second one only watches (no name/laps/READY UP)
SHOW_CONTROLS_LOCAL = True      # START / RESET / DAMPING keys of /show and /race work only on this computer
HEADSET_UA     = ("OculusBrowser",)   # User-Agent words of allowed headset browsers (easy to fake: a casual lock, not security)
HOW_STYLE      = "pictos"       # HOW TO PLAY card: "pictos" (photo pictograms) | "switch" (alternate) | "text"; key h flips
HOW_LANG       = "en"           # projector language: "en" | "de" | "jp" (Player 1/2, Quest, READY, 3-2-1-GO stay as they are)
HOW_SWITCH_S   = 10             # seconds per version with "switch"
HOWTO_DIR      = "docs/howto"   # step1_headset.png ... step5_checkpoints.png (make_pictograms.py)
SHOW_JOIN      = "one"          # projector join cards: "one" (ONE QR -> page with Player 1 / Player 2 buttons),
                                # "qr" (a QR per player), "both" (QR + address text), "off" (none)
                                # QR needs the "segno" package; without it "qr" shows nothing
JOIN_REMEMBER  = True           # /join: each headset's browser remembers its Player 1/2 tap and goes straight there
                                # next time (chooser again if nothing saved, browser data cleared or laptop IP changed)
JOIN_SWITCH    = True           # race menu shows a small "switch player" link back to the Player 1 / Player 2 buttons
FORGET_KEY     = "x"            # laptop key (terminal, /race; button on /show): forget the choice of ALL headsets
JOIN_EPOCH_FILE = "data/join_epoch.txt"   # counter behind FORGET_KEY (kept across restarts)
ATTRACT_VIDEO  = "docs/attract.mp4"   # looping video on the start screen (make_attract_video.py)
LOG_DIR        = "logs"

# ---- Performance (twin): "normal" | "low" (lighter Mac) ----
PERFORMANCE    = "low"
PERFORMANCE_PRESETS = {
    "low": {"TWIN_VIEWER": False, "TWIN_CHASE_SIZE": (960, 540), "TWIN_CHASE_FPS": 12,
            "STEER": {"MAIN_VIEW": "third", "INSET_ON": False, "CAMERA_SOURCE": None,   # 3rd person only
                      "VIDEO_MAX_FPS": 15,
                      "BTN_VIEW": 99, "BTN_B": 99, "BTN_INSET": 99}},  # A/B/X off (Y = head/room screen stays on)
}

TWIN_PRESET    = {"DEFAULT_MODE": "move"}   # applied only via run_with_twin.sh (GO2_TWIN=1)
# =============================================================================

import os
import re
import ssl
import sys
import csv
import json
import math
import time
import bisect
import shutil
import signal
import socket
import asyncio
import threading
import subprocess
import webbrowser
from datetime import datetime

from aiohttp import web, WSMsgType

_TWIN = os.environ.get("GO2_TWIN") == "1"
_WIN = sys.platform == "win32"   # Windows: Ctrl+Break stops steering scripts, twins need no mjpython
if _TWIN:
    globals().update(TWIN_PRESET)
_PERF = PERFORMANCE_PRESETS.get(PERFORMANCE, {}) if _TWIN else {}
for _k, _v in _PERF.items():
    if _k != "STEER":
        globals()[_k] = _v

import race_world                                           # noqa: E402  (track + twin wrapper)

# ---- Derived values ---------------------------------------------------------
_HERE      = os.path.dirname(os.path.abspath(__file__))
_path      = lambda p: p if os.path.isabs(p) else os.path.join(_HERE, p)
try:                                              # RESULT_CLIPS: the clips loop from here (make_result_clips.py)
    with open(os.path.join(_path(CLIP_DIR), "clips.json"), encoding="utf-8") as _fh:
        _CLIP_LOOP_S = float(json.load(_fh).get("loop_from_s", 0.0))
except (OSError, ValueError):
    _CLIP_LOOP_S = 0.0
_LOG_DIR   = _path(LOG_DIR)
_LOG_PATH  = os.path.join(_LOG_DIR, f"go2_race_{datetime.now():%Y%m%d_%H%M%S}.csv")
_RANK_PATH = _path(RANKING_FILE)
_RUNS_DIR  = _path(RUNS_DIR)
_COMPUTER_DIR = _path(COMPUTER_RUNS_DIR)
_CERT_DIR  = os.path.join(_HERE, "certs")
_USB  = QUEST_LINK in ("usb", "both")
_WIFI = QUEST_LINK in ("wifi", "both")
_MODES = ["freeze", "stationary", "move"]
_LAYOUT = race_world.layout()
_LAP = _LAYOUT.get("lap_m")                                # None on the straight track
_FIN = _LAYOUT["finish_s"]
_COURSE = re.sub(r"\s*x\d+\b", "", _LAYOUT["course"])      # laps are a race choice, not the course
_STATIONS = ["slalom", "seesaw", "beam", "tube"]
_VM_ROWS = ["name", "laps", "opp", "steering", "go"]       # in-VR menu rows
_VM_NEW = "+ NEW NAME"
_KB = list(KEYBOARD_KEYS) + ["SPACE", "aA", "DEL", "OK", "CANCEL"]
_KB_COLS = 10
_RUN_COLS = ["t", "x", "y", "z", "qw", "qx", "qy", "qz"] + [f"q{i}" for i in range(12)]
_RUN_INDEX_COLS = ["file", "name", "seconds", "raw_seconds", "penalties", "finished", "laps", "steering",
                   "course", "date_time"]
_RANK_COLS = ["rank", "name", "time", "seconds", "penalties", "laps", "steering", "opponent", "result",
              "course", "date_time"]
_STEER_OVR = dict(_PERF.get("STEER", {}), **STEERING_OVERRIDES, **RACE_STEER_VALUES)

if not set(READY_BUTTONS) >= set(STEERING_SCRIPTS) or not set(STEERING_LABELS) >= set(STEERING_SCRIPTS):
    sys.exit("every STEERING_SCRIPTS name needs READY_BUTTONS and STEERING_LABELS")
if MENU_LANG not in ("en", "ja", "both"):
    sys.exit('MENU_LANG must be "en", "ja" or "both"')
if DEFAULT_MODE not in _MODES:
    sys.exit(f"DEFAULT_MODE must be one of {_MODES}")
if not LAP_CHOICES or any(int(n) < 1 for n in LAP_CHOICES) or (_LAP is None and max(LAP_CHOICES) > 1):
    sys.exit("LAP_CHOICES must be >= 1 (and only 1 on the straight track)")


def fmt_time(secs):
    if secs is None:
        return "-"
    m, s = divmod(max(0.0, secs), 60)
    return f"{int(m)}:{s:05.2f}"


def clean_name(name, default):
    name = " ".join(str(name).replace(",", " ").split())[:NAME_MAX_CHARS]
    return name or default


def reserved(name):
    """True for COMPUTER_NAME in any spelling (case, spaces, dots: "computer", "C O M P U T E R")."""
    key = lambda v: re.sub(r"[^0-9a-z]", "", str(v).casefold())
    return bool(key(name)) and key(name) == key(COMPUTER_NAME)


def computer_run(laps, steering):
    return find_run("rival", "", laps, steering, runs_dir=_COMPUTER_DIR)


# ---- Track geometry (pure functions: unit-tested) -----------------------------
def yaw_of(q):
    w, x, y, z = q
    return math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def to_lane(pos, quat, origin):
    """Dog pose -> track coordinates. origin = (x0, y0, yaw0) of the dog at GO (twin: zeros)."""
    x0, y0, a = origin
    dx, dy = pos[0] - x0, pos[1] - y0
    c, s = math.cos(-a), math.sin(-a)
    w, qx, qy, qz = quat
    hw, hz = math.cos(-a / 2), math.sin(-a / 2)
    q = [hw * w - hz * qz, hw * qx - hz * qy, hw * qy + hz * qx, hw * qz + hz * w]
    return c * dx - s * dy, s * dx + c * dy, pos[2], q


def race_m(laps):
    return _FIN + (laps - 1) * (_LAP or 0.0)


def track_s(prev, x, y):
    """(s, d): s = metres along the centre line since the start (counted on over laps), d = sideways."""
    s, d = race_world.to_track(x, y)
    if not _LAP:
        return s, d
    if prev is None:
        return (s if s < _LAP / 2 else s - _LAP), d
    return prev + ((s - prev) + _LAP / 2) % _LAP - _LAP / 2, d


def lap_of(s, laps):
    """0-based lap: a new lap starts each time the robot passes the finish line."""
    if not _LAP:
        return 0
    return max(0, min(laps - 1, math.floor((s - _FIN) / _LAP) + 1))


def new_progress(laps):
    return {"s": None, "laps": [{"sides": [None] * len(_LAYOUT["cones"]), "seesaw": None, "beam": None,
                                 "tube": None} for _ in range(laps)]}


def update_progress(pr, x, y):
    ps = pr["s"]
    s, d = track_s(ps, x, y)
    pr["s"] = s
    if ps is None:
        return
    L = _LAYOUT
    for k, lap in enumerate(pr["laps"]):
        off = k * (_LAP or 0.0)
        for i, cs in enumerate(L["cones"]):
            if ps < cs + off <= s:
                lap["sides"][i] = 1 if d > 0 else -1
        for st in ("seesaw", "beam", "tube"):
            if ps < L[st][1] + off <= s:
                if st == "seesaw":
                    ok = abs(d) <= L["seesaw_half_w"] + CP_MARGIN_M
                elif st == "beam":
                    ok = min(abs(d - b) for b in L["beam_lanes"]) <= L["beam_half_w"] + CP_MARGIN_M
                else:
                    ok = abs(d) <= L["tube_r"] + CP_MARGIN_M
                lap[st] = ok


def _lap_status(lap, s, k, final):
    L = _LAYOUT
    off = k * (_LAP or 0.0)
    sides = lap["sides"]
    out = {}
    if final or s > L["cones"][-1] + off + 0.3:
        out["slalom"] = all(v is not None for v in sides) and all(a != b for a, b in zip(sides, sides[1:]))
    else:
        out["slalom"] = None
    for st in ("seesaw", "beam", "tube"):
        v = lap[st]
        if v is None and (final or s > L[st][2] + off + 0.3):
            v = False
        out[st] = v
    return out


def live_penalty(pr):
    """Penalty seconds so far: missed obstacles of the laps already done + passed ones of this lap."""
    if not CHECKPOINTS or pr["s"] is None:
        return 0
    n = len(pr["laps"])
    k = lap_of(pr["s"], n)
    miss = sum(v is False for j in range(k + 1) for v in _lap_status(pr["laps"][j], pr["s"], j, j < k).values())
    return miss * MISSED_PENALTY_S


def station_status(pr):
    s = pr["s"]
    if s is None:
        return {st: None for st in _STATIONS}
    k = lap_of(s, len(pr["laps"]))
    return _lap_status(pr["laps"][k], s, k, False)


def penalties(pr):
    if not CHECKPOINTS:
        return 0, []
    n, missed = len(pr["laps"]), []
    for k, lap in enumerate(pr["laps"]):
        st = _lap_status(lap, 0.0, k, final=True)
        missed += [(f"{m} (lap {k + 1})" if n > 1 else m) for m in _STATIONS if st[m] is False]
    return len(missed) * MISSED_PENALTY_S, missed


def crossed_finish(s, laps):
    return s is not None and s + race_world.NOSE_M >= race_m(laps)


def frac_of(s, laps):
    return 0.0 if s is None else max(0.0, min(1.0, s / race_m(laps)))


def ghost_track(frames):
    out, prev = [], None
    for f in frames:
        prev, _ = track_s(prev, f[1], f[2])
        out.append(prev)
    return out


def decide(results):
    """results: [{name, total or None}]. Returns (winner index or None, margin s, tie)."""
    done = sorted((r["total"], i) for i, r in enumerate(results) if r.get("total") is not None)
    if not done:
        return None, 0.0, False
    if len(done) > 1 and abs(done[1][0] - done[0][0]) < 0.005:
        return None, 0.0, True
    return done[0][1], (done[1][0] - done[0][0]) if len(done) > 1 else 0.0, False


# ---- Records (plain CSV files) -------------------------------------------------
def _read_csv(path):
    try:
        with open(path, newline="") as fh:
            return list(csv.DictReader(fh))
    except FileNotFoundError:
        return []


def _norm(r):
    """Old rows (before v2.0.0): laps from 'x1' in the course name, steering = handheld."""
    c = r.get("course", "") or ""
    m = re.search(r"\s*x(\d+)\b", c)
    r["course"] = re.sub(r"\s*x\d+\b", "", c)
    r["laps"] = str(r.get("laps") or (m.group(1) if m else "1"))
    r["steering"] = r.get("steering") or "handheld"
    return r


def group_of(laps, steering):
    return (_COURSE, str(laps), steering)


def group_text(laps, steering):
    return f"{laps} lap{'s' if int(laps) > 1 else ''}, {STEERING_LABELS.get(steering, steering).lower()}"


def _gkey(r):
    return (r.get("course", ""), str(r.get("laps", "1")), r.get("steering", ""))


def load_ranking(path=None):
    rows = []
    for r in _read_csv(path or _RANK_PATH):
        try:
            r["seconds"] = float(r["seconds"])
            rows.append(_norm(r))
        except (KeyError, TypeError, ValueError):
            continue
    return rows


def save_ranking(row, path=None):
    """Add a finish, rank per course + laps + steering, rewrite. Returns (rank, top rows)."""
    path = path or _RANK_PATH
    rows = load_ranking(path)
    mine = _norm(dict(row))
    rows.append(mine)
    rows.sort(key=lambda r: (_gkey(r), r["seconds"]))
    n, rank = {}, 0
    for r in rows:
        n[_gkey(r)] = n.get(_gkey(r), 0) + 1
        r["rank"] = n[_gkey(r)]
        if r is mine:
            rank = r["rank"]
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(_RANK_COLS)
            for r in rows:
                w.writerow([r["rank"], r.get("name", ""), fmt_time(r["seconds"]), f"{r['seconds']:.2f}",
                            r.get("penalties", ""), r["laps"], r["steering"], r.get("opponent", ""),
                            r.get("result", ""), r["course"], r.get("date_time", "")])
    except OSError as e:
        print(f"ranking not saved: {e}")
    top = [r for r in rows if _gkey(r) == _gkey(mine)][:RANKING_TOP_N]
    return rank, [[r["rank"], shown_name(r.get("name", "")), fmt_time(r["seconds"]), r is mine] for r in top]


_FALLBACK_TEXT = {"rival": "the best run", "computer": "the Computer", "mine": "your best run", "solo": "against the clock"}


def shown_name(name):
    """Old default names (HIDDEN_NAMES) are shown as ANONYMOUS_NAME; the records keep them."""
    return ANONYMOUS_NAME if str(name).casefold() in {n.casefold() for n in HIDDEN_NAMES} else name


def anon_ghost(row):
    """Projector label of a replay ghost: the Computer keeps its name, a person's run does not."""
    if not row:
        return "ghost"
    return COMPUTER_NAME if reserved(row["name"]) else "best run"


def board_name(name):
    """Name on a leaderboard (BOARD_NAMES True: the chosen name)."""
    return shown_name(name) if BOARD_NAMES else public_name(name)


def public_name(name):
    """Name as the projector may show it (SHOW_NAMES False: "Player", the Computer keeps its name)."""
    if SHOW_NAMES or reserved(name):
        return shown_name(name)
    return "Player"


SHOW_TEXT = {   # projector page texts per HOW_LANG ({pen} = MISSED_PENALTY_S, {n} = laps)
    "en": {"sub": "Race a robot dog through the obstacle course with a Meta Quest 3", "how": "HOW TO PLAY",
           "l1": "Put on the headset on your side (Player 1 left, Player 2 right).",
           "l2": "Choose laps, opponent and steering with the sticks; trigger = select.",
           "l3": "Hold <b>both triggers</b> = READY. The dog waits until 3 - 2 - 1 - GO.",
           "l4": "<b>Sticks:</b> left stick walks, right stick turns. <b>Head tilt:</b> hold a trigger, look down to walk, turn your head to turn.",
           "l5": "Fastest time through all checkpoints wins. A missed obstacle = +{pen} s.",
           "c1": "Headset on your side", "c2": "Stick = choose, trigger = select",
           "c3": "Both triggers = READY, then 3 - 2 - 1 - GO", "c4": "Left stick walks, right stick turns",
           "c5": "Missed obstacle = +{pen} s", "best": "BEST 3", "lap": "{n} lap", "laps": "{n} laps",
           "handheld": "handheld", "tilt": "head tilt", "empty": "no runs yet - be the first!",
           "scan": "Scan with the Quest", "record": "NEW RECORD!", "left": "left", "right": "right",
           "off": "no headset", "menu": "in the race menu", "ready": "getting ready", "countdown": "countdown",
           "running": "racing", "results": "finished"},
    "de": {"sub": "Steuere einen Roboterhund mit der Meta Quest 3 durch den Hindernisparcours", "how": "SO GEHT'S",
           "l1": "Setz das Headset auf deiner Seite auf (Player 1 links, Player 2 rechts).",
           "l2": "Wähle Runden, Gegner und Steuerung mit den Sticks; Trigger = auswählen.",
           "l3": "<b>Beide Trigger</b> halten = READY. Der Hund wartet bis 3 - 2 - 1 - GO.",
           "l4": "<b>Sticks:</b> linker Stick läuft, rechter Stick dreht. <b>Kopfneigung:</b> Trigger halten, nach unten schauen zum Laufen, Kopf drehen zum Drehen.",
           "l5": "Die schnellste Zeit durch alle Checkpoints gewinnt. Verpasstes Hindernis = +{pen} s.",
           "c1": "Headset auf deiner Seite", "c2": "Stick = wählen, Trigger = bestätigen",
           "c3": "Beide Trigger = READY, dann 3 - 2 - 1 - GO", "c4": "Linker Stick läuft, rechter Stick dreht",
           "c5": "Verpasstes Hindernis = +{pen} s", "best": "BESTE 3", "lap": "{n} Runde", "laps": "{n} Runden",
           "handheld": "Controller", "tilt": "Kopfneigung", "empty": "noch keine Läufe - sei die/der Erste!",
           "scan": "Mit der Quest scannen", "record": "NEUER REKORD!", "left": "links", "right": "rechts",
           "off": "kein Headset", "menu": "im Rennmenü", "ready": "macht sich bereit", "countdown": "Countdown",
           "running": "im Rennen", "results": "im Ziel"},
    "jp": {"sub": "Meta Quest 3でロボット犬を操り、障害物コースを駆け抜けよう", "how": "遊び方",
           "l1": "自分の側のヘッドセットを装着（Player 1は左、Player 2は右）。",
           "l2": "スティックで周回数・対戦相手・操作方法を選び、トリガーで決定。",
           "l3": "<b>両方のトリガー</b>を押し続ける＝READY。3 - 2 - 1 - GOまで犬は待ちます。",
           "l4": "<b>スティック：</b>左スティックで歩く、右スティックで曲がる。<b>頭の傾き：</b>トリガーを押したまま下を向くと歩き、頭を回すと曲がる。",
           "l5": "全チェックポイントを最速で通過した人の勝ち。障害物を飛ばすと +{pen} 秒。",
           "c1": "自分の側のヘッドセット", "c2": "スティック＝選ぶ、トリガー＝決定",
           "c3": "両方のトリガー＝READY、そして 3 - 2 - 1 - GO", "c4": "左スティック＝歩く、右スティック＝曲がる",
           "c5": "障害物を飛ばすと +{pen} 秒", "best": "トップ3", "lap": "{n}周", "laps": "{n}周",
           "handheld": "コントローラー", "tilt": "頭の傾き", "empty": "まだ記録なし。最初の記録を！",
           "scan": "Questでスキャン", "record": "新記録！", "left": "左", "right": "右",
           "off": "ヘッドセットなし", "menu": "レースメニュー中", "ready": "準備中", "countdown": "カウントダウン",
           "running": "レース中", "results": "ゴール"},
}


def show_text():
    t = dict(SHOW_TEXT.get(HOW_LANG, SHOW_TEXT["en"]))
    return {k: v.replace("{pen}", f"{MISSED_PENALTY_S:g}") for k, v in t.items()}


def _is_local(request):
    return request.remote in ("127.0.0.1", "::1", "localhost")


def _headset_ok(request):
    """HEADSET_ONLY: Quest Browser or this computer (USB headsets come in over adb reverse = local)."""
    ua = request.headers.get("User-Agent", "")
    return not HEADSET_ONLY or _is_local(request) or any(w in ua for w in HEADSET_UA)


def _client_id(request):
    return f"{request.remote}|{request.headers.get('User-Agent', '')}"


_HEADSET_ONLY_PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Go2 Quest race</title></head><body style="background:#0b0d12;color:#f2f2f2;font:20px system-ui,sans-serif;
padding:8vw;text-align:center"><h1 style="color:#ffd23f">Use the headset</h1>
<p>This race menu opens in the Meta Quest 3 Browser. Put on the headset on your side and open the menu there.</p>
<p style="color:#9a9a9a">Watching? The race is on the big screen.</p></body></html>"""


_JOIN_PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Go2 Quest race</title><style>body{margin:0;background:#0b0d12;color:#f2f2f2;font-family:system-ui,sans-serif;
height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4vh}
h1{margin:0;color:#ffd23f;font-size:6vh}#b{display:flex;gap:4vw}a{display:block;padding:6vh 6vw;border-radius:3vh;
font-size:7vh;font-weight:900;color:#fff;text-decoration:none;border:1vh solid}</style></head><body>
<h1>GO2 QUEST RACE</h1><div id="b"></div><script>
const P = __PORTS__, C = __COLORS__, E = __EPOCH__, R = __REMEMBER__, K = 'go2race_join';
const url = (i) => `${location.protocol}//${location.hostname}:${P[i]}/`;
let s = null; try { s = JSON.parse(localStorage.getItem(K)); } catch (e) {}
const pick = new URLSearchParams(location.search).has('pick');   // "switch player": show the buttons
if (R && !pick && s && s.e === E && s.p >= 0 && s.p < P.length) {
  document.getElementById('b').innerHTML = `<h1 style="color:${C[s.p]}">Player ${s.p + 1}</h1>`;
  location.replace(url(s.p));
} else {
  document.getElementById('b').innerHTML = P.map((p, i) => `<a id="p${i}" style="border-color:${C[i]};background:${C[i]}33"
    href="${url(i)}">Player ${i + 1}</a>`).join('');
  P.forEach((p, i) => document.getElementById('p' + i).addEventListener('click', () => {
    if (R) try { localStorage.setItem(K, JSON.stringify({p: i, e: E})); } catch (e) {} }));
}
</script></body></html>"""


def join_url(k):
    """Race menu address of player k (only for the QR code, or shown as text with SHOW_JOIN "both")."""
    return f"https://{lan_ip()}:{LOBBY_WIFI_PORTS[k]}" if _WIFI else f"http://localhost:{LOBBY_PORTS[k]}"


def qr_svg(text):
    """QR code of text as SVG (None without the 'segno' package)."""
    try:
        import segno
    except ImportError:
        return None
    import io
    b = io.BytesIO()
    segno.make(text, error="m").save(b, kind="svg", scale=6, border=2, dark="#000", light="#fff")
    return b.getvalue().decode()


def top_rows(laps, steering, path=None):
    g = group_of(laps, steering)
    rows = sorted((r for r in load_ranking(path) if _gkey(r) == g), key=lambda r: r["seconds"])
    return [[i + 1, shown_name(r.get("name", "")), fmt_time(r["seconds"]), False] for i, r in enumerate(rows[:RANKING_TOP_N])]


def known_names(path=None, runs_dir=None):
    """Names from the ranking and the runs, newest first."""
    seen, out = set(), []
    rows = load_ranking(path) + [_norm(r) for r in _read_csv(os.path.join(runs_dir or _RUNS_DIR, "runs.csv"))]
    for r in sorted(rows, key=lambda r: r.get("date_time", ""), reverse=True):
        nm = (r.get("name") or "").strip()
        if nm and nm.casefold() not in seen:
            seen.add(nm.casefold())
            out.append(nm)
    return out[:NAMES_IN_MENU]


def menu_names():
    """Race menu names: ANONYMOUS_NAME first, then the records' names (not HIDDEN_NAMES)."""
    hide = {n.casefold() for n in HIDDEN_NAMES} | {ANONYMOUS_NAME.casefold()}
    return [ANONYMOUS_NAME] + [n for n in known_names() if n.casefold() not in hide]


def save_run(frames, name, k, info, laps, steering, runs_dir=None):
    """frames: [t, x, y, z, qw, qx, qy, qz, q0..q11]. Writes the run file + its row in runs.csv."""
    runs_dir = runs_dir or _RUNS_DIR
    os.makedirs(runs_dir, exist_ok=True)
    slug = re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-") or "player"
    fname = f"{datetime.now():%Y%m%d_%H%M%S}_P{k + 1}_{slug}.csv"
    with open(os.path.join(runs_dir, fname), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(_RUN_COLS)
        for f in frames:
            w.writerow([f"{v:.4f}" for v in f])
    index = os.path.join(runs_dir, "runs.csv")
    rows = [_norm(r) for r in _read_csv(index)]
    rows.append({"file": fname, "name": name,
                 "seconds": f"{info['total']:.2f}" if info["total"] is not None else "",
                 "raw_seconds": f"{info['raw']:.2f}" if info["raw"] is not None else "",
                 "penalties": f"{info['pen']:.1f}", "finished": "yes" if info["total"] is not None else "no",
                 "laps": str(laps), "steering": steering, "course": _COURSE,
                 "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
    with open(index, "w", newline="") as fh:                # rewritten: old files get the new columns
        w = csv.DictWriter(fh, fieldnames=_RUN_INDEX_COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return fname


def find_run(kind, name, laps, steering, runs_dir=None):
    """Best finished run of the same course + laps + steering: kind "mine" (this name) or "rival"
    (anyone else). Returns the runs.csv row or None."""
    g = group_of(laps, steering)
    rows = []
    for r in _read_csv(os.path.join(runs_dir or _RUNS_DIR, "runs.csv")):
        r = _norm(r)
        if r.get("finished") != "yes" or _gkey(r) != g:
            continue
        same = (r.get("name") or "").casefold() == str(name).casefold()
        if (kind == "mine") == same:
            try:
                r["_s"] = float(r["seconds"])
                rows.append(r)
            except (KeyError, ValueError):
                continue
    return min(rows, key=lambda r: r["_s"]) if rows else None


def load_frames(row, runs_dir=None):
    try:
        with open(os.path.join(runs_dir or _RUNS_DIR, row["file"]), newline="") as fh:
            frames = [[float(v) for v in r] for r in csv.reader(fh) if r and r[0] != "t"]
    except (OSError, ValueError):
        return None
    return frames or None


def frame_at(frames, t, times):
    if t <= times[0]:
        return frames[0]
    if t >= times[-1]:
        return frames[-1]
    i = bisect.bisect_right(times, t)
    a, b = frames[i - 1], frames[i]
    f = (t - a[0]) / max(1e-6, b[0] - a[0])
    return [u + (v - u) * f for u, v in zip(a, b)]


# ---- Players and races -------------------------------------------------------------
class Player:
    def __init__(self, k, log):
        self.k, self.tag, self.color = k, f"P{k + 1}", PLAYER_COLORS[k]
        self.log = log
        self.name = ANONYMOUS_NAME
        self.laps, self.opp, self.steering = LAP_CHOICES[0], DEFAULT_OPPONENT, DEFAULT_STEERING
        self.link = None                          # websocket of the steering script
        self.link_steering, self.urls = None, {}
        self.proc, self.proc_steering, self.proc_log = None, None, None
        self.lobby_status, self.lobby_error, self.goto = "", "", None
        self.lobbies = 0                          # race menus open
        self.owner, self.owner_n = None, 0        # ONE_CONTROLLER: device that controls this menu
        self.pose = None                          # (pos, quat, monotonic) from the steering script
        self.joints = None
        self.origin = (0.0, 0.0, 0.0)
        self.race = None
        self.ready = False
        self.menu_now = False                     # results over: send the headset back to the race menu
        self.fresh = False                        # name was reset: the menu must not restore the last name
        self.vm_row, self.vm_ni, self.kb = 0, 0, None   # in-VR menu: row, name cursor, letter grid
        self.auto_go = self.vm_lobby = False      # steering change from the in-VR menu: via the flat menu page
        self.reset_run()

    def reset_run(self, laps=1):
        self.progress = new_progress(laps)
        self.raw = self.total = None
        self.pen, self.missed, self.dnf = 0.0, [], False
        self.frames, self.next_rec, self.behind = [], 0.0, False

    def send(self, obj):
        ws = self.link
        if ws is not None and not ws.closed:
            asyncio.ensure_future(ws.send_str(json.dumps(obj)))

    def lane_pose(self):
        if self.pose is None:
            return None
        x, y, z, q = to_lane(self.pose[0], self.pose[1], self.origin)
        return x, y, z, q, yaw_of(q)

    def zero_odometry(self, live):
        if not _TWIN and self.pose is not None:
            self.origin = (self.pose[0][0], self.pose[0][1], yaw_of(self.pose[1]))
            if live:                              # real dogs share one track: P1 left, P2 right
                off = race_world.START_SIDE_OFFSET_M * (1 if self.k == 0 else -1)
                a = self.origin[2]
                self.origin = (self.origin[0] + off * math.sin(a), self.origin[1] - off * math.cos(a), a)

    def ghost_frame(self):
        lp = self.lane_pose()
        if lp is None:
            return None
        x, y, z, q, _ = lp
        return {"x": x, "y": y, "z": z, "quat": q, "q": self.joints, "show": True}


class Race:
    """One race: players (1, or 2 when live), laps, opponent. ready -> countdown -> running -> results."""

    def __init__(self, ref, players, opp, laps):
        self.ref, self.players, self.opp, self.laps = ref, players, opp, laps
        self.state, self.t_go, self.until, self.go_flash = "ready", None, 0.0, 0.0
        self.banner, self.confetti, self.top = {}, {p.k: 0 for p in players}, None
        self.record, self.clip, self.t_results = {}, None, 0.0   # RESULT_RECORD per player, RESULT_CLIPS name
        self.ghost_row = self.ghost_frames = self.ghost_times = self.ghost_s = None
        self.next_ghost = 0.0
        self.wait_since = time.monotonic()          # lone LIVE player: LIVE_WAIT_S counts from here
        self.fallback_note, self.fallback_until = "", 0.0
        for p in players:
            p.race, p.ready = self, False
            p.reset_run(laps)
        self.load_ghost()

    @property
    def live(self):
        return self.opp == "live"

    def note(self, text):
        self.ref.note(f"{'/'.join(p.tag for p in self.players)}: {text}")

    def load_ghost(self):
        self.ghost_row = self.ghost_frames = None
        if self.opp in ("mine", "rival", "computer") and len(self.players) == 1:
            p = self.players[0]
            row, rdir = (None, None) if self.opp == "computer" else (find_run(self.opp, p.name, self.laps, p.steering), None)
            if row is None and self.opp in ("rival", "computer"):
                row, rdir = computer_run(self.laps, p.steering), _COMPUTER_DIR
            frames = load_frames(row, rdir) if row else None
            if frames:
                self.ghost_row, self.ghost_frames = row, frames
                self.ghost_times = [f[0] for f in frames]
                self.ghost_s = ghost_track(frames)
                self.note(f"ghost: {shown_name(row['name'])} {fmt_time(float(row['seconds']))} ({row['file']})")
            else:
                self.note("no matching run: no ghost")

    def ghost_total(self):
        return float(self.ghost_row["seconds"]) if self.ghost_row else None

    def ghost_name(self):
        return ("my best" if self.opp == "mine" else shown_name(self.ghost_row["name"])) if self.ghost_row else "ghost"

    def lock(self, on):
        for p in self.players:
            p.send({"lock": bool(on)})

    def player_ready(self, p):
        if self.state not in ("ready", "results") or p.link is None:
            return
        p.ready = True
        p.send({"lock": True})                    # stays still until GO
        p.send({"recenter": True})                # screen in front of you
        if _TWIN and TELEPORT_ON_READY:
            p.reset_run(self.laps)
            p.send({"twin": [race_world_cmd_topic(), {"cmd": "reset"}]})
        self.note(f"{p.tag} READY")
        if all(q.ready for q in self.players) and (not self.live or len(self.players) == 2):
            self.start_countdown("all players ready")

    def start_countdown(self, why):
        now = time.monotonic()
        self.load_ghost()
        for p in self.players:
            p.ready = False
            p.reset_run(self.laps)
            if _TWIN and TELEPORT_ON_START:
                p.send({"twin": [race_world_cmd_topic(), {"cmd": "reset"}]})
        self.lock(True)
        self.banner, self.state, self.t_go = {}, "countdown", now + COUNTDOWN_S
        self.note(f"countdown ({why})")

    def cancel(self, why):
        for p in self.players:
            p.ready = False
            p.reset_run(self.laps)
            if _TWIN:
                p.send({"twin": [race_world_cmd_topic(), {"cmd": "reset"}]})
        self.lock(True)                           # locked until the next GO
        self.state, self.t_go, self.banner = "ready", None, {}
        self.note(f"race cancelled ({why})")

    def live_left(self, now):
        """Seconds a lone LIVE player still waits for a partner (None = no countdown)."""
        if not (self.live and len(self.players) == 1 and self.state == "ready") or LIVE_WAIT_S is None:
            return None
        return max(0.0, LIVE_WAIT_S - (now - self.wait_since))

    def live_fallback(self, now):
        """Nobody joined LIVE in time: race LIVE_FALLBACK (or SOLO when there is no such run)."""
        p = self.players[0]
        opp = LIVE_FALLBACK if self.ref.avail(p).get(LIVE_FALLBACK) else "solo"
        self.opp = p.opp = opp
        self.load_ghost()
        what = (f"the best run: {shown_name(self.ghost_row['name'])} {fmt_time(float(self.ghost_row['seconds']))}"
                if self.ghost_row else "against the clock")
        self.fallback_note, self.fallback_until = f"No live opponent joined. You're racing {what}.", now + FALLBACK_NOTE_S
        self.note(f"{p.tag}: no live opponent after {LIVE_WAIT_S:g} s -> {OPPONENT_LABELS[opp]}")
        if p.ready:
            self.start_countdown("live wait over")

    def tick(self, now):
        left = self.live_left(now)
        if left is not None and left <= 0:
            self.live_fallback(now)
        if self.state == "countdown" and now >= self.t_go:
            self.state, self.go_flash = "running", now + 1.0
            for p in self.players:
                p.zero_odometry(self.live)
            self.lock(False)
            self.note("GO!")
        if self.state == "running":
            t = now - self.t_go
            for p in self.players:
                self.step_player(p, t)
            done = [p.total is not None or p.dnf for p in self.players]
            if all(done) or (END_AT_FIRST and self.live and any(p.total is not None for p in self.players)):
                self.finish(now)
        if self.state == "results" and now >= self.until:
            self.state, self.banner = "ready", {}
            mine = [p for p in self.players if p.race is self]   # players who already pressed NEW RACE are gone
            for p in mine:                        # next race starts clean (no old DNF / time on screen)
                p.reset_run(self.laps)
            if MENU_AFTER_RUN or RESULT_WAIT == "button":
                for p in mine:
                    self.ref.back_to_menu(p)
        if now >= self.next_ghost:
            self.next_ghost = now + 1.0 / GHOST_HZ
            self.send_ghosts(now)

    def step_player(self, p, t):
        lp = p.lane_pose()
        if lp is None or p.total is not None or p.dnf or p.pose[2] < self.t_go:
            return                                # no pose yet, done, or a pose from before GO (teleport)
        x, y, z, q, yaw = lp
        update_progress(p.progress, x, y)
        s = p.progress["s"]
        if t >= p.next_rec:
            p.next_rec = t + 1.0 / RECORD_HZ
            p.frames.append([t, x, y, z, *q, *(p.joints or [0.0, 0.9, -1.8] * 4)])
        if not crossed_finish(s, self.laps):
            p.behind = True
        elif p.behind:
            p.raw = t
            p.pen, p.missed = penalties(p.progress)
            p.total = t + p.pen
            self.note(f"{p.tag} FINISH {fmt_time(p.total)}" + (f" (+{p.pen:.0f} s: missed {', '.join(p.missed)})"
                                                                if p.missed else ""))
            return
        if t > TIMEOUT_PER_LAP_S * self.laps:
            p.dnf = True
            self.note(f"{p.tag} DNF (time out)")

    def finish(self, now):
        best = None                                # RESULT_RECORD: best time of this group before the run
        if RESULT_RECORD:
            for row in load_ranking():
                if _gkey(row) == (_COURSE, str(self.laps), self.players[0].steering):
                    best = row["seconds"] if best is None else min(best, row["seconds"])
        res = [{"name": p.name, "total": p.total} for p in self.players]
        if self.ghost_row is not None:
            res.append({"name": self.ghost_name(), "total": self.ghost_total()})
        win, margin, tie = decide(res)
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for i, p in enumerate(self.players):
            if len(res) == 1:
                result, big = ("solo", "FINISHED") if p.total is not None else ("dnf", LOST_LABEL)
                small = fmt_time(p.total) if p.total is not None else "no finish in time"
            elif tie:
                result, big, small = "tie", "TIE!", f"both {fmt_time(p.total)}"
            elif win == i:
                result, big, small = "win", "YOU WIN!", (f"by {margin:.2f} s" if margin else "")
            else:
                result = "dnf" if p.total is None and p.dnf else "lose"   # END_AT_FIRST: stopped = lose
                big = LOST_LABEL if p.total is None and p.dnf else "YOU LOSE"
                small = (f"{res[win]['name']} wins" + (f" by {margin:.2f} s" if margin and p.total is not None else "")
                         if win is not None else "")
            self.banner[p.k] = (big, small)
            if RESULT_RECORD and p.total is not None and p.steering == self.players[0].steering:
                self.record[p.k] = ((best is None or p.total < best - 1e-6)     # only the fastest of this race
                                    and p.total <= min(q.total for q in self.players if q.total is not None) + 1e-6)
            if CONFETTI and result in ("win", "solo", "tie"):
                self.confetti[p.k] += 1
            opp = ("live: " + self.players[1 - i].name if self.live and len(self.players) == 2 else
                   f"{OPPONENT_LABELS[self.opp].lower()}: {shown_name(self.ghost_row['name'])}" if self.ghost_row else "-")
            if p.total is not None:
                rank, self.top = save_ranking({"name": p.name, "seconds": round(p.total, 2),
                                               "penalties": f"{p.pen:.0f}", "laps": self.laps,
                                               "steering": p.steering, "opponent": opp, "result": result,
                                               "course": _COURSE, "date_time": stamp})
                self.note(f"{p.tag} {p.name}: {fmt_time(p.total)} ({result}, rank {rank})")
            if p.frames:
                fname = save_run(p.frames, p.name, p.k, {"total": p.total, "raw": p.raw, "pen": p.pen},
                                 self.laps, p.steering)
                self.note(f"run saved: {fname}")
        if self.live and len(self.players) == 2:   # RESULT_CLIPS: which pre-rendered clip the projector plays
            self.clip = None if (tie or win is None) else f"p{self.players[win].k + 1}_wins"
        else:
            p = self.players[0]
            ok = p.total is not None and (len(res) == 1 or (not tie and win == 0))
            self.clip = f"p{p.k + 1}_solo_{'win' if ok else 'lose'}"
        wait = (RESULT_SHOW_S if RESULT_WAIT != "button" else
                RESULT_TIMEOUT_S if RESULT_TIMEOUT_S is not None else float("inf"))
        self.state, self.until, self.t_results = "results", now + wait, now
        self.lock(True)                           # finished: the dog stays still

    def ghost_pose(self, now):
        """The replay ghost's pose now (spectator view) or None."""
        if self.live or self.ghost_frames is None or self.state not in ("countdown", "running", "results"):
            return None
        t = now - self.t_go if self.state == "running" else (
            self.ghost_times[-1] if self.state == "results" else 0.0)
        f = frame_at(self.ghost_frames, t, self.ghost_times)
        qn = math.sqrt(sum(v * v for v in f[4:8])) or 1.0
        return {"x": f[1], "y": f[2], "z": f[3], "quat": [v / qn for v in f[4:8]], "q": f[8:20]}

    def send_ghosts(self, now):
        if not _TWIN:
            return
        topic = race_world_ghost_topic()
        if self.live:
            if len(self.players) == 2:
                for p, o in ((self.players[0], self.players[1]), (self.players[1], self.players[0])):
                    f = o.ghost_frame()
                    if f is not None:
                        p.send({"twin": [topic, f]})
            return
        p = self.players[0]
        if self.ghost_frames is None:
            if now - getattr(self, "_hidden_t", 0.0) > 1.0:     # no ghost: keep it hidden
                self._hidden_t = now
                p.send({"twin": [topic, {"x": 0, "y": 0, "z": 0.27, "quat": [1, 0, 0, 0], "show": False}]})
            return
        t = now - self.t_go if self.state == "running" else (
            self.ghost_times[-1] if self.state == "results" else 0.0)
        f = frame_at(self.ghost_frames, t, self.ghost_times)
        qn = math.sqrt(sum(v * v for v in f[4:8])) or 1.0
        p.send({"twin": [topic, {"x": f[1], "y": f[2], "z": f[3], "quat": [v / qn for v in f[4:8]],
                                 "q": f[8:20], "show": True}]})

    def view_for(self, p, now):
        t = (now - self.t_go) if self.state == "running" else None
        me_t = p.raw if p.raw is not None else (t if t is not None and not p.dnf else None)
        racing = self.state in ("running", "results") or p.raw is not None
        st = station_status(p.progress) if (CHECKPOINTS and racing) else {}
        s_me = p.progress["s"] if racing else None
        rb = READY_BUTTONS.get(p.steering, ("trigger",))
        v = {"state": self.state, "name": p.name, "color": p.color, "tag": p.tag, "t": me_t, "total": p.total,
             "pen": p.pen if p.total is not None else (live_penalty(p.progress) if CHECKPOINTS and racing else 0),
             "frac": 1.0 if (p.total is not None and not p.dnf) else frac_of(s_me, self.laps), "lap": [lap_of(s_me or 0.0, self.laps) + 1, self.laps],
             "cps": [[s.upper(), st.get(s)] for s in _STATIONS] if CHECKPOINTS else [],
             "count": max(0, math.ceil(self.t_go - now)) if self.state == "countdown" else None,
             "go": now < self.go_flash, "ready": p.ready, "dnf": p.dnf, "again": RESULT_WAIT != "button",
             "new_race": RESULT_WAIT == "button", "btn_ok": now >= self.t_results + RESULT_BUTTON_DELAY_S,
             "record": bool(self.record.get(p.k)),
             "msg": self.ref.msg if now < self.ref.msg_until else "", "confetti": self.confetti.get(p.k, 0),
             "confetti_s": CONFETTI_S, "banner": self.banner.get(p.k),
             "top": (self.top or top_rows(self.laps, p.steering)) if self.state == "results" else None,
             "group": group_text(self.laps, p.steering), "ready_buttons": list(rb),
             "hold_text": READY_TEXT.get(rb[0], "HOLD TO GET READY"), "hold_s": START_HOLD_S,
             "lobby": {"http": LOBBY_PORTS[p.k] if _USB else None, "https": LOBBY_WIFI_PORTS[p.k] if _WIFI else None},
             "opp": None, "hint": "", "vr_menu": VR_MENU, "anon_name": f"Player {p.k + 1}",
             "quit_s": QUIT_HOLD_S, "quit_text": QUIT_TEXT_JA if MENU_LANG == "ja" else QUIT_TEXT,
             "quit_text2": QUIT_TEXT_JA if MENU_LANG == "both" else None}
        v["anon_banner"] = self.ref.show_banner(self, p)            # projector mirror (?anon=1): no names
        v["anon_top"] = ([[rk, board_name(nm), tm, mine] for rk, nm, tm, mine in v["top"]] if v["top"] else None)
        left = self.live_left(now)
        if self.live and len(self.players) < 2:
            v["hint"] = (f"Waiting for a live opponent: {math.ceil(left)} s, then you race {_FALLBACK_TEXT.get(LIVE_FALLBACK, LIVE_FALLBACK)}"
                         if left is not None else "waiting for the other player to choose LIVE")
        elif now < self.fallback_until:
            v["hint"] = self.fallback_note
        elif self.live and p.ready:
            v["hint"] = "waiting for the other player"
        if self.live and len(self.players) == 2:
            o = self.players[1] if p is self.players[0] else self.players[0]
            v["opp"] = {"name": o.name, "color": o.color, "frac": frac_of(o.progress["s"] if racing else None, self.laps),
                        "total": o.total, "dnf": o.dnf, "anon": f"Player {o.k + 1}"}
        elif self.ghost_row is not None:
            gt = self.ghost_total()
            tt = t if t is not None else (self.ghost_times[-1] if self.state == "results" else 0.0)
            i = max(0, min(len(self.ghost_s) - 1, bisect.bisect_right(self.ghost_times, tt) - 1))
            done = t is not None and t >= float(self.ghost_row.get("raw_seconds") or gt)
            v["opp"] = {"name": self.ghost_name(), "anon": anon_ghost(self.ghost_row), "color": PLAYER_COLORS[1 - p.k],
                        "frac": frac_of(self.ghost_s[i] if racing else None, self.laps),
                        "total": gt if (done or self.state == "results") else None, "dnf": False}
        return v


def race_world_ghost_topic():
    return getattr(race_world, "GHOST_TOPIC", "rt/twin/ghost")


def log_tail(path, n=1):
    """Last meaningful line(s) of a steering log (skips macOS objc warnings and blank lines)."""
    try:
        with open(path, errors="replace") as f:
            lines = [ln.strip() for ln in f if ln.strip() and not ln.startswith("objc[")]
    except OSError:
        return ""
    return " | ".join(lines[-n:])[:160]


_NO_TWIN_HINT = "real-dog mode: for the digital twin quit (q) and start with run_with_twin.sh / run_with_twin.bat"


def race_world_cmd_topic():
    return "rt/twin/cmd"


class Referee:
    """All players, their steering scripts and their races."""

    def __init__(self, log, mode):
        self.log, self.mode = log, mode
        self.players = [Player(k, log) for k in range(N_PLAYERS)]
        self.msg, self.msg_until = "", 0.0
        self.quit = False
        self.next_view = 0.0
        self.spectator_on, self.views_on, self.spec_proc = False, PLAYER_VIEWS_ON, None
        self.best_seen, self.record_fx = None, None             # NEW_RECORD_FX: best time per group, last record
        try:                                                    # JOIN_REMEMBER: saved choices with another number are ignored
            with open(os.path.join(_HERE, JOIN_EPOCH_FILE), encoding="utf-8") as f:
                self.join_epoch = int(f.read().strip() or 0)
        except (OSError, ValueError):
            self.join_epoch = 0

    def note(self, text):
        self.msg, self.msg_until = text, time.monotonic() + 4.0
        self.log.writerow([datetime.now().isoformat(timespec="milliseconds"), text])
        print(f"[race] {text}")

    # -- race menu --
    def avail(self, p):
        other = self.players[1 - p.k] if N_PLAYERS > 1 else None
        return {"solo": True,
                "mine": find_run("mine", p.name, p.laps, p.steering) is not None,
                "rival": (find_run("rival", p.name, p.laps, p.steering) or computer_run(p.laps, p.steering)) is not None,
                "computer": computer_run(p.laps, p.steering) is not None,
                "live": other is not None and (other.lobbies > 0 or other.link is not None)}

    def lobby_state(self, p):
        av = self.avail(p)
        if not av.get(p.opp):
            p.opp = "solo"
        other = self.players[1 - p.k] if N_PLAYERS > 1 else None
        live_laps = self.players[0].laps if (p.opp == "live" and p.k == 1) else None
        best = {kd: find_run(kd, p.name, p.laps, p.steering) for kd in ("mine", "rival")}
        best["computer"] = computer_run(p.laps, p.steering)
        best["rival"] = best["rival"] or best["computer"]
        return {"tag": p.tag, "color": p.color, "name": p.name, "names": menu_names(), "laps": p.laps,
                "lap_choices": list(LAP_CHOICES), "opp": p.opp, "opp_labels": OPPONENT_LABELS, "avail": av,
                "best": {kd: (f"{r['name']} {fmt_time(float(r['seconds']))}" if r else "") for kd, r in best.items()},
                "steering": p.steering, "steering_labels": {k: STEERING_LABELS[k] for k in STEERING_SCRIPTS},
                "status": p.lobby_status, "error": p.lobby_error, "goto": p.goto, "live_laps": live_laps,
                "other": other.name if other else None, "max_chars": NAME_MAX_CHARS, "fresh": p.fresh,
                "reserved": COMPUTER_NAME, "auto_go": p.auto_go}

    def lobby_set(self, p, d):
        if "name" in d:
            nm = clean_name(d["name"], p.name)
            if nm.casefold() in {n.casefold() for n in HIDDEN_NAMES}:
                nm = ANONYMOUS_NAME                   # an old default name remembered by a headset
            if reserved(nm):
                p.lobby_error = f'"{COMPUTER_NAME}" is the simulated player: please choose another name'
                return
            p.name, p.fresh = nm, False
        if d.get("laps") in LAP_CHOICES:
            p.laps = d["laps"]
        if d.get("opp") in OPPONENT_LABELS:
            p.opp = d["opp"]
        if d.get("steering") in STEERING_SCRIPTS:
            p.steering = d["steering"]
        p.lobby_error, p.goto = "", None

    async def ready_up(self, p):
        """Race menu 'READY UP': steering script running -> race joined -> headset page opens."""
        p.auto_go = p.vm_lobby = False
        if p.opp == "live" and p.k == 1:
            p.laps = self.players[0].laps
        if not self.avail(p).get(p.opp):
            p.lobby_error = f"{OPPONENT_LABELS[p.opp]} is not available"
            return
        self.leave_race(p)
        p.lobby_error, p.goto = "", None
        if p.proc is None or p.proc.poll() is not None or p.proc_steering != p.steering:
            self.stop_steering(p)
            p.lobby_status = f"starting {STEERING_LABELS[p.steering]}..."
            try:
                self.start_steering(p)
            except (OSError, ValueError) as e:
                p.lobby_status, p.lobby_error = "", f"could not start {p.steering}: {e}"
                return
        deadline = time.monotonic() + STEER_START_TIMEOUT_S
        while p.link is None or p.link_steering != p.steering:
            if p.proc is not None and p.proc.poll() is not None:
                why = log_tail(p.proc_log)
                p.lobby_status = ""
                p.lobby_error = (f"{STEERING_LABELS[p.steering]} stopped" + (f": {why}" if why else "") +
                                 (f" ({_NO_TWIN_HINT})" if not _TWIN else f" (log {p.proc_log})"))
                self.note(f"{p.tag}: {p.lobby_error}")
                return
            if time.monotonic() > deadline:
                p.lobby_status = ""
                p.lobby_error = (f"{STEERING_LABELS[p.steering]} did not connect (log {p.proc_log})" +
                                 (f" ({_NO_TWIN_HINT})" if not _TWIN else ""))
                self.note(f"{p.tag}: {p.lobby_error}")
                return
            await asyncio.sleep(0.2)
        p.menu_now = False
        self.join_race(p)
        p.lobby_status, p.goto = "", dict(p.urls)

    def join_race(self, p):
        other = self.players[1 - p.k] if N_PLAYERS > 1 else None
        if p.opp == "live" and other is not None and other.race is not None and other.race.live \
                and len(other.race.players) == 1 and other.race.state in ("ready", "results"):
            Race(self, sorted([other, p], key=lambda q: q.k), "live", self.players[0].laps)
        else:
            Race(self, [p], p.opp, p.laps)
        p.send({"lock": True})                    # locked until GO (READY = hold both ready buttons)
        self.note(f"{p.tag} {p.name}: {OPPONENT_LABELS[p.opp]}, {group_text(p.race.laps, p.steering)}")

    def leave_race(self, p):
        r = p.race
        if r is None:
            return
        if r.state == "results" and RESULT_WAIT == "button":   # results: only this headset goes, the other keeps its results
            self.back_to_menu(p)
            return
        if r.state in ("countdown", "running"):
            r.cancel(f"{p.tag} left")
        rest = [q for q in r.players if q is not p]
        p.race = None
        p.send({"lock": True})                    # not in a race: the dog stays still
        for q in rest:
            Race(self, [q], "live", r.laps)       # the other player waits for a new live partner

    def quit_to_menu(self, p):
        """Headset QUIT (hold left X) or /show Cancel: this player straight back to the race menu."""
        r = p.race
        if r is None:
            return
        if r.state in ("countdown", "running"):
            r.cancel(f"{p.tag} quit")
        rest = [q for q in r.players if q is not p]
        self.back_to_menu(p)
        if r.state != "results":
            for q in rest:                        # the other player waits for a new live partner
                if q.race is r:
                    Race(self, [q], "live", r.laps)

    def cancel_all(self, why):
        """/show Cancel + Mac key r: stop every race, BOTH players back to the race menu."""
        for r in self.races():
            r.cancel(why)
            for p in list(r.players):
                if p.race is r:
                    self.back_to_menu(p)

    def back_to_menu(self, p):
        """Run over (MENU_AFTER_RUN): the headset page returns to the race menu, the next player can go."""
        p.race, p.ready, p.menu_now = None, False, not VR_MENU
        p.vm_row, p.vm_ni, p.kb = 0, 0, None
        p.send({"lock": True})
        if NAME_RESET_AFTER_RUN:
            p.name, p.fresh = ANONYMOUS_NAME, True
        self.note(f"{p.tag}: back to the race menu")

    # -- in-VR race menu (VR_MENU): the steering page draws it, sticks + trigger send "nav" --
    def vm_names(self, p):
        names = menu_names()
        if p.name not in names:
            names.insert(1, p.name)
        return names + [_VM_NEW]

    def vm_opts(self, p, row):
        if row == "laps":
            return list(LAP_CHOICES)
        if row == "opp":
            av = self.avail(p)
            return [k for k in OPPONENT_LABELS if av.get(k)]
        return list(STEERING_SCRIPTS)

    def vm_nav(self, p, d):
        if p.race is not None or p.lobby_status:
            return
        if p.kb is not None:
            return self.kb_nav(p, d)
        row = _VM_ROWS[p.vm_row]
        if d in ("up", "down"):
            p.vm_row = (p.vm_row + (1 if d == "down" else -1)) % len(_VM_ROWS)
            p.lobby_error = ""
            if row == "name" and self.vm_names(p)[p.vm_ni % len(self.vm_names(p))] == _VM_NEW:
                p.vm_ni = self.vm_names(p).index(p.name)          # left on "+ NEW NAME": back to the name
        elif d in ("left", "right") and row == "name":
            names = self.vm_names(p)
            p.vm_ni = (names.index(p.name) if p.vm_ni >= len(names) or names[p.vm_ni] != _VM_NEW else p.vm_ni)
            p.vm_ni = (p.vm_ni + (1 if d == "right" else -1)) % len(names)
            if names[p.vm_ni] != _VM_NEW:
                self.lobby_set(p, {"name": names[p.vm_ni]})
        elif d in ("left", "right") and row != "go":
            if row == "laps" and p.opp == "live" and p.k == 1:
                return
            opts = self.vm_opts(p, row)
            cur = {"laps": p.laps, "opp": p.opp, "steering": p.steering}[row]
            i = (opts.index(cur) if cur in opts else -1) + (1 if d == "right" else -1)
            self.lobby_set(p, {row: opts[i % len(opts)]})
        elif d == "select" and row == "name" and self.vm_names(p)[p.vm_ni % len(self.vm_names(p))] == _VM_NEW:
            p.kb = {"text": "", "i": 0, "upper": True}
        elif d == "select" and row == "go":
            asyncio.ensure_future(self.vm_go(p))

    def kb_nav(self, p, d):
        kb = p.kb
        if d in ("left", "right"):
            kb["i"] = (kb["i"] + (1 if d == "right" else -1)) % len(_KB)
        elif d in ("up", "down"):
            kb["i"] = max(0, min(len(_KB) - 1, kb["i"] + (_KB_COLS if d == "down" else -_KB_COLS)))
        elif d == "select":
            k = _KB[kb["i"]]
            if k == "OK":
                nm = clean_name(kb["text"], "")
                if not nm:
                    p.lobby_error = "type a name first (or CANCEL)"
                    return
                if reserved(nm):
                    p.lobby_error = f'"{COMPUTER_NAME}" is the simulated player: please choose another name'
                    return
                self.lobby_set(p, {"name": nm})
                p.kb, p.vm_ni = None, self.vm_names(p).index(p.name)
            elif k == "CANCEL":
                p.kb, p.lobby_error = None, ""
                p.vm_ni = self.vm_names(p).index(p.name)
            elif k == "DEL":
                kb["text"] = kb["text"][:-1]
            elif k == "aA":
                kb["upper"] = not kb["upper"]
            elif len(kb["text"]) < NAME_MAX_CHARS:
                ch = " " if k == "SPACE" else (k if kb["upper"] else k.lower())
                kb["text"] += ch
                kb["upper"] = ch == " "                   # capital after a space, small letters otherwise

    async def vm_go(self, p):
        """In-VR READY UP: same steering = join the race on this page; other steering = its own page."""
        if p.opp == "live" and p.k == 1:
            p.laps = self.players[0].laps
        if not self.avail(p).get(p.opp):
            p.lobby_error = f"{OPPONENT_LABELS[p.opp]} is not available"
            return
        p.lobby_error = ""
        if p.link is not None and p.link_steering == p.steering and p.proc_steering == p.steering:
            self.join_race(p)
            return
        p.auto_go = p.vm_lobby = True             # the flat menu page presses READY UP itself, then opens the page

    def vm_view(self, p):
        names = self.vm_names(p)
        cur_name = names[p.vm_ni] if p.vm_ni < len(names) and names[p.vm_ni] == _VM_NEW else p.name
        av = self.avail(p)
        best = {"mine": find_run("mine", p.name, p.laps, p.steering), "rival": find_run("rival", p.name, p.laps, p.steering)}
        best["computer"] = computer_run(p.laps, p.steering)
        best["rival"] = best["rival"] or best["computer"]
        opp_sub = (f"{best[p.opp]['name']} {fmt_time(float(best[p.opp]['seconds']))}" if best.get(p.opp) else
                   (self.players[1 - p.k].name if p.opp == "live" and N_PLAYERS > 1 else ""))
        rows = [{"label": MENU_JA["NAME"] if MENU_LANG == "ja" else "NAME", "label2": MENU_JA["NAME"] if MENU_LANG == "both" else "", "value": cur_name, "lr": True,
                 "anon": cur_name if cur_name in (ANONYMOUS_NAME, _VM_NEW) else "(name hidden)"},
                {"label": MENU_JA["LAPS"] if MENU_LANG == "ja" else "LAPS", "label2": MENU_JA["LAPS"] if MENU_LANG == "both" else "", "value": str(self.players[0].laps if (p.opp == "live" and p.k == 1) else p.laps),
                 "lr": not (p.opp == "live" and p.k == 1)},
                {"label": MENU_JA["OPPONENT"] if MENU_LANG == "ja" else "OPPONENT", "label2": MENU_JA["OPPONENT"] if MENU_LANG == "both" else "", "value": OPPONENT_LABELS.get(p.opp, p.opp), "sub": opp_sub,
                 "anon_sub": (opp_sub if (not opp_sub or best.get(p.opp) and reserved(best[p.opp]["name"])) else
                              opp_sub.split()[-1] if best.get(p.opp) else ""),
                 "lr": sum(1 for k in OPPONENT_LABELS if av.get(k)) > 1},
                {"label": MENU_JA["STEERING"] if MENU_LANG == "ja" else "STEERING", "label2": MENU_JA["STEERING"] if MENU_LANG == "both" else "", "value": STEERING_LABELS[p.steering],
                 "sub": "" if p.steering == p.link_steering else "opens its own page (press Enter VR once)", "lr": True},
                {"label": "", "value": "READY UP", "go_text": mlab("READY UP"), "lr": False}]
        kb = None if p.kb is None else {"keys": _KB, "cols": _KB_COLS, "i": p.kb["i"], "text": p.kb["text"],
                                        "upper": p.kb["upper"]}
        return {"vmenu": True, "tag": p.tag, "color": p.color, "name": p.name, "rows": rows, "row": p.vm_row,
                "kb": kb, "error": p.lobby_error, "status": p.lobby_status, "auto_lobby": p.vm_lobby,
                "repeat_s": MENU_REPEAT_S,
                "lobby": {"http": LOBBY_PORTS[p.k] if _USB else None, "https": LOBBY_WIFI_PORTS[p.k] if _WIFI else None}}

    # -- steering scripts --
    def start_steering(self, p):
        script = _path(STEERING_SCRIPTS[p.steering])
        if not os.path.exists(script):
            raise ValueError(f"{script} not found (STEERING_SCRIPTS)")
        ovr = {"SERVER_PORT": STEER_PORTS[p.k][0], "WIFI_PORT": STEER_PORTS[p.k][1], "DEFAULT_MODE": self.mode,
               "QUEST_LINK": QUEST_LINK}          # same links as the race menu (head tilt >= 1.2.7 knows "both")
        if _TWIN:
            ovr.update(_STEER_OVR)
            ovr["ROBOT_IP"] = f"127.0.0.1:{TWIN_PORTS[p.k]}"
        else:
            ovr.update(STEERING_OVERRIDES)
            if DOG_IPS[p.k]:
                ovr["ROBOT_IP"] = DOG_IPS[p.k]
            if DOG_SERIALS[p.k]:
                ovr["SERIAL_NUMBER"] = DOG_SERIALS[p.k]
        env = dict(os.environ, GO2_RACE=f"127.0.0.1:{LINK_PORT}", GO2_RACE_PLAYER=str(p.k),
                   GO2_RACE_STEERING=p.steering, GO2_RACE_DIR=_HERE, GO2_RACE_APPROVED="1",
                   GO2_RACE_OVERRIDES=json.dumps(ovr))
        os.makedirs(_LOG_DIR, exist_ok=True)
        p.proc_log = os.path.join(_LOG_DIR, f"steer_{p.tag}_{p.steering}_{datetime.now():%Y%m%d_%H%M%S}.log")
        logf = open(p.proc_log, "w")
        p.proc = subprocess.Popen([STEERING_PYTHON or sys.executable, "-u", script], cwd=os.path.dirname(script),
                                  env=env, stdin=subprocess.DEVNULL, stdout=logf, stderr=subprocess.STDOUT,
                                  creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if _WIN else 0)
        p.proc_steering = p.steering
        self.note(f"{p.tag}: started {p.steering} (log {p.proc_log})")

    def stop_steering(self, p):
        if p.proc is not None and p.proc.poll() is None:
            p.proc.send_signal(signal.CTRL_BREAK_EVENT if _WIN else signal.SIGINT)   # stops the dog, quits cleanly
            try:
                p.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                p.proc.kill()
            self.note(f"{p.tag}: stopped {p.proc_steering}")
        p.proc = p.proc_steering = None

    # -- steering-script connection --
    def link_hello(self, p, ws, steering, urls):
        p.link, p.link_steering, p.urls = ws, steering, urls
        p.send({"lock": p.race is None or p.race.state != "running"})
        self.note(f"{p.tag}: {steering} connected")

    def link_msg(self, p, d):
        if "pose" in d:
            q = d["pose"]
            try:
                p.pose = ([float(v) for v in q["p"][:3]], [float(v) for v in q["q"][:4]], time.monotonic())
                if q.get("j"):
                    p.joints = [float(v) for v in q["j"][:12]]
            except (KeyError, TypeError, ValueError):
                pass
        if "page" in d and isinstance(d["page"], dict) and VR_MENU and p.race is None \
                and d["page"].get("nav") in ("up", "down", "left", "right", "select"):
            self.vm_nav(p, d["page"]["nav"])
        if "page" in d and isinstance(d["page"], dict) and p.race is not None:
            if d["page"].get("ready"):
                p.race.player_ready(p)
            if d["page"].get("new_race") and p.race.state == "results":
                self.back_to_menu(p)
            if d["page"].get("quit") and QUIT_HOLD_S:
                self.quit_to_menu(p)
            elif d["page"].get("menu"):
                self.leave_race(p)
                p.vm_row, p.kb = 0, None

    def link_bye(self, p, ws):
        if p.link is ws:
            p.link = p.link_steering = None
            self.leave_race(p)
            self.note(f"{p.tag}: steering disconnected")

    # -- desk / terminal --
    # -- projector page (/show) --
    def spectator_set(self, on):
        """Start / stop the bird's-eye spectator renderer (race_spectator.py, own process)."""
        self.spectator_on = bool(on)
        alive = self.spec_proc is not None and self.spec_proc.poll() is None
        if on and not alive:
            script = os.path.join(_HERE, "race_spectator.py")
            os.makedirs(_LOG_DIR, exist_ok=True)
            logf = open(os.path.join(_LOG_DIR, f"spectator_{datetime.now():%Y%m%d_%H%M%S}.log"), "w")
            env = dict(os.environ)
            env.pop("PYTHONPATH", None)                # the spectator needs the real MuJoCo, not the shim
            self.spec_proc = subprocess.Popen(
                [sys.executable, "-u", script, "--port", str(SPECTATOR_PORT), "--link", f"127.0.0.1:{LINK_PORT}",
                 "--fps", str(SPECTATOR_FPS), "--size", f"{SPECTATOR_SIZE[0]},{SPECTATOR_SIZE[1]}"],
                cwd=_HERE, env=env, stdin=subprocess.DEVNULL, stdout=logf, stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if _WIN else 0)
            self.note(f"spectator view started (log {logf.name})")
        elif not on and alive:
            self.spec_proc.terminate()
            self.spec_proc = None
            self.note("spectator view stopped")

    def spectator_poses(self, now):
        """Both players' poses + the replay ghost for the spectator view."""
        ps, ghost = [], None
        for p in self.players:
            r = p.race
            show = r is not None and (r.state in ("countdown", "running", "results") or p.ready)
            ps.append(p.ghost_frame() if show else None)
            if r is not None and ghost is None:
                ghost = r.ghost_pose(now)
        return {"p": ps, "ghost": ghost}

    def show_banner(self, r, p):
        """Result banner for the projector: "Player 1 wins" style, names replaced unless SHOW_NAMES."""
        b = r.banner.get(p.k) if r else None
        if not b:
            return None
        big, small = b
        label = f"Player {p.k + 1}"
        big = {"YOU WIN!": f"{label} WINS!", "YOU LOSE": label, "FINISHED": f"{label} FINISHED",
               LOST_LABEL: f"{label}: {LOST_LABEL}", "TIE!": "TIE!"}.get(big, big)
        if not SHOW_NAMES and r.live and len(r.players) == 2 and " wins" in small:
            o = r.players[1] if p is r.players[0] else r.players[0]
            small = f"Player {o.k + 1} wins" + small.split(" wins", 1)[1]
        elif not SHOW_NAMES:
            for q in r.players:
                if q.name and not reserved(q.name):
                    small = small.replace(q.name, f"Player {q.k + 1}")
            if r.ghost_row is not None and not reserved(r.ghost_row["name"]):
                small = small.replace(r.ghost_name(), "the best run")
        return [big, small]

    def check_record(self, now):
        """NEW_RECORD_FX: a group's best time got better (or a first run) since the last look."""
        best = {}
        for row in load_ranking():
            g = _gkey(row)
            if g[0] == _COURSE and (g not in best or row["seconds"] < best[g]["seconds"]):
                best[g] = row
        if self.best_seen is not None and NEW_RECORD_FX:
            for g, row in best.items():
                old = self.best_seen.get(g)
                if old is None or row["seconds"] < old - 1e-6:
                    tag = next((p.tag for p in self.players if p.total is not None and
                                min(abs(p.total - row["seconds"]), abs(p.total + p.pen - row["seconds"])) < 0.05), "")
                    n = (self.record_fx or {}).get("id", 0) + 1
                    self.record_fx = {"id": n, "until": now + NEW_RECORD_S, "time": fmt_time(row["seconds"]),
                                      "steering": g[2], "laps": int(g[1]),
                                      "player": f"Player {int(tag[1:])}" if tag[1:].isdigit() else ""}
        self.best_seen = {g: row["seconds"] for g, row in best.items()}

    def show(self, now):
        """State of the projector page (no names unless SHOW_NAMES)."""
        ps, mode, group = [], "attract", None
        for p in self.players:
            r = p.race
            st = r.state if r else ("menu" if (p.lobbies or p.link) else "off")
            if r and r.state in ("countdown", "running"):
                mode = "race"
            elif r and r.state == "results" and mode != "race":
                mode = "results"
            laps = r.laps if r else p.laps
            if r and group is None:
                group = (laps, p.steering)
            racing = r is not None and r.state in ("running", "results")
            v = r.view_for(p, now) if r else {}
            opp = v.get("opp") or {}
            mirror = (f"http://localhost:{p.urls['http']}/?mirror=1&anon=1" if p.urls.get("http") else
                      f"https://localhost:{p.urls['https']}/?mirror=1&anon=1" if p.urls.get("https") else None)
            ps.append({"label": f"Player {p.k + 1}", "side": PLAYER_SIDES[p.k], "color": p.color, "state": st,
                       "connected": bool(p.link or p.lobbies), "ready": p.ready,
                       "steering": STEERING_LABELS.get(p.steering, p.steering),
                       "opp": OPPONENT_LABELS.get(r.opp if r else p.opp, ""), "laps": laps,
                       "t": v.get("t"), "total": p.total, "pen": v.get("pen", 0), "dnf": p.dnf,
                       "frac": v.get("frac") if racing else None, "lap": v.get("lap"),
                       "count": v.get("count"), "go": v.get("go", False),
                       "banner": self.show_banner(r, p), "record": bool(r and r.state == "results" and r.record.get(p.k)),
                       "ghost": ({"label": opp.get("anon", "ghost") if not SHOW_NAMES else opp.get("name"),
                                  "frac": opp.get("frac"), "total": opp.get("total")}
                                 if opp and not (r and r.live) else None),
                       "mirror": mirror if (p.link and self.views_on) else None})
        laps, steering = group or (self.players[0].laps, self.players[0].steering)
        boards = [{"steering": s_, "laps": int(laps),
                   "rows": [[rk, board_name(nm), tm] for rk, nm, tm, _m in top_rows(laps, s_)[:BOARD_TOP_N]]}
                  for s_ in STEERING_SCRIPTS]
        self.check_record(now)
        urls = ([] if SHOW_JOIN == "off" else
                [{"label": show_text()["scan"], "url": None, "qr": "/qr.svg?k=-1", "color": None}]   # no colour: for both players
                if SHOW_JOIN == "one" else
                [{"label": f"Player {p.k + 1}", "url": join_url(p.k) if SHOW_JOIN == "both" else None,
                  "qr": f"/qr.svg?k={p.k}", "color": p.color} for p in self.players])
        spec_alive = self.spec_proc is not None and self.spec_proc.poll() is None
        fx = self.record_fx if (self.record_fx and now < self.record_fx["until"]) else None
        clip = next((r.clip for r in self.races() if r.state == "results" and r.clip), None) if RESULT_CLIPS else None
        clip = clip if clip and os.path.exists(os.path.join(_path(CLIP_DIR), clip + ".mp4")) else None
        return {"mode": mode, "players": ps, "boards": boards, "group_steering": steering, "urls": urls,
                "record": ({k: v for k, v in fx.items() if k != "until"} if fx else None),
                "course": _COURSE, "spectator": {"on": self.spectator_on, "alive": spec_alive, "port": SPECTATOR_PORT},
                "views": self.views_on, "stack_vw": VIEWS_STACK_VW, "video": "/attract.mp4", "twin": _TWIN,
                "clip": f"/results/{clip}.mp4" if clip else None, "clip_loop_s": _CLIP_LOOP_S,
                "msg": self.msg if (now < self.msg_until and SHOW_NAMES) else ""}

    def races(self):
        out = []
        for p in self.players:
            if p.race is not None and p.race not in out:
                out.append(p.race)
        return out

    def key(self, ch):
        if ch in (ESTOP_KEY, RESET_KEY):
            for p in self.players:
                p.send({"key": ch})
            self.note("DAMPING all dogs" if ch == ESTOP_KEY else "Reset / Stand up all dogs")
        elif ch == "g":
            for r in self.races():
                if r.state in ("ready", "results") and (not r.live or len(r.players) == 2):
                    r.start_countdown("Mac key g")
        elif ch == "r":
            self.cancel_all("Cancel / Mac key r")
        elif ch == FORGET_KEY:
            self.forget_headsets()
        elif ch in ("q", "\x1b"):
            self.quit = True

    def forget_headsets(self):
        """FORGET_KEY: every headset's saved Player 1/2 choice stops counting; the next scan shows the buttons."""
        self.join_epoch += 1
        path = os.path.join(_HERE, JOIN_EPOCH_FILE)
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(str(self.join_epoch))
        except OSError as e:
            print(f"[race] could not save {JOIN_EPOCH_FILE}: {e}")
        self.note("Headsets forgotten: the next scan shows Player 1 / Player 2")

    def set_name(self, k, name):
        if 0 <= k < len(self.players):
            if reserved(name):
                self.note(f'"{COMPUTER_NAME}" is reserved for the simulated runs')
                return
            self.players[k].name = clean_name(name, self.players[k].name)
            self.note(f"{self.players[k].tag} name: {self.players[k].name}")

    def tick(self, now):
        for r in self.races():
            r.tick(now)
        if now >= self.next_view:
            self.next_view = now + 0.1
            for p in self.players:
                if p.link is not None:
                    p.send({"view": p.race.view_for(p, now) if p.race else self.vm_view(p) if VR_MENU else
                            {"menu_now": True, "lobby": {"http": LOBBY_PORTS[p.k] if _USB else None,
                                                         "https": LOBBY_WIFI_PORTS[p.k] if _WIFI else None}}
                            if p.menu_now else {}})

    def desk(self, now):
        ps = []
        for p in self.players:
            r = p.race
            st = r.state if r else ("menu" if p.lobbies else "-")
            mirror = (f"http://localhost:{p.urls['http']}/?mirror=1" if p.urls.get("http") else
                      f"https://localhost:{p.urls['https']}/?mirror=1" if p.urls.get("https") else None)
            ps.append({"tag": p.tag, "name": p.name, "color": p.color, "state": st,
                       "steering": STEERING_LABELS.get(p.steering, p.steering),
                       "opp": OPPONENT_LABELS.get(r.opp if r else p.opp), "laps": r.laps if r else p.laps,
                       "ready": p.ready, "total": fmt_time(p.total), "t": (now - r.t_go) if r and r.state == "running" else None,
                       "banner": r.banner.get(p.k) if r else None, "mirror": mirror if p.link else None,
                       "top": top_rows(r.laps if r else p.laps, p.steering), "group": group_text(r.laps if r else p.laps, p.steering)})
        return {"players": ps, "course": _COURSE, "msg": self.msg if now < self.msg_until else ""}


def mlab(en):
    """Menu label in MENU_LANG: "NAME", "名前" or "NAME  名前"."""
    ja = MENU_JA.get(en, en)
    return ja if MENU_LANG == "ja" else f"{en}  {ja}" if MENU_LANG == "both" and ja != en else en


# ---- Web pages ---------------------------------------------------------------------
LOBBY = r"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Go2 race menu</title><style>
body{margin:0;background:#111;color:#eee;font:22px system-ui,sans-serif;padding:18px}
h1{margin:0 0 10px;font-size:34px}.row{margin:16px 0}.lab{font-size:18px;color:#aaa;margin-bottom:6px}
button{font:bold 24px system-ui;padding:14px 22px;margin:4px;border-radius:12px;border:3px solid #444;background:#2a2a2a;color:#eee}
button.on{border-color:var(--c);background:#203a20}button:disabled{opacity:.3}
#go{font-size:34px;padding:18px 40px;background:#2c2;color:#000;border:0}#go:disabled{background:#555}
input{font:24px system-ui;padding:12px;border-radius:10px;border:3px solid #444;background:#222;color:#fff;width:330px}
small{color:#9a9a9a;font-size:16px}#msg{margin-top:12px;font-size:22px}.err{color:#f77}
#conn{font-size:18px;padding:6px 10px;border-radius:8px;display:inline-block;margin-bottom:6px}
#conn.ok{background:#1d3a1d;color:#8f8}#conn.bad{background:#4a1515;color:#fbb}</style></head><body>
<div id="conn" class="bad">connecting to the race on the Mac...</div>
<h1 id="title">Go2 race</h1>
<div class="row"><div class="lab">__L_NAME__</div><div id="names"></div>
 <div><button id="newb">+ new name</button><span id="newbox" style="display:none"><input id="newn" placeholder="type your name">
 <button id="news">SAVE</button></span></div></div>
<div class="row"><div class="lab">__L_LAPS__ <small id="lapnote"></small></div><div id="laps"></div></div>
<div class="row"><div class="lab">__L_OPPONENT__</div><div id="opp"></div></div>
<div class="row"><div class="lab">__L_STEERING__</div><div id="steer"></div></div>
<button id="go">__L_READY UP__ &#9654;</button><div id="msg"></div>
__SWITCH__<script>
let ws, st = null, sentStored = false, held = false, pending = false;
const $ = (i) => document.getElementById(i);
window.onerror = (m) => { $('msg').innerHTML = '<span class="err">page error: ' + m + '</span>'; };
function conn(ok, text) { $('conn').className = ok ? 'ok' : 'bad'; $('conn').textContent = text; }
function send(o) { if (ws && ws.readyState === 1) { ws.send(JSON.stringify(o)); return true; }
  conn(false, 'NOT connected to the race computer - is go2_race_metaquest3 running? USB: adb reverse'); return false; }
function set(k, v) { if (send({set: {[k]: v}}) && st) { st[k === 'opp' ? 'opp' : k] = v; render(); } }   // show the tap at once
// do not rebuild the buttons while the controller trigger is held (a replaced button never gets its click)
document.addEventListener('pointerdown', () => { held = true; });
document.addEventListener('pointerup', () => { held = false; if (pending) { pending = false; render(); } });
document.addEventListener('pointercancel', () => { held = false; });
function btn(parent, text, on, dis, fn, sub) { const b = document.createElement('button');
  b.innerHTML = text + (sub ? '<br><small>' + sub + '</small>' : ''); if (on) b.className = 'on'; b.disabled = !!dis; b.onclick = fn; parent.appendChild(b); }
function render() {
  if (!st) return;
  if (held) { pending = true; return; }
  document.body.style.setProperty('--c', st.color);
  $('title').textContent = `Go2 race  ${st.tag}`; $('title').style.color = st.color;
  const n = $('names'); n.innerHTML = '';
  const names = st.names.includes(st.name) ? st.names : [st.name, ...st.names];
  names.forEach(nm => btn(n, nm, nm === st.name, false, () => { localStorage.setItem('go2race_' + st.tag, nm); set('name', nm); }));
  const l = $('laps'); l.innerHTML = '';
  const lapLocked = st.live_laps !== null;
  st.lap_choices.forEach(k => btn(l, String(k), (lapLocked ? st.live_laps : st.laps) === k, lapLocked, () => set('laps', k)));
  $('lapnote').textContent = lapLocked ? '(live: player 1 chooses)' : '';
  const o = $('opp'); o.innerHTML = '';
  for (const [k, t] of Object.entries(st.opp_labels)) btn(o, t, st.opp === k, !st.avail[k], () => set('opp', k),
    k === 'mine' || k === 'rival' || k === 'computer' ? (st.best[k] || 'no run yet') : k === 'live' ? (st.avail.live ? (st.other || '') : 'no 2nd headset') : 'no ghost');
  const s = $('steer'); s.innerHTML = '';
  for (const [k, t] of Object.entries(st.steering_labels)) btn(s, t, st.steering === k, false, () => set('steering', k));
  $('go').disabled = !!st.status;
  $('msg').innerHTML = st.error ? '<span class="err">' + st.error + '</span>' : (st.status || '');
  if (st.goto) { const port = location.protocol === 'https:' ? st.goto.https : st.goto.http;
    if (port) location.href = location.protocol + '//' + location.hostname + ':' + port + '/';
    else $('msg').innerHTML = '<span class="err">this steering script does not serve ' + location.protocol.replace(':', '') +
         ' (QUEST_LINK in its script)</span>'; }
}
let autoSent = false;
function connect() {
  ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/lobby-ws');
  ws.onopen = () => conn(true, 'connected to the race');
  ws.onerror = () => conn(false, 'NOT connected to the race on the Mac (retrying...)');
  ws.onmessage = (e) => { st = JSON.parse(e.data);
    if (st.auto_go && !autoSent) { autoSent = true; send({go: true}); }   // steering change from the in-VR menu
    if (!sentStored) { sentStored = true; const m = localStorage.getItem('go2race_' + st.tag);
      if (st.fresh) localStorage.removeItem('go2race_' + st.tag);      // a new player: no old name
      else if (m && m !== st.name) { set('name', m); return; } }
    render(); };
  ws.onclose = () => { conn(false, 'NOT connected to the race on the Mac (retrying...)'); setTimeout(connect, 1000); };
}
$('newb').onclick = () => { $('newbox').style.display = 'inline'; $('newn').focus(); };
$('newn').maxLength = 20;
function saveName() { const v = $('newn').value.trim(); if (!v || !st) return;
  localStorage.setItem('go2race_' + st.tag, v); set('name', v); $('newn').value = ''; $('newbox').style.display = 'none'; }
$('news').onclick = saveName;
$('newn').addEventListener('change', saveName);
$('newn').addEventListener('keydown', (e) => { if (e.key === 'Enter') saveName(); });
$('go').onclick = () => send({go: true});
connect();
</script></body></html>"""

DESK = r"""<!doctype html><html><head><meta charset="utf-8"><title>Go2 race desk</title>
<style>body{margin:0;background:#151515;color:#eee;font:15px system-ui,sans-serif}
#top{padding:10px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
button{font-size:16px;padding:8px 14px;border-radius:8px;border:0;cursor:pointer}
.go{background:#2c2;color:#000}.stop{background:#c22;color:#fff}.grey{background:#555;color:#fff}
#views{display:flex;gap:8px;padding:0 10px}iframe{flex:1;height:62vh;border:3px solid #333;border-radius:8px;background:#000}
table{border-collapse:collapse;margin:4px 0}td,th{padding:2px 8px;border-bottom:1px solid #333;text-align:left}
#side{display:flex;gap:30px;padding:0 10px;flex-wrap:wrap}.pl{padding:6px 10px;border-left:6px solid;min-width:300px}</style></head><body>
<div id="top"><button class="go" id="g">START now (g)</button><button class="grey" id="r">cancel (r)</button>
 <button class="stop" id="k0">DAMPING all (0)</button><button class="grey" id="k1">RESET all (1)</button>
 <span id="course"></span><span id="msg"></span></div>
<div id="side"></div><div id="views"></div>
<script>
let ws, st = null, frames = {};
function send(o) { if (ws && ws.readyState === 1) ws.send(JSON.stringify(o)); }
function fmt(s) { if (s === null || s === undefined) return '-'; const m = Math.floor(s / 60), r = s - 60 * m;
  return m + ':' + (r < 10 ? '0' : '') + r.toFixed(2); }
function render() {
  document.getElementById('course').textContent = st.course;
  document.getElementById('msg').textContent = st.msg || '';
  document.getElementById('side').innerHTML = st.players.map(p =>
    `<div class="pl" style="border-color:${p.color}"><b>${p.tag} ${p.name}</b> - ${p.state.toUpperCase()} ${p.t !== null ? fmt(p.t) : ''}
     ${p.ready ? '(ready)' : ''}<br>${p.steering}, ${p.opp}, ${p.laps} lap(s); time ${p.total}
     ${p.banner ? '<br><b>' + p.banner[0] + '</b> ' + p.banner[1] : ''}
     <table><tr><th colspan=3>top: ${p.group}</th></tr>${p.top.map(r => `<tr><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('')}</table></div>`).join('');
  const v = document.getElementById('views');
  st.players.forEach((p, i) => { let f = frames[i];
    if (!f) { f = frames[i] = document.createElement('iframe'); f.style.borderColor = p.color; v.appendChild(f); f.dataset.src = ''; }
    const want = p.mirror || 'about:blank'; if (f.dataset.src !== want) { f.dataset.src = want; f.src = want; } });
}
function connect() {
  ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/desk-ws');
  ws.onmessage = (e) => { st = JSON.parse(e.data); render(); };
  ws.onclose = () => setTimeout(connect, 1000);
}
connect();
for (const k of ['g', 'r']) document.getElementById(k).onclick = () => send({key: k});
document.getElementById('k0').onclick = () => send({key: '0'});
document.getElementById('k1').onclick = () => send({key: '1'});
document.addEventListener('keydown', (e) => { if (e.repeat) return;
  const k = e.key === 'Escape' ? '\x1b' : e.key; if (['0', '1', 'g', 'r', 'q', '\x1b'].includes(k)) send({key: k});
  else if (k === '__FORGET_KEY__') send({key: k}); });
</script></body></html>"""


SHOW = r"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Go2 Quest race</title><style>
:root{--p1:#2e8cff;--p2:#ff8c1a}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:#0b0d12;color:#f2f2f2;font-family:system-ui,sans-serif;overflow:hidden}
#bg,#spec{position:fixed;inset:0;width:100%;height:100%;object-fit:cover;background:#000}
#spec{display:none}
#shade{position:fixed;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55) 0%,rgba(0,0,0,0) 28%,rgba(0,0,0,0) 55%,rgba(0,0,0,.75) 100%);pointer-events:none}
#title{position:fixed;left:3vw;top:5vh}
#title h1{margin:0;font-size:5.2vw;letter-spacing:.04em;font-weight:900;text-shadow:0 .3vw 1vw #000}
#title div{font-size:1.6vw;color:#ddd;text-shadow:0 0 .6vw #000}
.card{background:rgba(10,12,18,.78);border-radius:1vw;padding:1vw 1.3vw;backdrop-filter:blur(4px)}
#players{position:fixed;top:3vh;right:3vw;display:flex;gap:1vw}
.pl{min-width:15vw;border-top:.5vw solid}
.pl b{font-size:1.6vw}.pl .st{font-size:1.3vw;margin-top:.3vw}
.dot{display:inline-block;width:.9vw;height:.9vw;border-radius:50%;margin-right:.4vw;vertical-align:middle;background:#555}
.dot.on{background:#3d3}
#how{position:fixed;left:3vw;bottom:4vh;width:30vw;font-size:1.15vw;line-height:1.4}
#how h2,#board h2,#join h2{margin:0 0 .5vw;font-size:1.4vw;color:#ffd23f;letter-spacing:.06em}
#how ol{margin:0;padding-left:2vw;font-size:min(1.6vw,2.45vh);line-height:1.4}#how li{margin-bottom:.5vw}
#howi{flex:1;min-height:12vh;display:flex;gap:1vw;margin-top:.6vw}
#howi div{flex:1;min-width:0;display:flex;flex-direction:column;align-items:center}
#howi img{flex:1;min-height:0;width:100%;object-fit:contain}#howi span{font-weight:800;font-size:1.2vw}
#how{top:22vh;display:flex;flex-direction:column}
#howp{display:none;flex:1;min-height:0;grid-template-rows:repeat(5,minmax(0,1fr));gap:.4vh}
#howp div{display:flex;align-items:center;gap:1vw;min-height:0;font-size:1.25vw;line-height:1.3}
#howp img{height:100%;max-width:55%;aspect-ratio:900/520;object-fit:contain;flex:none}#howp b{color:#ffd23f;margin-right:.3vw}
#board{position:fixed;left:34.5vw;right:__BOARD_RIGHT__;bottom:4vh;display:flex;gap:1vw;font-size:1vw}
#board .card{flex:1;min-width:0;padding:.7vw 1vw}#board h3{margin:0 0 .3vw;font-size:1vw;color:#ffd23f;letter-spacing:.04em;white-space:nowrap}
#board h3 small{color:#bbb;font-weight:500;letter-spacing:0;margin-left:.3vw}#board td.e.e{text-align:left;color:#bbb}
#board table,#results table{width:100%;border-collapse:collapse}#board td{padding:.15vw .3vw;border-bottom:1px solid #333}
#board td:last-child,#results td:last-child{text-align:right;font-variant-numeric:tabular-nums}
#rec{position:fixed;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;pointer-events:none;z-index:5}
#rec b{font-size:9vw;font-weight:900;color:#ffd23f;text-shadow:0 .4vw 2vw #000;animation:pop .6s ease-out}
#rec span{font-size:2.2vw;font-weight:700;text-shadow:0 0 1vw #000}
@keyframes pop{0%{transform:scale(.3);opacity:0}70%{transform:scale(1.1)}100%{transform:scale(1);opacity:1}}
#fx{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:4}
#join{position:fixed;right:3vw;bottom:4vh;display:flex;gap:1vw;text-align:center;font-size:1vw}
#join .card{width:11.5vw;box-sizing:border-box}
#join img{width:9vw;height:9vw;background:#fff;border-radius:.4vw;display:block;margin:.3vw auto}
#join .u{font-family:ui-monospace,monospace;font-size:.95vw}
/* race mode */
#hud{position:fixed;left:0;right:0;top:2vh;display:none;justify-content:center;gap:2vw}
.tm{min-width:24vw;border-left:.6vw solid;font-size:1.4vw}
.tm .clock{font-size:3.4vw;font-weight:800;font-variant-numeric:tabular-nums}.tm .pen{color:#ff4040;font-size:1.7vw;font-weight:800;margin-left:.8vw}
.bar{height:.7vw;background:#333;border-radius:.4vw;margin-top:.4vw;position:relative;overflow:hidden}
.bar i{position:absolute;left:0;top:0;bottom:0;border-radius:.4vw}
.gh{font-size:1.1vw;color:#ccc;margin-top:.3vw}
#count{position:fixed;inset:0;display:none;align-items:center;justify-content:center;font-size:18vw;font-weight:900;color:#ffd23f;text-shadow:0 0 3vw #000}
#views{position:fixed;left:0;right:0;bottom:2vh;display:none;justify-content:space-between;padding:0 2vw;pointer-events:none}
#views.stack{left:auto;right:3vw;bottom:auto;flex-direction:column;gap:1.2vh;padding:0}#views.stack .view{width:var(--sw,22vw)}
.view{width:27vw;aspect-ratio:16/9;border:.35vw solid;border-radius:.8vw;overflow:hidden;background:#000;position:relative}
.view iframe{width:200%;height:200%;border:0;transform:scale(.5);transform-origin:0 0;pointer-events:none}
.view span{position:absolute;left:.6vw;bottom:.4vw;font-weight:800;font-size:1.3vw;text-shadow:0 0 .4vw #000}
#results{position:fixed;inset:0;display:none;align-items:center;justify-content:center;flex-direction:column;gap:1.5vw;background:rgba(0,0,0,.62)}
#results .bn{font-size:4vw;font-weight:900;text-align:center}#results .bn small{display:block;font-size:1.8vw;font-weight:500;color:#ddd}
#results table{font-size:1.6vw}
#results{flex-direction:row;gap:2.5vw}#rcol{display:flex;flex-direction:column;align-items:center;gap:1.5vw;max-width:40vw}
#rclip{width:52vw;aspect-ratio:16/9;border-radius:1vw;background:#000;box-shadow:0 0 2vw #000;display:none;object-fit:cover}
#results .bn .rec{display:block;font-size:1.6vw;color:#ffd23f;letter-spacing:.06em}
/* controls */
#ctl{position:fixed;left:3vw;top:.6vh;max-width:60vw;display:flex;gap:.5vw;opacity:0;transition:opacity .3s}
#ctl.show,#ctl:hover{opacity:1}
#ctl{align-items:center}#ctl button{white-space:nowrap;font:600 1.2vh system-ui;padding:.35vh .5vw;border:0;border-radius:.4vh;cursor:pointer;background:#333;color:#fff}
#ctl .go{background:#2c2;color:#000}#ctl .stop{background:#c22;font:900 2vh system-ui;padding:.45vh 1.4vw;border-radius:.6vh;border:.3vh solid #fff}#ctl .on{outline:.2vw solid #3d3}
#note{position:fixed;left:50%;top:44vh;transform:translateX(-50%);font-size:1.4vw;color:#ccc;display:none}
</style></head><body>
<video id="bg" autoplay muted loop playsinline src="/attract.mp4"></video>
<img id="spec" alt="">
<div id="shade"></div>
<div id="title"><h1>GO2 QUEST RACE</h1><div>{{sub}}</div></div>
<div id="players"></div>
<div id="how" class="card"><h2>{{how}}</h2><ol id="howt">
 <li>{{l1}}</li>
 <li>{{l2}}</li>
 <li>{{l3}}</li>
 <li>{{l4}}</li>
 <li>{{l5}}</li></ol>
<div id="howi"><div><img src="/howto/readme_player1_set.png" alt=""><span style="color:#2e8cff">Player 1</span></div>
 <div><img src="/howto/readme_player2_set.png" alt=""><span style="color:#ff8c1a">Player 2</span></div></div>
<div id="howp">
 <div><img src="/howto/step1_headset{{sfx}}.png" alt=""><span><b>1</b> {{c1}}</span></div>
 <div><img src="/howto/step2_menu{{sfx}}.png" alt=""><span><b>2</b> {{c2}}</span></div>
 <div><img src="/howto/step3_ready{{sfx}}.png" alt=""><span><b>3</b> {{c3}}</span></div>
 <div><img src="/howto/step4_steer{{sfx}}.png" alt=""><span><b>4</b> {{c4}}</span></div>
 <div><img src="/howto/step5_checkpoints{{sfx}}.png" alt=""><span><b>5</b> {{c5}}</span></div></div></div>
<div id="board"></div>
<canvas id="fx"></canvas><div id="rec"><b>{{record}}</b><span id="recs"></span></div>
<div id="join"></div>
<div id="hud"></div><div id="count"></div><div id="views"></div>
<div id="results"><video id="rclip" muted playsinline></video><div id="rcol"><div id="bns"></div><div class="card"><h2 id="rbt" style="margin:0 0 .5vw;color:#ffd23f"></h2><table id="rbl"></table></div></div></div>
<div id="note">spectator view starting...</div>
<div id="ctl">
 <button class="stop" id="k0">DAMPING all</button><button class="go" id="kg">START now</button><button id="kr">Cancel</button>
 <button id="k1">RESET all</button>
 <button id="tsp">Spectator view</button><button id="tvw">Player views</button>
 <button id="tfs">Full screen</button><button id="kx">Forget headsets</button></div>
<script>
let ws, st = null, views = {}, specSrc = '';
const $ = (id) => document.getElementById(id);
function send(o) { if (ws && ws.readyState === 1) ws.send(JSON.stringify(o)); }
function fmt(s) { if (s === null || s === undefined) return '-:--.--'; const m = Math.floor(s / 60), r = s - 60 * m;
  return m + ':' + (r < 10 ? '0' : '') + r.toFixed(2); }
const T = __SHOW_T__;
const STATE = {off: T.off, menu: T.menu, ready: T.ready, countdown: T.countdown, running: T.running, results: T.results};
function lapsTxt(n) { return (n > 1 ? T.laps : T.lap).replace('{n}', n); }
function boardTitle(b) { return T.best + ' · ' + (T[b.steering] || b.steering) + ' · ' + lapsTxt(b.laps); }
function boardHead(b) { return `${T.best} · ${T[b.steering] || b.steering}<small>${lapsTxt(b.laps)}</small>`; }
function board(el, rows) { el.innerHTML = rows.length ? rows.map(r => `<tr><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('')
  : `<tr><td class="e" colspan="3">${T.empty}</td></tr>`; }
let recSeen = null, recEnd = 0, bits = [];
function recordFx() {
  const r = st.record;
  if (recSeen === null) { recSeen = r ? r.id : 0; return; }          // page (re)opened: no old celebration
  if (r && r.id !== recSeen) { recSeen = r.id; recEnd = performance.now() + __REC_MS__;
    $('recs').textContent = [r.player, r.time, T[r.steering] || r.steering, lapsTxt(r.laps)].filter(x => x).join(' · ');
    const c = $('fx'); c.width = innerWidth; c.height = innerHeight;
    const cols = ['#ffd23f', '#2e8cff', '#ff8c1a', '#26cc4d', '#f24d8c', '#ffffff'];
    bits = Array.from({length: 260}, () => ({x: Math.random() * c.width, y: -Math.random() * c.height * 0.5,
      vx: (Math.random() - .5) * 4, vy: 2 + Math.random() * 4, a: Math.random() * 6, va: (Math.random() - .5) * .3,
      s: 6 + Math.random() * 8, c: cols[Math.floor(Math.random() * cols.length)]}));
    requestAnimationFrame(fxStep); }
  $('rec').style.display = performance.now() < recEnd ? 'flex' : 'none';
}
function fxStep() { const c = $('fx'), g = c.getContext('2d'); g.clearRect(0, 0, c.width, c.height);
  if (performance.now() > recEnd) { $('rec').style.display = 'none'; return; }
  for (const b of bits) { b.x += b.vx; b.y += b.vy; b.a += b.va; if (b.y > c.height) { b.y = -10; b.x = Math.random() * c.width; }
    g.save(); g.translate(b.x, b.y); g.rotate(b.a); g.fillStyle = b.c; g.fillRect(-b.s / 2, -b.s / 4, b.s, b.s / 2); g.restore(); }
  requestAnimationFrame(fxStep); }
function render() {
  const race = st.mode === 'race', res = st.mode === 'results';
  // background: spectator view while racing (if on), else the attract video
  const spec = st.spectator.on && st.spectator.alive && (race || res);
  const want = spec ? `http://127.0.0.1:${st.spectator.port}/stream.mjpg` : '';
  if (want !== specSrc) { specSrc = want; $('spec').src = want || ''; }
  $('spec').style.display = spec ? 'block' : 'none';
  $('bg').style.display = spec ? 'none' : 'block';
  $('note').style.display = (st.spectator.on && !st.spectator.alive && (race || res)) ? 'block' : 'none';
  for (const id of ['title', 'how', 'board', 'join']) $(id).style.display = (race || res) ? 'none' : '';
  $('players').style.display = (race || res) ? 'none' : 'flex';
  // attract
  $('players').innerHTML = st.players.map(p => `<div class="card pl" style="border-color:${p.color}">
    <b>${p.label}</b> <small>(${T[p.side] || p.side})</small><div class="st"><span class="dot ${p.connected ? 'on' : ''}"></span>
    ${p.ready ? 'READY' : STATE[p.state] || p.state}</div><div class="st" style="color:#bbb">${p.connected ? p.steering + ' · ' + lapsTxt(p.laps) : ''}</div></div>`).join('');
  $('board').innerHTML = st.boards.map((b, i) => `<div class="card"><h3>${boardHead(b)}</h3><table id="bl${i}"></table></div>`).join('');
  st.boards.forEach((b, i) => board($('bl' + i), b.rows));
  recordFx();
  const jh = st.urls.map((u, i) => `<div class="card" style="${u.color ? `border-top:.4vw solid ${u.color}` : ''}">
    <b>${u.label}</b>${u.qr ? `<img src="${u.qr}" alt="" onerror="this.remove()">` : ''}${u.url ? `<div class="u">${u.url}</div>` : ''}</div>`).join('');
  if ($('join')._h !== jh) { $('join')._h = jh; $('join').innerHTML = jh; }   // rebuild only on change: no QR reload flicker
  // race HUD
  $('hud').style.display = race ? 'flex' : 'none';
  const active = st.players.filter(p => ['ready', 'countdown', 'running', 'results'].includes(p.state) || p.ready);
  $('hud').innerHTML = active.map(p => { const pct = Math.round(100 * (p.frac || 0));
    return `<div class="card tm" style="border-color:${p.color}"><b>${p.label}</b> · ${p.steering}${p.lap ? ' · lap ' + p.lap[0] + '/' + p.lap[1] : ''}
     <div class="clock">${p.dnf ? '__LOST__' : fmt(p.total !== null ? p.total : p.t)}${p.pen && !p.dnf ? `<span class="pen">+${p.pen.toFixed(0)} s</span>` : ''}</div>
     <div class="bar"><i style="width:${pct}%;background:${p.color}"></i></div>
     ${p.ghost ? `<div class="gh">vs ${p.ghost.label} ${p.ghost.total !== null ? fmt(p.ghost.total) : Math.round(100 * (p.ghost.frac || 0)) + '%'}</div>` : ''}</div>`; }).join('');
  const cd = active.find(p => p.count !== null && p.count !== undefined) , go = active.some(p => p.go);
  $('count').style.display = (cd || go) ? 'flex' : 'none'; $('count').textContent = go ? 'GO!' : (cd ? cd.count : '');
  // headset views lower left / right (Player 1 left, Player 2 right)
  const stack = !race && !res && st.views && st.stack_vw > 0;   // outside the race: stacked under the Player cards
  const vw = $('views'); vw.className = stack ? 'stack' : '';
  if (stack) { const pb = $('players').getBoundingClientRect(); vw.style.top = (pb.bottom + innerHeight * 0.012) + 'px';
    vw.style.setProperty('--sw', st.stack_vw + 'vw'); } else vw.style.top = '';
  vw.style.display = (race && st.views) || (stack && st.players.some(p => p.mirror)) ? 'flex' : 'none';
  if (!$('views').children.length) st.players.forEach((p, i) => { const d = document.createElement('div');
    d.className = 'view'; d.style.borderColor = p.color; d.style.order = p.side === 'left' ? 0 : 2;
    d.innerHTML = `<iframe></iframe><span style="color:${p.color}">${p.label}</span>`; $('views').appendChild(d); views[i] = d; });
  st.players.forEach((p, i) => { const d = views[i], f = d.querySelector('iframe'), src = ((race || stack) && st.views && p.mirror) ? p.mirror : 'about:blank';
    d.style.visibility = ((race || stack) && p.mirror) ? 'visible' : 'hidden'; d.style.display = (stack && !p.mirror) ? 'none' : '';
    d.style.order = stack ? i : (p.side === 'left' ? 0 : 2);
    if (f.dataset.src !== src) { f.dataset.src = src; f.src = src; } });
  // results
  $('results').style.display = res ? 'flex' : 'none';
  const cv = $('rclip'), want_clip = res && st.clip ? st.clip : '';      // winner Dance / loser Damping clip
  if (cv.dataset.src !== want_clip) { cv.dataset.src = want_clip; cv.style.display = want_clip ? 'block' : 'none';
    if (want_clip) { cv.src = want_clip; cv.currentTime = 0; cv.play().catch(() => {}); } else { cv.pause(); cv.removeAttribute('src'); } }
  if (res) { $('bns').innerHTML = st.players.filter(p => p.banner).map(p =>
      `<div class="bn" style="color:${p.color}">${p.record ? '<span class="rec">{{record}}</span>' : ''}${p.banner[0]}<small>${p.banner[1] || ''}</small></div>`).join('');
    const rb = st.boards.find(b => b.steering === st.group_steering) || st.boards[0];
    $('rbt').textContent = boardTitle(rb); board($('rbl'), rb.rows); }
  $('tsp').className = st.spectator.on ? 'on' : ''; $('tvw').className = st.views ? 'on' : '';
}
$('rclip').addEventListener('ended', () => { const v = $('rclip'); v.currentTime = (st && st.clip_loop_s) || 0; v.play().catch(() => {}); });
function connect() {
  ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/show-ws');
  ws.onmessage = (e) => { st = JSON.parse(e.data); render(); };
  ws.onclose = () => setTimeout(connect, 1000);
}
connect();
$('kg').onclick = () => send({key: 'g'}); $('kr').onclick = () => send({key: 'r'});
$('k0').onclick = () => send({key: '0'}); $('k1').onclick = () => send({key: '1'});
$('kx').onclick = () => { send({key: '__FORGET_KEY__'}); $('kx').textContent = 'Headsets forgotten';
  setTimeout(() => { $('kx').textContent = 'Forget headsets'; }, 2500); };
$('tsp').onclick = () => st && send({spectator: !st.spectator.on});
$('tvw').onclick = () => st && send({views: !st.views});
$('tfs').onclick = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
let hide; document.addEventListener('mousemove', () => { $('ctl').classList.add('show'); clearTimeout(hide);
  hide = setTimeout(() => $('ctl').classList.remove('show'), 3000); });
document.addEventListener('keydown', (e) => { if (e.repeat) return;
  if (['0', '1', 'g', 'r'].includes(e.key)) send({key: e.key});
  if (e.key === 's') st && send({spectator: !st.spectator.on});
  if (e.key === 'v') st && send({views: !st.views});
  if (e.key === 'f') $('tfs').onclick();
  if (e.key === 'h') { howPic = !howPic; howShow(); howT = Date.now(); } });
const HOW_STYLE = '__HOW_STYLE__', HOW_SWITCH_MS = __HOW_SWITCH_MS__;
let howPic = HOW_STYLE === 'pictos', howT = Date.now();
function howShow() { $('howt').style.display = howPic ? 'none' : ''; $('howi').style.display = howPic ? 'none' : 'flex'; $('howp').style.display = howPic ? 'grid' : 'none';  }
howShow();
function placeHow() {   // HOW TO PLAY card starts below the subtitle on any screen shape (never overlaps it)
  const t = $('title').getBoundingClientRect().bottom + innerHeight * 0.015;
  $('how').style.top = Math.max(innerHeight * 0.22, t) + 'px'; }
addEventListener('resize', placeHow); placeHow(); setTimeout(placeHow, 500);
setInterval(() => { if (HOW_STYLE === 'switch' && Date.now() - howT >= HOW_SWITCH_MS) { howPic = !howPic; howShow(); howT = Date.now(); } }, 500);
</script></body></html>
"""


def make_lobby_app(ref, p):
    async def join(request):
        if not _headset_ok(request):
            return web.Response(text=_HEADSET_ONLY_PAGE, content_type="text/html")
        ports = list(LOBBY_WIFI_PORTS if request.secure or request.scheme == "https" else LOBBY_PORTS)
        page = (_JOIN_PAGE.replace("__PORTS__", json.dumps(ports[:N_PLAYERS]))
                .replace("__COLORS__", json.dumps(list(PLAYER_COLORS[:N_PLAYERS])))
                .replace("__EPOCH__", str(ref.join_epoch)).replace("__REMEMBER__", json.dumps(bool(JOIN_REMEMBER))))
        return web.Response(text=page, content_type="text/html", headers={"Cache-Control": "no-store"})

    async def index(request):
        if not _headset_ok(request):
            return web.Response(text=_HEADSET_ONLY_PAGE, content_type="text/html")
        sw = ""
        if JOIN_SWITCH:   # the saved choice lives at player 1's menu address, so the link goes there
            jp = (LOBBY_WIFI_PORTS if request.secure or request.scheme == "https" else LOBBY_PORTS)[0]
            sw = ('<div style="margin-top:28px"><a id="swl" style="color:#9a9a9a;font-size:18px">switch player</a></div>'
                  "<script>document.getElementById('swl').href = location.protocol + '//' + location.hostname"
                  f" + ':{jp}/join?pick=1';</script>")
        page = LOBBY.replace("__SWITCH__", sw)
        for _k in MENU_JA:
            page = page.replace(f"__L_{_k}__", mlab(_k))
        return web.Response(text=page, content_type="text/html")

    async def desk(_r):
        return web.Response(text=DESK.replace("__FORGET_KEY__", FORGET_KEY), content_type="text/html")

    async def lobby_ws(request):
        if not _headset_ok(request):
            raise web.HTTPForbidden(text="use the headset")
        ws = web.WebSocketResponse(heartbeat=2.0)
        await ws.prepare(request)
        cid = _client_id(request)
        own = ONE_CONTROLLER and not _is_local(request)        # this computer / USB headsets always control
        ctrl = not own or p.owner in (None, cid)
        if own and ctrl:
            p.owner, p.owner_n = cid, p.owner_n + 1
        if ctrl:
            p.lobbies += 1
            p.goto, p.vm_lobby = None, False

        async def out():
            last = None
            while not ws.closed:
                st = ref.lobby_state(p)
                if not ctrl:
                    st.update(goto=None, auto_go=False, status="",
                              error=f"{p.tag} is already being set up on another device. This page only watches.")
                s = json.dumps(st)
                if s != last:
                    last = s
                    await ws.send_str(s)
                await asyncio.sleep(0.3)
        pusher = asyncio.ensure_future(out())
        try:
            async for msg in ws:
                if msg.type != WSMsgType.TEXT:
                    continue
                try:
                    d = json.loads(msg.data)
                except ValueError:
                    continue
                if not ctrl:
                    continue
                if isinstance(d.get("set"), dict):
                    ref.lobby_set(p, d["set"])
                elif d.get("go"):
                    asyncio.ensure_future(ref.ready_up(p))
        finally:
            pusher.cancel()
            if ctrl:
                p.lobbies -= 1
            if own and ctrl:
                p.owner_n -= 1
                if p.owner_n <= 0:
                    p.owner, p.owner_n = None, 0
        return ws

    async def desk_ws(request):
        ws = web.WebSocketResponse(heartbeat=2.0)
        await ws.prepare(request)

        async def out():
            while not ws.closed:
                await ws.send_str(json.dumps(ref.desk(time.monotonic())))
                await asyncio.sleep(0.25)
        pusher = asyncio.ensure_future(out())
        try:
            async for msg in ws:
                if msg.type == WSMsgType.TEXT:
                    try:
                        k = json.loads(msg.data).get("key")
                    except (ValueError, AttributeError):
                        k = None
                    if isinstance(k, str) and len(k) == 1 and (_is_local(request) or not SHOW_CONTROLS_LOCAL):
                        ref.key(k)
        finally:
            pusher.cancel()
        return ws

    async def show_page(_r):
        t = show_text()
        n_join = 0 if SHOW_JOIN == "off" else 1 if SHOW_JOIN == "one" else N_PLAYERS
        page = (SHOW.replace("__LOST__", LOST_LABEL).replace("__BOARD_RIGHT__", f"{3 + 11.5 * n_join + max(0, n_join - 1) + 1.5 if n_join else 3:g}vw"))
        page = (page.replace("__HOW_STYLE__", HOW_STYLE).replace("__FORGET_KEY__", FORGET_KEY).replace("__HOW_SWITCH_MS__", str(int(HOW_SWITCH_S * 1000)))
                .replace("__SHOW_T__", json.dumps(t, ensure_ascii=False)).replace("__REC_MS__", str(int(NEW_RECORD_S * 1000)))
                .replace("{{sfx}}", "" if HOW_LANG == "en" else "_" + HOW_LANG))
        for k, v in t.items():
            page = page.replace("{{" + k + "}}", v)
        if HOW_LANG == "jp":
            page = page.replace('<html>', '<html lang="ja">', 1)
        return web.Response(text=page, content_type="text/html")

    async def howto(request):
        name = request.match_info["name"]
        f = os.path.join(_path(HOWTO_DIR), name + ".png")
        if not name.startswith(("step", "readme_player")) or "/" in name or "\\" in name or not os.path.exists(f):
            raise web.HTTPNotFound()
        return web.FileResponse(f)

    async def show_ws(request):
        ws = web.WebSocketResponse(heartbeat=2.0)
        await ws.prepare(request)

        async def out():
            while not ws.closed:
                await ws.send_str(json.dumps(ref.show(time.monotonic())))
                await asyncio.sleep(0.2)
        pusher = asyncio.ensure_future(out())
        try:
            async for msg in ws:
                if msg.type != WSMsgType.TEXT:
                    continue
                try:
                    d = json.loads(msg.data)
                except ValueError:
                    continue
                if SHOW_CONTROLS_LOCAL and not _is_local(request):
                    continue
                if "spectator" in d:
                    ref.spectator_set(bool(d["spectator"]))
                if "views" in d:
                    ref.views_on = bool(d["views"])
                k = d.get("key")
                if isinstance(k, str) and len(k) == 1 and k in "01gr" + FORGET_KEY:
                    ref.key(k)
        finally:
            pusher.cancel()
        return ws

    async def qr(request):
        try:
            k = int(request.query.get("k", "0"))
            if SHOW_JOIN == "off" or not -1 <= k < len(ref.players):
                raise IndexError
        except (ValueError, IndexError):
            raise web.HTTPNotFound()
        svg = qr_svg(join_url(0) + "/join" if k == -1 else join_url(k))
        if svg is None:
            raise web.HTTPNotFound()
        return web.Response(text=svg, content_type="image/svg+xml")

    async def result_clip(request):
        name = request.match_info["name"]
        f = os.path.join(_path(CLIP_DIR), name + ".mp4")
        if not re.fullmatch(r"p[12]_(wins|solo_win|solo_lose)", name) or not os.path.exists(f):
            raise web.HTTPNotFound()
        return web.FileResponse(f)

    async def attract(_r):
        f = _path(ATTRACT_VIDEO)
        if not os.path.exists(f):
            raise web.HTTPNotFound()
        return web.FileResponse(f)

    app = web.Application()
    app.add_routes([web.get("/", index), web.get("/join", join), web.get("/lobby-ws", lobby_ws), web.get("/race", desk),
                    web.get("/desk-ws", desk_ws), web.get("/show", show_page), web.get("/show-ws", show_ws),
                    web.get("/qr.svg", qr), web.get("/attract.mp4", attract),
                    web.get("/howto/{name}.png", howto), web.get("/results/{name}.mp4", result_clip)])
    return app


def make_link_app(ref):
    async def link_ws(request):
        ws = web.WebSocketResponse(heartbeat=2.0)
        await ws.prepare(request)
        try:
            k = int(request.query.get("player", "0"))
            p = ref.players[k]
        except (ValueError, IndexError):
            await ws.close()
            return ws
        urls = {s: (int(request.query[s]) if request.query.get(s) else None) for s in ("http", "https")}
        ref.link_hello(p, ws, request.query.get("steering", "?"), urls)
        try:
            async for msg in ws:
                if msg.type == WSMsgType.TEXT:
                    try:
                        ref.link_msg(p, json.loads(msg.data))
                    except ValueError:
                        pass
        finally:
            ref.link_bye(p, ws)
        return ws

    async def spectator_ws(request):
        ws = web.WebSocketResponse(heartbeat=2.0)
        await ws.prepare(request)
        try:
            while not ws.closed:
                await ws.send_str(json.dumps(ref.spectator_poses(time.monotonic())))
                await asyncio.sleep(1.0 / SPECTATOR_HZ)
        except (ConnectionResetError, asyncio.CancelledError):
            pass
        return ws

    app = web.Application()
    app.add_routes([web.get("/link", link_ws), web.get("/spectator-ws", spectator_ws)])
    return app


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def _make_cert(cert, key, cn):
    """Self-signed certificate: openssl if on PATH (macOS, Linux), else the 'cryptography' package (Windows)."""
    if shutil.which("openssl"):
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", key,
                        "-out", cert, "-days", "825", "-subj", f"/CN={cn}"], check=True, capture_output=True)
        return
    try:
        import datetime as _dt
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
    except ImportError:
        sys.exit("No openssl and no 'cryptography' package for the Wi-Fi certificate: pip install cryptography")
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])
    now = _dt.datetime.now(_dt.timezone.utc)
    c = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(k.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(now)
         .not_valid_after(now + _dt.timedelta(days=825)).sign(k, hashes.SHA256()))
    with open(key, "wb") as fh:
        fh.write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL,
                                 serialization.NoEncryption()))
    with open(cert, "wb") as fh:
        fh.write(c.public_bytes(serialization.Encoding.PEM))


def ssl_context():
    cert, key = os.path.join(_CERT_DIR, "cert.pem"), os.path.join(_CERT_DIR, "key.pem")
    if not (os.path.exists(cert) and os.path.exists(key)):
        os.makedirs(_CERT_DIR, exist_ok=True)
        _make_cert(cert, key, "go2-race-metaquest3")
    ctx = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    ctx.load_cert_chain(cert, key)
    return ctx


def adb_reverse(quiet=False):
    """'adb reverse' of every player's race menu AND steering port on every Quest connected by USB.
    Any headset can then open any player's menu (localhost:8447 = P1, :8457 = P2)."""
    if not shutil.which("adb"):
        return f"adb not found ({'winget install Google.PlatformTools' if sys.platform == 'win32' else 'brew install android-platform-tools'})"
    try:
        r = subprocess.run(["adb", "devices"], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError) as e:
        return f"adb failed: {e}"
    found = [ln.split()[0] for ln in r.stdout.splitlines()[1:] if ln.strip().endswith("device")]
    if QUEST_SERIALS:
        found = [d for d in found if d in QUEST_SERIALS]
    if not found:
        return "no Quest connected by USB (plug it in; this repeats every ADB_REFRESH_S)"
    ports = [pt for k in range(N_PLAYERS) for pt in (LOBBY_PORTS[k], STEER_PORTS[k][0])]
    bad = []
    for serial in found:
        for port in ports:
            try:
                r = subprocess.run(["adb", "-s", serial, "reverse", f"tcp:{port}", f"tcp:{port}"],
                                   capture_output=True, text=True, timeout=5)
                if r.returncode != 0:
                    bad.append(f"{serial}:{port}")
            except (OSError, subprocess.SubprocessError):
                bad.append(f"{serial}:{port}")
    return (f"adb reverse OK on {', '.join(found)}" if not bad else f"adb reverse failed: {', '.join(bad)}")


def adb_keeper():
    """Background: repeat adb reverse every ADB_REFRESH_S and print when the result changes."""
    last = None
    while ADB_REFRESH_S:
        time.sleep(ADB_REFRESH_S)
        msg = adb_reverse()
        if msg != last:
            if last is not None:
                print(f"[race] USB: {msg}")
            last = msg


def port_open(port):
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def start_twins():
    twin_dir = os.environ.get("GO2_TWIN_DIR", "")
    script = os.path.join(twin_dir, "go2_twin.py")
    if not os.path.exists(script):
        sys.exit(f"go2_twin.py not found in GO2_TWIN_DIR={twin_dir!r} (run_with_twin.sh sets it; TWIN_DIR=...)")
    mj = shutil.which("mjpython")
    viewer = TWIN_VIEWER and (mj if sys.platform == "darwin" else (_WIN or bool(os.environ.get("DISPLAY"))))
    if TWIN_VIEWER and not viewer:
        print("no MuJoCo window possible (macOS: mjpython not found; Linux: no display): twins run headless")
    # Windows and Linux open the viewer with plain python; only macOS needs mjpython
    py = mj if (viewer and sys.platform == "darwin") else sys.executable
    procs = []
    for k in range(N_PLAYERS):
        if port_open(TWIN_PORTS[k]):
            print(f"P{k + 1}: a twin already listens on {TWIN_PORTS[k]} - using it (it must show the race track)")
            continue
        env = dict(os.environ, GO2_RACE_LANE=str(k + 1), GO2_RACE_CHASE_FPS=str(TWIN_CHASE_FPS),
                   GO2_RACE_CHASE_SIZE=f"{TWIN_CHASE_SIZE[0]},{TWIN_CHASE_SIZE[1]}")
        env.pop("PYTHONPATH", None)
        cmd = [py, script, "--world", os.path.join(_HERE, "race_world.py"), "--port", str(TWIN_PORTS[k]),
               "--panel-port", str(TWIN_PANEL_PORTS[k]), "--label", f"P{k + 1}"] + ([] if viewer else ["--headless"])
        logf = open(os.path.join(_LOG_DIR, f"twin_P{k + 1}_{datetime.now():%Y%m%d_%H%M%S}.log"), "w")
        procs.append(subprocess.Popen(cmd, cwd=twin_dir, env=env, stdin=subprocess.DEVNULL, stdout=logf,
                                      stderr=subprocess.STDOUT))
        print(f"P{k + 1}: started twin on port {TWIN_PORTS[k]} (log {logf.name})")
    return procs


# ---- Main ----------------------------------------------------------------------------
def main():
    mode = DEFAULT_MODE
    print(f"\n=== Go2 QUEST RACE referee: {_COURSE}, {N_PLAYERS} race menu(s) ===")
    if _TWIN:
        print("*** DIGITAL TWIN: the steering scripts drive the twins, not real dogs ***")
    else:
        print("*** REAL DOGS: no twin is started; the steering scripts look for the dogs on the network.\n"
              "    For the digital twin quit and run:  bash run_with_twin.sh   (Windows: run_with_twin.bat) ***")
    print(f"Steering scripts start in mode {mode.upper()} (keys {ESTOP_KEY} = DAMPING, {RESET_KEY} = RESET here).")
    if input(f"Type 'yes' to approve mode '{mode}' for every steering script: ").strip().lower() != "yes":
        sys.exit("Mode not approved. Nothing was started.")
    os.makedirs(_LOG_DIR, exist_ok=True)
    procs = start_twins() if (_TWIN and TWIN_AUTOSTART) else []

    loop = asyncio.new_event_loop()
    threading.Thread(target=loop.run_forever, daemon=True).start()
    fh = open(_LOG_PATH, "w", newline="", buffering=1)
    log = csv.writer(fh)
    log.writerow(["wall_time", "note"])
    ref = Referee(log, mode)

    async def control_loop():
        while not ref.quit:
            try:
                ref.tick(time.monotonic())
            except Exception as e:                   # a referee bug must not leave a dog moving
                for r in ref.races():
                    r.cancel(f"error {e!r}")
                ref.note(f"race error: {e!r}")
            await asyncio.sleep(0.05)

    async def start_servers():
        runners = []
        lr = web.AppRunner(make_link_app(ref))
        await lr.setup()
        await web.TCPSite(lr, "127.0.0.1", LINK_PORT).start()
        runners.append(lr)
        for p in ref.players:
            runner = web.AppRunner(make_lobby_app(ref, p))
            await runner.setup()
            if _USB:
                await web.TCPSite(runner, "127.0.0.1", LOBBY_PORTS[p.k]).start()
            if _WIFI:
                await web.TCPSite(runner, "0.0.0.0", LOBBY_WIFI_PORTS[p.k], ssl_context=ssl_context()).start()
            runners.append(runner)
        asyncio.ensure_future(control_loop())
        return runners
    runners = asyncio.run_coroutine_threadsafe(start_servers(), loop).result(timeout=30)

    print("\nRace menu in each Quest browser:")
    if _USB:
        print(f"  USB cable: {adb_reverse()}")
        threading.Thread(target=adb_keeper, daemon=True).start()
    for p in ref.players:
        if _USB:
            print(f"  {p.tag} cable : http://localhost:{LOBBY_PORTS[p.k]}")
        if _WIFI:
            print(f"  {p.tag} Wi-Fi : https://{lan_ip()}:{LOBBY_WIFI_PORTS[p.k]}   (accept the certificates once: "
                  f"menu and steering page {STEER_PORTS[p.k][1]})")
    desk_url = (f"http://localhost:{LOBBY_PORTS[0]}" if _USB else f"https://localhost:{LOBBY_WIFI_PORTS[0]}") + "/race"
    print(f"\nRace desk (opens in this computer's browser, not in the headsets): {desk_url}\nKeys here (then Enter) or on the desk: {ESTOP_KEY} = DAMPING all, "
          f"{RESET_KEY} = RESET all, g = start, r = cancel, {FORGET_KEY} = forget headsets, q = quit;  n1 NAME / n2 NAME = names.\nLog: {_LOG_PATH}")
    show_url = desk_url[:-len("/race")] + "/show"
    print(f"Projector page (F11 = full screen): {show_url}")
    if SPECTATOR_ON:
        loop.call_soon_threadsafe(ref.spectator_set, True)
    if OPEN_DESK:
        webbrowser.open(desk_url)
    if OPEN_SHOW:
        webbrowser.open(show_url)

    def terminal_cmd(line):
        raw = line.strip()
        m = re.match(r"^n([12])\s+(.+)$", raw)
        if m:
            ref.set_name(int(m.group(1)) - 1, m.group(2))
        elif len(raw) == 1:
            ref.key(raw.lower())
    try:
        while not ref.quit:
            if sys.stdin.isatty():
                try:
                    line = input()
                except EOFError:
                    break
                loop.call_soon_threadsafe(terminal_cmd, line)
            else:
                time.sleep(0.2)
    except KeyboardInterrupt:
        pass
    finally:
        ref.quit = True
        for p in ref.players:
            try:
                ref.stop_steering(p)
            except Exception:
                pass
        try:
            for r in runners:
                asyncio.run_coroutine_threadsafe(r.cleanup(), loop).result(5)
        except Exception:
            pass
        for pr in procs + ([ref.spec_proc] if ref.spec_proc is not None else []):
            pr.terminate()
        fh.close()
        print(f"Log saved: {_LOG_PATH}")


if __name__ == "__main__":
    main()
