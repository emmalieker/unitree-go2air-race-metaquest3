# Unitree Go2 Air Race (Meta Quest 3): race robot dogs on an oval obstacle track, with the steering of your choice

Players drive a **Unitree Go2 Air** (in the [MuJoCo digital twin](https://github.com/emmalieker/unitree-go2air-digital-twin)) with a **Meta Quest 3** around an oval obstacle track that turns left:

- **Long side 1:** START line → traffic-cone slalom → seesaw.
- **Curve 1:** a 3-wall chicane.
- **Long side 2:** split beam (one ramp up, then a left and a right beam with a gap between them) → turning tube → FINISH line.
- **Curve 2:** back to the start.

A race has 1 to 3 laps. Lap 1 runs from the start line to the finish line; every further lap runs from the finish line round to the finish line. Every obstacle is checked in every lap.

**This repo is the referee.** It runs the race menu, countdown, clock, checkpoints, laps, ghost, records and the Mac desk. It does **not** steer. Each player drives with a standalone steering script, which the referee starts for them:

| steering | repo |
|---|---|
| **HANDHELD** (controller sticks) | [unitree-go2air-control-metaquest3-handheld](https://github.com/emmalieker/unitree-go2air-control-metaquest3-handheld) v1.3.0 or newer |
| **HEAD TILT** (tilt your head, hold the trigger as a clutch) | [unitree-go2air-control-metaquest3-gyro](https://github.com/emmalieker/unitree-go2air-control-metaquest3-gyro) v1.2.0 or newer |

To add a new steering method, add the small race hook (`race_link.py`, see below) to its script and give it one line in `STEERING_SCRIPTS`. The race script does not need to grow.

<img src="docs/attract_wide.gif" width="100%" alt="Two twins racing (time-lapse)">

> **Status:** v2.10.0 (2026-12-17; /show Cancel sends both players back to the race menu; hold left X in the headset = quit to the race menu ("hold X to quit" in red, Japanese below with MENU_LANG); headset views appear on /show under the Player cards once connected; 2.9.0: race menu labels in English and/or Japanese (MENU_LANG); 2.8.4: head tilt keeps the Y button (head-centred / room-fixed screen) and the trigger recentres during the race; 2.8.3: leaderboards show the chosen names (BOARD_NAMES), "Lost" instead of DNF (LOST_LABEL); 2.8.2: projector QR no longer flickers; 2.8.1: a live race ends as soon as the first player finishes (END_AT_FIRST); Windows: race_installer.bat installs or updates everything; 2.8.0: results stay with a NEW RACE button in the headset, NEW RECORD! on the results, winner Dance / loser Damping clip on the projector, single QR card without player colour; 2.7.3: HOW TO PLAY card never overlaps the subtitle on any screen shape; 2.7.2: projector timer cards show the penalty so far in red; projector player views show only the picture (no key line, status strip or black bar); 2.7.1: projector buttons appear on mouse move with DAMPING all first; 2.7.0: each headset remembers its Player 1 / Player 2 choice, so the next scan goes straight to its menu ("switch player" link in the menu, key `x` / **Forget headsets** clears all); small projector buttons with a big DAMPING all; 2.6.0: one QR on the projector opens a Player 1 / Player 2 choice in the headset; head tilt also READY with both triggers; pictograms by default in English, German or Japanese (HOW_LANG), one best-3 board per steering, NEW RECORD! confetti on the projector; 2.4.0: HOW TO PLAY also as photo pictograms; 2.3.2: race menus open only in the Quest Browser, one device per player, projector buttons only on the race computer; 2.3.1: the projector shows QR codes only, no IP address; 2.3.0: projector page /show with spectator view, attract video and no names on screen; Windows setup_go2air.ps1; a lone LIVE player waits 20 s with a countdown, then races the best run; head tilt works over Wi-Fi (needs head tilt 1.2.7); "Anonymous" name for players who skip typing a name, old "player 1" runs shown as Anonymous; clear real-dog vs twin start message; in-VR race menu: choose name, laps, opponent and steering inside VR, no page reload between runs; demo loop; steering locked until GO; COMPUTER opponent). Played live with two Quest 3 headsets over Wi-Fi against the digital twin on a Mac (2026-12-09); the v2.1.0/v2.2.0 changes are tested in the cloud twin with a simulated headset, **not yet with the headsets**. Windows support (`.bat` presets) is **untested on Windows**. Real dogs are untested.

## Quick start (digital twin)

1. Put these sibling folders in `Robotics/`: `unitree-go2air-digital-twin` (v1.11.0 or newer), `unitree-go2air-control-metaquest3-handheld` and `unitree-go2air-control-metaquest3-gyro`.
2. In this folder, run `PYTHON=~/.venvs/go2/bin/python ./run_with_twin.sh` and type `yes`. This approves the steering scripts once for the whole session. The referee starts one twin per player and opens the **race desk** at `http://localhost:8447/race`.
3. **Quest over USB cable:** open `http://localhost:8447` (player 1) or `http://localhost:8457` (player 2) in the Quest browser. This is the **race menu**.
4. Pick your **name**, **laps**, **opponent** and **steering**, then press **READY UP ▶**. The page switches to the steering page. Press its Enter button **once** to go into VR.
5. Steering is **locked** until GO. To get ready, **hold both triggers** (the grips also work) until the text has filled green: your dog jumps back to its start, the screen centres in front of you and you wait (for the other player) until READY? 3-2-1 GO!
6. After the results the headset goes **back to the race menu by itself** (`MENU_AFTER_RUN`), and the name is cleared for the next player (`NAME_RESET_AFTER_RUN`). For a queue: start the script once and pass the headset on. **Click both sticks** to leave a race early.
   Each new run needs one press of Enter on the steering page: browsers only start VR after a click ([WebXR spec](https://immersive-web.github.io/webxr/#dom-xrsystem-requestsession)).

## Quick start (Windows)

Prepared, **not yet tested on Windows**.
1. Install Python 3.13 (python.org) and Git for Windows. Clone this repo, `unitree-go2air-digital-twin` (plus its Menagerie model, see that README), `unitree-go2air-control-metaquest3-handheld` and `unitree-go2air-control-metaquest3-gyro` side by side into one folder, e.g. `Robotics\`.
2. In `Robotics\`: `py -3.13 -m venv .venv`, then `.venv\Scripts\python -m pip install -r unitree-go2air-race-metaquest3\requirements.txt`.
3. In this folder: `run_with_twin.bat`, type `yes`. Windows opens the MuJoCo windows with plain Python (no `mjpython`).
4. **Wi-Fi:** find the laptop's address with `ipconfig` (IPv4 Address; the referee also prints it) and open `https://<laptop IP>:8448` (P1) / `:8458` (P2) in the Quest browsers. The address changes with the network, so check it on the day.
   - Windows Firewall: when Python first asks for network access, allow it on **Private** networks, and set the Wi-Fi network to Private. Or, once, in a terminal opened as administrator:
     `netsh advfirewall firewall add rule name="Go2 race (Quest Wi-Fi)" dir=in action=allow protocol=TCP localport=8448,8458,8472,8482 profile=private`
   - The network must allow device-to-device traffic (no client isolation).
5. **USB cable:** `winget install Google.PlatformTools` for `adb`, plus Meta's Oculus ADB driver for the Quest.

## Race menu

![Race menu](docs/lobby.png)

| row | choices |
|---|---|
| NAME | **Anonymous** first (every player starts as `ANONYMOUS_NAME`, so nobody has to type a name), then names from the records as buttons (newest first, `NAMES_IN_MENU` 12), or **+ new name** (Quest keyboard, max `NAME_MAX_CHARS` 20). The last name is remembered on each headset. |
| LAPS | 1 / 2 / 3 (`LAP_CHOICES`) |
| OPPONENT | **SOLO** = against the clock. **MY BEST** = the ghost of your own best run. **TOP RIVAL** = the ghost of the best run by anyone else (the Computer run when nobody else has one). **COMPUTER** = a simulated run of the twin on autopilot (see below). **LIVE** = the other headset (both players choose LIVE; player 1's laps count). If nobody joins LIVE within `LIVE_WAIT_S` (20 s, countdown on the headset), you race `LIVE_FALLBACK` ("rival" = the best run, the Computer if none) and see "No live opponent joined. You're racing the best run: NAME TIME." An option is greyed out when there is no matching run, or no second player for LIVE. |
| STEERING | HANDHELD / HEAD TILT |

The name **Computer** (any spelling) is reserved for the simulated runs (`COMPUTER_NAME`). The old default names "player 1"/"player 2" stay in the records but are no longer offered (`HIDDEN_NAMES`).

> **Twin or real dogs?** Start with `bash run_with_twin.sh` (Windows: `run_with_twin.bat`) for the digital twin. Started directly (`python go2_race_metaquest3.py`) the race is in **real-dog mode**: no twin starts, and the steering scripts look for the dogs on the network. The start screen says which mode is on.

### In-VR menu (`VR_MENU` True)

After the first **Enter VR** the menu is drawn inside VR, so players pass the headset on without reloading the page.

| control | action |
|---|---|
| either stick up/down | move between rows (NAME, LAPS, OPPONENT, STEERING, READY UP) |
| either stick left/right | change the choice in that row (held: repeats every `MENU_REPEAT_S` 0.25 s) |
| trigger | select (on **+ new name**: opens the letter grid; OK saves the name) |
| both triggers on READY UP | ready; the dog goes back to the start and stays locked until 3-2-1 GO |
| both stick clicks | back to the menu |

Desktop: arrow keys + Enter. Changing **STEERING** swaps the steering script, so the headset needs one more Enter VR click.

![In-VR menu](docs/vr_menu.png) ![Letter grid](docs/vr_keyboard.png)

A ghost is only taken from runs with the **same course, laps and steering**. Names are matched without case ("emma" = "Emma"). DNF runs are never replayed.

## Projector page and spectator view (v2.3.0)

![The oval track in the twin](docs/oval.png)

`python race_launcher.py` (Windows: the **Go2 Race** desktop shortcut from `setup_go2air.ps1`) starts the race with the digital twin. The browser then opens **http://localhost:8447/show**. Put it on the projector and press **F11** for full screen.

| screen | what bystanders see |
|---|---|
| start | looping video of two twins racing (`docs/attract.mp4`), a status card for each side (headset connected, in the menu, READY), how to play, the top 5, and QR codes of the Wi-Fi race menus |
| race | bird's-eye view of both dogs (`race_spectator.py`, follow camera), a timer and progress bar per player, the countdown, and the headset views lower left (Player 1) and lower right (Player 2) |
| results | "Player 1 WINS!", "NEW RECORD!" when a run sets the best time, the top list and a clip of the two dogs (winner dances, loser lies down); stays until both players pressed NEW RACE (or `RESULT_TIMEOUT_S` 120 s), then back to the start screen |

**Data protection:** the projector never shows names. Players appear as "Player 1" and "Player 2", the leaderboard shows "Player" (the Computer keeps its name), and the headset views are drawn with `?anon=1` (names, typed letters and a person's ghost name are hidden). Names stay in the headset and on the race desk (`/race`). `SHOW_NAMES` True turns this off.

Controls appear when you move the mouse: DAMPING all, START now, Cancel, RESET all, **Spectator view** on/off, **Player views** on/off, and Full screen, Forget headsets. They sit small above the title; **DAMPING all** (the e-stop) comes first and is big. Keys: `g`, `r`, `0`, `1`, `s` (spectator), `v` (player views), `f` (full screen), `x` (forget headsets). Switching the spectator view off stops its renderer process, which saves CPU or GPU on a slow laptop. Switching the player views off closes the two mirror streams.

Player 1 stands on the **left** and Player 2 on the **right** (`PLAYER_SIDES`). Label the headsets the same way: a browser on Wi-Fi cannot tell which Quest it is, so the side follows the race menu URL (P1 `:8448`, P2 `:8458`).

| master value | default | meaning |
|---|---|---|
| `OPEN_SHOW` | True | open the projector page at start (`OPEN_DESK` opens the operator desk) |
| `SHOW_NAMES` | False | names on the projector |
| `SPECTATOR_ON` / `SPECTATOR_SIZE` / `SPECTATOR_FPS` | True / 1280x720 / 15 | bird's-eye view |
| `PLAYER_VIEWS_ON` | True | headset views on the projector |
| `PLAYER_SIDES` | ("left", "right") | where Player 1 / Player 2 stand |
| `HOW_STYLE` | "pictos" | HOW TO PLAY card: "pictos", "switch" (every `HOW_SWITCH_S` 10 s) or "text"; key h flips |
| `HOW_LANG` | "en" | projector language: "en", "de", "jp" |
| `BOARD_TOP_N` | 3 | runs per leaderboard (one board per steering) |
| `NEW_RECORD_FX` | True | "NEW RECORD!" + confetti on the projector |
| `HEADSET_ONLY` | True | race menus open only in the Quest Browser (or on the race computer); phones see "Use the headset" |
| `ONE_CONTROLLER` | True | one device per player menu, a second one only watches |
| `SHOW_CONTROLS_LOCAL` | True | START / RESET / DAMPING on `/show` and `/race` work only on the race computer |
| `SHOW_JOIN` | "one" | join cards on the projector: "one" (one QR -> Player 1 / Player 2 buttons in the headset), "qr" (a QR per player, no address), "both", "off" (QR needs `segno`) |
| `JOIN_REMEMBER` | True | the headset's browser remembers its Player 1 / Player 2 tap on the join page; the next scan goes straight to that menu. The buttons come back when nothing is saved (new headset, cleared browser data, laptop IP changed, or after Forget headsets) |
| `JOIN_SWITCH` | True | small "switch player" link at the bottom of the race menu (back to the Player 1 / Player 2 buttons) |
| `FORGET_KEY` | "x" | forget the saved choice of all headsets (terminal, `/race`, **Forget headsets** button on `/show`; kept in `data/join_epoch.txt`) |
| `ATTRACT_VIDEO` | docs/attract.mp4 | start-screen video |

The attract video comes from `make_attract_video.py`. It records two physics twins driven by "human-like" autopilots (speed drift, late steering, own side and own split beam, different strengths) and renders them with the spectator camera as a seamless loop. It also writes `docs/attract.gif`, a 3x time-lapse for this README.

## Result clips (winner Dance, loser Damping)

The projector's results screen plays a pre-rendered clip: the two dogs in the player colours on plain neutral ground (no course in view, so the clips fit any future race), both starting at the same moment: the winner looping the real dog's recorded **Dance**, the loser doing the recorded **Damping** and staying down. Solo, ghost and Computer races use a one-dog clip (Dance if you won or finished solo, Damping if you lost or did not finish). A tie shows no clip.

| Player 1 wins | Player 2 wins |
|:---:|:---:|
| <img src="docs/results/p1_wins.jpg" width="380"> | <img src="docs/results/p2_wins.jpg" width="380"> |

`make_result_clips.py` renders them with the race's own spectator scene from the twin repo's recordings (`data/actions/dance_1.csv`, `damping_1.csv`) into `docs/results/` (6 MP4s, about 8 MB, 1280x720, 30 fps, 26.7 s, no text labels). Both dogs start at `START_S` 0.5 s; the Dance plays twice and the race loops the second cycle from 13.6 s (`clips.json` `loop_from_s`, read at race start), and the Dance blends back to standing so the loop does not jump. Master values: `CLIP_SIZE`, `CLIP_FPS`, `WIN_ACTION`, `LOSE_ACTION`, `START_S`, `BLEND_S`, `DOG_XY_M`, `DOG_GAP_M`, `CAM_DIST_M`, `CAM_ELEV_DEG`, `CAM_HEIGHT_M`, `LABELS`. `RESULT_CLIPS False` in the race turns them off.

## Headsets and how to play (pictograms)

The two Quest 3 sets are colour-coded with tape so players find their side: **Player 1 = blue (left)**, **Player 2 = orange/tan (right)**. Label the headsets and controllers the same way.

| Player 1 (left) | Player 2 (right) |
|:---:|:---:|
| <img src="docs/howto/readme_player1_set.png" width="300"> | <img src="docs/howto/readme_player2_set.png" width="300"> |

The projector page shows these pictograms in its HOW TO PLAY card (`HOW_STYLE "pictos"`; `"switch"` alternates with the text every `HOW_SWITCH_S` 10 s, `"text"` = text only; key `h` flips). The controllers are shown as the player sees them in their hands. `HOW_LANG` = `"en"`, `"de"` or `"jp"` sets the projector language (Player 1/2, Quest, READY and 3-2-1-GO stay as they are). The start screen has one leaderboard per steering (best `BOARD_TOP_N` 3); it updates live, and `NEW_RECORD_FX` shows "NEW RECORD!" with confetti when a run becomes the best of its board.

| | |
|:---:|:---|
| <img src="docs/howto/step1_headset.png" width="260"> | **1** Put on the headset on your side |
| <img src="docs/howto/step2_menu.png" width="260"> | **2** Stick = choose, trigger = select |
| <img src="docs/howto/step3_ready.png" width="260"> | **3** Hold both triggers = READY, then 3 - 2 - 1 - GO |
| <img src="docs/howto/step4_steer.png" width="260"> | **4** Left stick walks, right stick turns |
| <img src="docs/howto/step5_checkpoints.png" width="260"> | **5** A missed obstacle adds `MISSED_PENALTY_S` (5 s) |

Rebuild the pictograms with `python make_pictograms.py` (Pillow; photo cutouts in `docs/howto/photos/`, background removed with [rembg](https://github.com/danielgatis/rembg) BiRefNet).

## Windows setup (all Go2 Air repos)

Download `setup_go2air.ps1` and `setup_go2air.bat` from this repo and double-click the `.bat`. The script:
- installs Python 3.13, Git and adb with winget if they are missing
- clones every Go2 Air repo into `%USERPROFILE%\Robotics` (repos not on GitHub yet are skipped)
- downloads the Go2 model (MuJoCo Menagerie, pinned commit)
- makes one shared `.venv` with every repo's requirements
- adds a firewall rule for the race ports (private networks, asks for admin once)
- puts a **Go2 Race** shortcut on the desktop

Run it again to update. All master values (repos, folder, Python version, options) are at the top of `setup_go2air.ps1`.

## Race rules

| step | what happens |
|---|---|
| ready | hold both triggers (the grips also work; with head tilt the clutch stays locked until GO) for `START_HOLD_S` 1 s. A trigger counts from a **half pull** (value ≥ 0.5). Two small dots (L / R) light up while each side is held. Desktop test: Enter. Mac: key **g** |
| countdown | the dogs go back to their start (twin), **READY? 3-2-1-GO** (`COUNTDOWN_S`), and steering is locked |
| race | the clock starts at GO for everyone. A **LAP n/N** chip shows when there is more than one lap |
| checkpoints | slalom: past each cone on **alternating** sides. Seesaw, beam (either side), tube: through their middle (±`CP_MARGIN_M` 0.10 m). Each missed obstacle in each lap adds `MISSED_PENALTY_S` 5 s. The chicane walls block the way, so the chicane has no checkpoint |
| finish | the dog's **nose** crosses the finish line in the last lap. No finish within `TIMEOUT_PER_LAP_S` 150 s × laps = DNF |
| result | the lower **total** (time + penalties) wins. Banner, top 5, confetti and "NEW RECORD!" for the fastest run when it beats the best time of its laps + steering. The results stay in the headset with a **NEW RACE ▶** button: pull a trigger (from `RESULT_BUTTON_DELAY_S` 1.5 s on) and that headset goes to the race menu. Nobody pressed after `RESULT_TIMEOUT_S` 120 s = back to the menu by itself. `RESULT_WAIT "timer"` = the old behaviour (`RESULT_SHOW_S`, hold = race again) |

![Result on the steering page (desktop test, handheld): checkpoints, clock, top 5 for 1 lap handheld, "hold both triggers = race again"](docs/result.png)

## Records

Both files are plain CSV. You can edit or delete rows by hand; the rank column is rebuilt on the next finish.

- `data/race_rankings.csv`: rank, name, time, seconds, penalties, **laps**, **steering**, opponent, result, course, date_time. Each course + laps + steering group is ranked separately, from the fastest total.
- `data/runs/`: one CSV per run (time, position, heading quaternion, 12 joint angles at 20 Hz) plus the index `runs.csv` (file, name, seconds, raw_seconds, penalties, finished, **laps**, **steering**, course, date_time).

Rows from v1.x have no laps or steering columns. They count as 1 lap, handheld.

**Computer runs** (`computer_runs/`, the only race data in this repo; your `data/` stays private): made by `make_computer_runs.py`, which starts a headless twin and lets an autopilot drive the course (slalom, seesaw, chicane gaps, left split beam, tube) at `CRUISE_MPS` 0.6 / `OBSTACLE_MPS` 0.4 m/s, timed with the twin's simulation clock: 1 lap 1:40, one run per lap count, saved once per steering (the same run). Re-run it after changing the track or the speeds.

## How the steering scripts plug in

```
race menu (Quest) ──> referee ──starts──> steering script (handheld / head tilt), own page on STEER_PORTS
                         ^                     │  race_link.py: pose + joints 20 Hz, "ready", "menu"
                         └── ws://127.0.0.1:8490/link ──┘  referee: race view, lock, teleport, ghost, keys 0/1
```

- The referee starts the chosen script with the environment variables `GO2_RACE=1`, `GO2_RACE_PLAYER`, `GO2_RACE_STEERING`, `GO2_RACE_DIR` and `GO2_RACE_OVERRIDES`. `GO2_RACE_OVERRIDES` carries the ports, the twin address, the mode and the performance values.
- The steering script loads `race_link.py` from this folder (`GO2_RACE_DIR`). The hook locks its steering until GO and adds `race_hud.js` (the race display) to its headset page.
- Without `GO2_RACE`, the steering scripts run exactly as before.

| file | what |
|---|---|
| `go2_race_metaquest3.py` | referee: race menu, rules, records, ghost, desk, launcher |
| `race_link.py` | the hook each steering script loads (WebSocket client to the referee) |
| `race_hud.js` | race display drawn on the steering page (ready text, clock, laps, checkpoints, results) |
| `make_result_clips.py` | renders the results clips in `docs/results/` (winner Dance, loser Damping) |
| `race_world.py` | wrapper that loads the track from the twin repo (`twin_modules/race.py`) |
| `run_with_twin.sh` | twin preset (shim on `PYTHONPATH`, `GO2_TWIN=1`) |

## Race desk and keys

`http://localhost:8447/race` shows the players, START (g), cancel (r), **DAMPING all** (0), **RESET all** (1), the ranking and every player's headset view. The same keys work in the terminal (then Enter), plus `n1 NAME` / `n2 NAME`.

**Keep an independent e-stop:** key `0` = Damping (L2+B) for every dog, key `1` = Reset / Stand up (L2+X).

## Main master values (top of `go2_race_metaquest3.py`)

| value | default | meaning |
|---|---|---|
| `LAP_CHOICES` | (1, 2, 3) | laps offered |
| `DEFAULT_OPPONENT` | `"rival"` | preselected if available, else solo |
| `COUNTDOWN_S`, `TIMEOUT_PER_LAP_S` | 3, 150 | |
| `CHECKPOINTS`, `MISSED_PENALTY_S`, `CP_MARGIN_M` | True, 5.0, 0.10 | |
| `STEERING_SCRIPTS` | handheld, tilt | name → script path (relative = next to this repo) |
| `READY_BUTTONS`, `READY_TEXT` | trigger + grip for both steerings | which buttons mean "ready" |
| `STEERING_PYTHON`, `STEERING_OVERRIDES` | None, {} | Python for the steering scripts (None = the same one), extra master values for them |
| `N_PLAYERS` | 2 | race menus served |
| `QUEST_SERIALS`, `ADB_REFRESH_S` | None, 10 | None = every Quest on USB gets every player's ports (open 8447 for P1, 8457 for P2); repeated every 10 s |
| `LOBBY_PORTS`, `LOBBY_WIFI_PORTS` | (8447, 8457), (8448, 8458) | race menu, USB http / Wi-Fi https |
| `STEER_PORTS` | ((8471, 8472), (8481, 8482)) | steering page per player |
| `LINK_PORT` | 8490 | steering scripts ↔ referee |
| `TWIN_PORTS`, `TWIN_PANEL_PORTS` | (8765, 8775), (8766, 8776) | one twin per player |
| `DEFAULT_MODE` | `"stationary"` | the steering scripts start in this mode. The twin preset sets `"move"` |
| `PERFORMANCE` | `"normal"` | `"low"` = lighter Mac: no MuJoCo windows, 3rd person only, no inset, A/B/X/Y off, chase camera 960×540 @ 12 fps |

The track's own master values (width, curve radius, beam, chicane, ghost alpha) are in the twin repo's `twin_modules/race.py`. Changing them changes the course name, so records and ghosts stay separate per layout.

## Quest link

- **USB cable:** the referee runs `adb reverse` for every player's race menu port **and** steering page port on every Quest plugged in (again every `ADB_REFRESH_S` 10 s, so a Quest plugged in later works too). Then open `http://localhost:8447` (P1) or `:8457` (P2). The menu's top line says whether it is connected to the Mac.
- **Wi-Fi:** open `https://<Mac IP>:8448` / `:8458`, and accept the self-signed certificate of the race menu and of the steering page (`:8472` / `:8482`) once. The router must not isolate clients.

## Real dogs (prepared, untested)

Run `python3 go2_race_metaquest3.py` without the twin and set `DOG_IPS` or `DOG_SERIALS`. The steering scripts then connect to the real dogs. Positions come from each dog's own odometry, zeroed at GO, and they drift. There is no ghost and no teleport.

**Safety:** only in a clear, fenced area, with nobody near the dogs, the physical remote in hand (L2+B) and Mac key `0` ready. Watching a turning video while standing still can cause motion sickness, so stop at the first sign of discomfort.

## Requirements

Python 3.13 recommended. `pip install -r requirements.txt` (pinned; it covers the referee, the twins and the steering scripts in the twin; real dogs also need `unitree_webrtc_connect`). One venv for everything is easiest (`~/.venvs/go2` on the Mac, `Robotics\.venv` on Windows). macOS: `mjpython` (comes with `mujoco`) for the MuJoCo windows; Windows and Linux use plain Python. Windows: `run_with_twin.bat` instead of `run_with_twin.sh`.

## Citation

See `CITATION.cff`.

## License

MIT, see `LICENSE`.
