"""
race_spectator.py - bird's-eye view of the Quest race for a projector (both dogs + ghost).

What it does
  Draws the race track with BOTH players' dogs (player colours) and the replay ghost from
  an angled bird's-eye camera. It runs no physics: the race script sends the poses it
  already has (20 per second) and this script only places the bodies and renders, so the
  players' own twins keep their full speed. Labels say "Player 1" / "Player 2", never names.
  Used two ways:
    - live: go2_race_metaquest3.py starts it (projector page /show, toggle SPECTATOR ON/OFF);
      it reads poses from the race (ws /spectator-ws) and serves MJPEG at
      http://127.0.0.1:PORT/stream.mjpg (+ /frame.jpg).
    - offline: make_attract_video.py imports Spectator and renders recorded runs to video.

Run (normally started by the race):
  python race_spectator.py --port 8496 --link 127.0.0.1:8447
Inputs   : poses {"p": [frame|null, frame|null], "ghost": frame|null}, frame = {x,y,z,quat,q}.
Outputs  : JPEG frames (MJPEG stream) of size SIZE at up to FPS.
Requires : mujoco, numpy, opencv-python, aiohttp; the twin repo next to this one (race track, Go2 model).
Limits   : the seesaw angle and tube spin are drawn from the dogs' positions (no physics).

Author: Emma L. D. Lieker, 2026-12-11, Version 1.0.0
"""

# =============================================================================
# MASTER VALUES  (edit only this block)
# =============================================================================
SIZE           = (1280, 720)        # spectator image (px)
FPS            = 15                 # frames per second sent to the projector page
JPEG_QUALITY   = 80
CAM_AZIMUTH_DEG   = 235             # angled bird's-eye: looking across the oval from the start corner
CAM_ELEVATION_DEG = -38             # down-angle (-90 = straight down)
CAM_MARGIN     = 1.08               # >1 = a little space around the track
CAM_MODE       = "follow"           # "follow" = zooms in on the dogs (broadcast style) | "whole" = whole track always
FOLLOW_MIN_DIST_M = 5.5             # follow: camera distance when the dogs are close together
FOLLOW_SPREAD_GAIN = 1.3            # follow: extra distance per metre between the dogs
FOLLOW_SMOOTH_S = 0.8               # follow: camera glide time constant
LABELS         = ("Player 1", "Player 2")   # shown above the dogs (data protection: never names)
LABEL_SCALE    = 0.8                # label text size
PLAYER_ALPHA   = 1.0                # player dogs drawn solid in their colour
GHOST_ALPHA    = 0.35               # replay ghost see-through
SEESAW_RATE    = 1.2                # rad/s the drawn seesaw may tip
TUBE_SPIN_RAD_S = 0.2               # same as the twin
POSE_TIMEOUT_S = 2.0                # a dog with no pose for this long is hidden
START_SPREAD_M = 0.35               # both twins start on the same spot: draw P1 inside / P2 outside near the start
START_SPREAD_FADE_M = 4.0           # ... fading to the true line over this distance
SHADOWS        = False              # MuJoCo shadows stripe the far floor at this camera angle
# =============================================================================

import argparse
import asyncio
import json
import math
import os
import sys
import time

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import race_world as W                                # noqa: E402  (finds the twin repo)
import mujoco                                         # noqa: E402
import cv2                                            # noqa: E402
from twin_modules import race as RM                   # noqa: E402
from twin_modules import common as C                  # noqa: E402

_TWIN_DIR = W._TWIN
_SCENE = os.path.join(_TWIN_DIR, "mujoco_menagerie", "unitree_go2", "scene.xml")
_LEGS = [f"{leg}_{part}_joint" for leg in RM._LEG_ORDER for part in RM._PARTS]
_STAND = [0.0, 0.9, -1.8] * 4
_L = W.layout()


def _add_dog(spec, prefix, rgb, alpha):
    """A Go2 copy (no motors, no contacts) painted one colour, parked below the floor."""
    child = mujoco.MjSpec.from_file(os.path.join(spec.modelfiledir or "", "go2.xml"))
    for item in list(child.keys) + list(child.actuators) + list(child.sensors):
        child.delete(item)
    base = spec.worldbody.add_frame(pos=[0, 0, 0]).attach_body(child.body("base"), prefix, "")
    base.pos = [0, 0, -3.0]
    for g in base.find_all(mujoco.mjtObj.mjOBJ_GEOM):
        g.contype, g.conaffinity = 0, 0
        if g.group == 2:                               # visual meshes
            dark = g.rgba[0] < 0.3                     # keep the dark parts dark (feet, joints)
            g.material = ""
            g.rgba = [*(np.array(rgb) * (0.35 if dark else 1.0)), alpha]
        else:
            g.rgba = [0, 0, 0, 0]
            g.group = 5


class Spectator:
    """Kinematic scene: race track + two player dogs + ghost; render(frames) -> BGR image."""

    def __init__(self, size=SIZE):
        spec = mujoco.MjSpec.from_file(_SCENE)
        w, h = size
        spec.visual.global_.offwidth = max(w, spec.visual.global_.offwidth)
        spec.visual.global_.offheight = max(h, spec.visual.global_.offheight)
        robot = C.robot_info("go2")
        RM.build(spec, robot, lane=1)                  # track + the race module's ghost (= replay ghost)
        for k in range(2):
            _add_dog(spec, f"p{k + 1}_", RM.PLAYER_RGB[k], PLAYER_ALPHA)
        self.m = m = spec.compile()
        self.d = mujoco.MjData(m)
        self.world = RM.World(m, robot, collide=False)
        self.world.show(self.d)
        self.world.reset(self.d)
        self.world._ghost_alpha(0.0)
        self.d.qpos[2] = -5.0                          # the scene's own dog: parked below the floor

        def body(prefix):
            b = m.body(prefix + "base").id
            return (m.jnt_qposadr[m.body_jntadr[b]],
                    [m.jnt_qposadr[m.joint(prefix + j).id] for j in _LEGS])
        self.dogs = [body("p1_"), body("p2_"), body("ghost_")]
        self.g_geoms = self.world.g_geoms
        self.see_q, self.tube_q = self.world.see_q, self.world.tube_q
        self.see = float(self.d.qpos[self.see_q])
        self.r = mujoco.Renderer(m, height=h, width=w)
        self.r.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = SHADOWS
        self.size = size
        self.cam = mujoco.MjvCamera()
        self.cam.type = mujoco.mjtCamera.mjCAMERA_FREE
        pts = np.array([W.pose_at(s, 0)[:2] for s in np.linspace(0, _L["lap_m"], 120)])
        lo, hi = pts.min(0) - _L["half_width"], pts.max(0) + _L["half_width"]
        self.cam.lookat[:] = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0.2]
        self.cam.azimuth, self.cam.elevation = CAM_AZIMUTH_DEG, CAM_ELEVATION_DEG
        span = max(hi[0] - lo[0], (hi[1] - lo[1]) * w / h)
        fovy = math.radians(m.vis.global_.fovy)
        self.cam.distance = CAM_MARGIN * span / 2 / math.tan(fovy / 2) * h / w * 1.25
        self.whole = (np.array(self.cam.lookat), float(self.cam.distance))
        self.t0 = time.monotonic()
        self.last = time.monotonic()

    def _spread(self, k, f):
        """Near the start line both dogs share one spot: shift Player 1 inside and Player 2 outside."""
        if f is None or k > 1 or not START_SPREAD_M:
            return f
        s, d = W.to_track(f["x"], f["y"])[:2]
        ds = (s - _L["start_s"]) % _L["lap_m"]
        if ds > START_SPREAD_FADE_M and ds < _L["lap_m"] - 1.0:
            return f
        a = 1.0 if ds >= _L["lap_m"] - 1.0 else 1.0 - ds / START_SPREAD_FADE_M
        x0, y0, _ = W.pose_at(s, d)
        x1, y1, _ = W.pose_at(s, d + (START_SPREAD_M if k == 0 else -START_SPREAD_M) * a)
        return dict(f, x=f["x"] + x1 - x0, y=f["y"] + y1 - y0)

    def _place(self, k, f):
        qa, ja = self.dogs[k]
        if f is None:
            self.d.qpos[qa:qa + 3] = (0.0, 0.0, -3.0)
            return
        self.d.qpos[qa:qa + 3] = (f["x"], f["y"], f.get("z", 0.3))
        q = np.array(f.get("quat") or [1, 0, 0, 0], float)
        self.d.qpos[qa + 3:qa + 7] = q / (np.linalg.norm(q) or 1.0)
        self.d.qpos[ja] = f.get("q") or _STAND

    def _seesaw(self, frames, dt):
        """Board down at the end where the furthest dog on it is (no physics here)."""
        s0, mid, s2 = _L["seesaw"]
        want = -RM._SEESAW_TILT
        for f in frames:
            if f is None:
                continue
            s, dside = W.to_track(f["x"], f["y"])[:2] if hasattr(W, "to_track") else (None, None)
            if s is not None and s0 <= s % _L["lap_m"] <= s2 and abs(dside) < _L["seesaw_half_w"] + 0.2 \
                    and s % _L["lap_m"] > mid:
                want = RM._SEESAW_TILT
        step = SEESAW_RATE * dt
        self.see += max(-step, min(step, want - self.see))
        self.d.qpos[self.see_q] = self.see

    def _follow(self, frames, dt):
        """Glide the camera towards the dogs (CAM_MODE "follow"); whole track when nobody races."""
        look, dist = self.whole
        if CAM_MODE == "follow" and frames:
            xy = np.array([[f["x"], f["y"]] for f in frames])
            spread = float(np.max(np.linalg.norm(xy - xy.mean(0), axis=1))) * 2 if len(xy) > 1 else 0.0
            look = np.array([*xy.mean(0), 0.3])
            dist = min(self.whole[1], FOLLOW_MIN_DIST_M + FOLLOW_SPREAD_GAIN * spread)
        a = 1.0 - math.exp(-dt / max(1e-3, FOLLOW_SMOOTH_S)) if dt > 0 else 1.0
        self.cam.lookat[:] = np.array(self.cam.lookat) + (look - np.array(self.cam.lookat)) * a
        self.cam.distance += (dist - self.cam.distance) * a

    def label_px(self, f):
        """Pixel position of a point above a dog (for the 2D label) or None."""
        scn = self.r.scene
        cam = scn.camera[0]
        pos, fwd, up = np.array(cam.pos), np.array(cam.forward), np.array(cam.up)
        right = np.cross(fwd, up)
        v = np.array([f["x"], f["y"], f.get("z", 0.3) + 0.45]) - pos
        z = v @ fwd
        if z <= 1e-3:
            return None
        n = cam.frustum_near
        x = (v @ right) / z * n
        y = (v @ up) / z * n
        w, h = self.size
        cx = cam.frustum_center
        half_w = (cam.frustum_top - cam.frustum_bottom) / 2 * w / h
        px = (x - cx + half_w) / (2 * half_w) * w
        py = (cam.frustum_top - y) / (cam.frustum_top - cam.frustum_bottom) * h
        return int(px), int(py)

    def render(self, players, ghost=None, t=None):
        """players: [frame|None, frame|None]; ghost: frame|None; t = clock for offline video -> BGR image."""
        now = time.monotonic() if t is None else self.t0 + t
        dt, self.last = max(0.0, min(0.2, now - self.last)), now
        players = [self._spread(k, players[k] if k < len(players) else None) for k in range(2)]
        for k in range(2):
            self._place(k, players[k])
        self._place(2, ghost)
        self.m.geom_rgba[self.g_geoms, 3] = GHOST_ALPHA if ghost is not None else 0.0
        self._seesaw(list(players) + [ghost], dt)
        self.d.qpos[self.tube_q] = (now - self.t0) * TUBE_SPIN_RAD_S
        self._follow([f for f in list(players) + [ghost] if f is not None], dt)
        mujoco.mj_kinematics(self.m, self.d)
        mujoco.mj_camlight(self.m, self.d)
        self.r.update_scene(self.d, self.cam)
        img = cv2.cvtColor(self.r.render(), cv2.COLOR_RGB2BGR)
        for k in range(2):
            f = players[k] if k < len(players) else None
            p = self.label_px(f) if f is not None else None
            if p:
                col = tuple(int(c * 255) for c in RM.PLAYER_RGB[k][::-1])
                txt, fs = LABELS[k], LABEL_SCALE * self.size[1] / 720
                (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, fs, 2)
                x0, y0 = p[0] - tw // 2, p[1] - 10
                cv2.rectangle(img, (x0 - 8, y0 - th - 8), (x0 + tw + 8, y0 + 8), (20, 20, 20), -1)
                cv2.rectangle(img, (x0 - 8, y0 - th - 8), (x0 + tw + 8, y0 + 8), col, 2)
                cv2.putText(img, txt, (x0, y0), cv2.FONT_HERSHEY_SIMPLEX, fs, (255, 255, 255), 2, cv2.LINE_AA)
        return img


# =============================================================================
# Live mode: poses from the race (ws), MJPEG out
# =============================================================================
def main():
    from aiohttp import web, ClientSession
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8496)
    ap.add_argument("--link", default="127.0.0.1:8447")
    ap.add_argument("--fps", type=float, default=FPS)
    ap.add_argument("--size", default=f"{SIZE[0]},{SIZE[1]}")
    a = ap.parse_args()
    size = tuple(int(v) for v in a.size.split(","))[:2]
    state = {"p": [None, None], "ghost": None, "t": 0.0, "jpg": None, "n": 0}

    def renderer():
        """Own thread: the OpenGL context must stay on the thread that made it."""
        spec = Spectator(size)
        while True:
            t = time.monotonic()
            fresh = t - state["t"] < POSE_TIMEOUT_S
            img = spec.render(state["p"] if fresh else [None, None], state["ghost"] if fresh else None)
            ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
            if ok:
                state["jpg"], state["n"] = buf.tobytes(), state["n"] + 1
            time.sleep(max(0.0, 1.0 / a.fps - (time.monotonic() - t)))

    async def poses():
        while True:
            try:
                async with ClientSession() as s, s.ws_connect(f"http://{a.link}/spectator-ws") as ws:
                    async for msg in ws:
                        d = json.loads(msg.data)
                        state.update(p=d.get("p", [None, None]), ghost=d.get("ghost"), t=time.monotonic())
            except Exception:
                await asyncio.sleep(1.0)

    async def frame(_req):
        return web.Response(body=state["jpg"] or b"", content_type="image/jpeg",
                            headers={"Cache-Control": "no-store", "Access-Control-Allow-Origin": "*"})

    async def stream(req):
        resp = web.StreamResponse(headers={"Content-Type": "multipart/x-mixed-replace; boundary=frame",
                                           "Cache-Control": "no-store", "Access-Control-Allow-Origin": "*"})
        await resp.prepare(req)
        seen = -1
        try:
            while True:
                if state["n"] != seen and state["jpg"]:
                    seen = state["n"]
                    await resp.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: " +
                                     str(len(state["jpg"])).encode() + b"\r\n\r\n" + state["jpg"] + b"\r\n")
                await asyncio.sleep(0.02)
        except (ConnectionResetError, asyncio.CancelledError):
            pass
        return resp

    async def start():
        app = web.Application()
        app.router.add_get("/frame.jpg", frame)
        app.router.add_get("/stream.mjpg", stream)
        runner = web.AppRunner(app)
        await runner.setup()
        await web.TCPSite(runner, "127.0.0.1", a.port).start()
        print(f"spectator view: http://127.0.0.1:{a.port}/stream.mjpg  (poses from {a.link})", flush=True)
        await poses()

    import threading
    threading.Thread(target=renderer, daemon=True).start()
    try:
        asyncio.run(start())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
