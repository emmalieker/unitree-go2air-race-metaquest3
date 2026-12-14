"""
race_link.py - optional race hook for the Quest steering scripts (handheld, head tilt, ...).

What it does
  The race (go2_race_metaquest3.py, the "referee") starts a steering script for each player
  with the environment variable GO2_RACE set. Only then this hook is active; a steering script
  started by hand works exactly as before (load() returns None).
  When active it
    - applies the race's settings to the script's master values (ports, twin address,
      performance preset) before the script derives anything,
    - sends the dog's position, orientation and joint angles to the referee (POSE_HZ),
    - obeys the referee: lock steering (countdown), twin teleport to the start, ghost robot,
      Mac keys 0 / 1 (Damping / Reset) from the race desk,
    - adds the race display (race_hud.js: ready text that fills while you hold, countdown,
      clock, checkpoints, laps, results, back to the race menu) to the script's headset page and
      passes the page's race messages (ready, menu) to the referee.

Adding it to a steering script (about 10 lines, see the handheld / head-tilt scripts):
    race_link = _race_hook()                      # after the twin preset; None = no race
    ... CAMERA_SOURCE None allowed (no camera: race "low" preset uses the 3rd-person view only)
    ... in the steering gate:   if race_link and race_link.locked(): blocked = race_link.LOCK_TEXT
    ... in on_state:            if race_link: race_link.on_state(msg)
    ... state to the page:      if race_link: view = race_link.add_view(view)
    ... page messages:          if race_link and race_link.page_msg(text): continue
    ... page html:              if race_link: html = race_link.inject(html)
    ... mode prompt:            skipped when race_link.approved (the referee asked once)
    ... after connect:          if race_link: race_link.start(loop, conn, ctl.key)

Inputs   : environment GO2_RACE (host:port of the referee), GO2_RACE_PLAYER (0 / 1),
           GO2_RACE_STEERING (name), GO2_RACE_DIR (race repo), GO2_RACE_OVERRIDES (JSON),
           GO2_RACE_APPROVED ("1" = mode approved in the referee terminal).
Outputs  : websocket messages to the referee; rt/twin/ghost + rt/twin/cmd to the twin.
Requires : aiohttp (the steering scripts already use it).

v1.1.0: racing() (between GO and the finish: the scripts block the twin teleport); referee message
        {"recenter": true} (at READY) moves the room-fixed screen in front of the player.
Author: Emma L. D. Lieker, 2026-12-08 (1.1.0: 2026-12-11), Version 1.1.0
"""
import os
import json
import time
import asyncio

# =============================================================================
# MASTER VALUES
# =============================================================================
POSE_HZ        = 20                       # pose messages per second to the referee
RECONNECT_S    = 1.0                      # retry the referee this often
LOCK_TEXT      = "RACE: wait for GO"     # status text while the referee locks steering
TOPIC_LOW      = "rt/lf/lowstate"         # joint angles (for the ghost's legs)
HUD_FILE       = "race_hud.js"            # in GO2_RACE_DIR

# =============================================================================
_ENV = "GO2_RACE"


def load(g):
    """Call once, right after the steering script's twin preset, with globals().
    Returns a Link when the race started this script, else None (nothing changes)."""
    addr = os.environ.get(_ENV)
    if not addr:
        return None
    for k, v in json.loads(os.environ.get("GO2_RACE_OVERRIDES") or "{}").items():
        if k in g:                                         # only values this script has
            g[k] = tuple(v) if isinstance(v, list) and isinstance(g[k], tuple) else v
    import webbrowser                                      # the race has its own desk: no preview tabs
    webbrowser.open = lambda *a, **k: False
    return Link(addr, g)


class Link:
    LOCK_TEXT = LOCK_TEXT

    def __init__(self, addr, g):
        self.addr = addr
        self.k = int(os.environ.get("GO2_RACE_PLAYER", "0") or 0)
        self.steering = os.environ.get("GO2_RACE_STEERING", "?")
        self.approved = os.environ.get("GO2_RACE_APPROVED") == "1"
        self.dir = os.environ.get("GO2_RACE_DIR", os.path.dirname(os.path.abspath(__file__)))
        link = str(g.get("QUEST_LINK", "usb"))
        port = g.get("SERVER_PORT")
        if "WIFI_PORT" in g:                               # handheld style: two ports
            self.urls = {"http": port if link in ("usb", "both") else None,
                         "https": g["WIFI_PORT"] if link in ("wifi", "both") else None}
        else:                                              # head-tilt style: one port, http or https
            self.urls = {"http": port if link == "usb" else None, "https": port if link == "wifi" else None}
        self._view, self._locked = {}, False
        self._recenter = 0                         # referee re-centre requests (added to the page's counter)
        self._pose = self._joints = None
        self._pose_n = self._sent_n = 0
        self.conn = self.keyfn = self.loop = None
        self.ws = None

    # -- called by the steering script --
    def locked(self):
        return self._locked

    def racing(self):
        """True between GO and the finish (the twin teleport is blocked then)."""
        return not self._locked and self._view.get("state") == "running"

    def on_state(self, msg):
        d = msg.get("data", {}) if isinstance(msg, dict) else {}
        if not isinstance(d, dict):
            return
        pos, imu = d.get("position"), d.get("imu_state") or {}
        quat = imu.get("quaternion")
        if pos and quat and len(pos) >= 3 and len(quat) == 4:
            self._pose = ([float(v) for v in pos[:3]], [float(v) for v in quat])
            self._pose_n += 1

    def _on_low(self, msg):
        d = msg.get("data", {}) if isinstance(msg, dict) else {}
        ms = d.get("motor_state") if isinstance(d, dict) else None
        if ms and len(ms) >= 12:
            try:
                self._joints = [float(m["q"]) for m in ms[:12]]
            except (KeyError, TypeError, ValueError):
                pass

    def add_view(self, view):
        """The script's page state + the race display (st.race on the page)."""
        if self._recenter:
            view = dict(view, recenter=(view.get("recenter") or 0) + self._recenter)
        return dict(view, race=self._view) if self._view else view

    def page_msg(self, text):
        """True if the page message was for the race (then the script ignores it)."""
        try:
            d = json.loads(text)
        except (ValueError, TypeError):
            return False
        if not isinstance(d, dict) or "race" not in d:
            return False
        self._send({"page": d["race"]})
        return True

    def inject(self, html):
        try:
            js = open(os.path.join(self.dir, HUD_FILE), encoding="utf-8").read()
        except OSError as e:
            print(f"[race] {HUD_FILE} not found ({e}): no race display")
            return html
        i = html.rfind("</body>")
        return html[:i] + "<script>\n" + js + "\n</script>" + html[i:] if i >= 0 else html + "<script>" + js + "</script>"

    def start(self, loop, conn, keyfn):
        """After the robot / twin connection: subscribe the joints, talk to the referee."""
        self.loop, self.conn, self.keyfn = loop, conn, keyfn
        if conn is not None:
            def sub():
                try:
                    conn.datachannel.pub_sub.subscribe(TOPIC_LOW, self._on_low)
                except Exception as e:                      # joints are optional (ghost legs)
                    print(f"[race] no joint angles: {e!r}")
            loop.call_soon_threadsafe(sub)
        asyncio.run_coroutine_threadsafe(self._run(), loop)

    # -- internal --
    def _send(self, obj):
        ws = self.ws
        if ws is not None and not ws.closed and self.loop is not None:
            asyncio.run_coroutine_threadsafe(ws.send_str(json.dumps(obj)), self.loop)

    def _publish(self, topic, data):
        if self.conn is None:
            return
        try:
            self.conn.datachannel.pub_sub.publish_without_callback(topic, data)
        except Exception as e:
            print(f"[race] publish {topic} failed: {e!r}")

    async def _run(self):
        import aiohttp
        url = (f"http://{self.addr}/link?player={self.k}&steering={self.steering}"
               f"&http={self.urls['http'] or ''}&https={self.urls['https'] or ''}")
        while True:
            try:
                async with aiohttp.ClientSession() as s:
                    async with s.ws_connect(url, heartbeat=2.0) as ws:
                        self.ws = ws
                        sender = asyncio.ensure_future(self._pose_loop(ws))
                        try:
                            async for msg in ws:
                                if msg.type == aiohttp.WSMsgType.TEXT:
                                    self._handle(json.loads(msg.data))
                        finally:
                            sender.cancel()
            except (aiohttp.ClientError, OSError, ValueError):
                pass
            self.ws, self._view, self._locked = None, {}, False
            await asyncio.sleep(RECONNECT_S)

    async def _pose_loop(self, ws):
        while not ws.closed:
            if self._pose is not None and self._pose_n != self._sent_n:
                self._sent_n = self._pose_n
                p, q = self._pose
                await ws.send_str(json.dumps({"pose": {"p": p, "q": q, "j": self._joints}}))
            await asyncio.sleep(1.0 / POSE_HZ)

    def _handle(self, d):
        if "view" in d:
            self._view = d["view"] or {}
        if "lock" in d:
            self._locked = bool(d["lock"])
        if d.get("recenter"):
            self._recenter += 1
        if "twin" in d:                                    # [topic, data]: ghost, teleport (twin only)
            self._publish(d["twin"][0], d["twin"][1])
        if "key" in d and self.keyfn is not None and isinstance(d["key"], str) and len(d["key"]) == 1:
            self.keyfn(d["key"])
