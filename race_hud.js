// race_hud.js - race display for any Quest steering page (added by race_link.py when the race runs).
// Draws on top of the page's own picture (wraps the page's draw()), reads the controllers of the
// WebXR session, and talks to the race through the page's websocket ({race: {...}}).
// Ready = hold BOTH of the ready buttons (st.race.ready_buttons: "trigger" / "grip") for
// st.race.hold_s: the ready text fills with green letter by letter. Click BOTH sticks = race menu.
// Desktop test: Enter = ready, m = race menu.
// v1.1.0: st.race.menu_now (run over, MENU_AFTER_RUN) sends the headset back to the race menu by itself.
// v1.2.0: st.race.vmenu = the race menu drawn in VR: stick up/down = row, left/right = change, trigger = select
//         (letter grid for a new name); in-VR menu races leave with both sticks without changing page.
// v1.3.0: ?anon=1 (projector mirror, data protection): names drawn as "Player 1"/"Player 2", a person's
//         ghost as "best run", result banner + top list from the anon_* fields, menu names and letters hidden.
// v1.4.0: ?anon=1 also crops the page's top (button/key line and the canvas status strip) for the projector
//         and scales the picture to fill the frame (no black bar below).
// v1.5.0: st.race.new_race: the results stay with a NEW RACE button (a fresh trigger pull, or Enter on the
//         desktop, sends {new_race}); "NEW RECORD!" above the result when the run set the best time.
// v1.6.0 (2026-12-17): menu rows may carry label2 (Japanese under the English label) and go_text (READY UP text).
// v1.7.0 (2026-12-17): hold left X for st.race.quit_s = quit to the race menu ({quit}); st.race.quit_text drawn
//         red at the upper left (fills white while held; not on projector mirrors; quit_text2 = Japanese line
//         below). Desktop test: q.
// Author: Emma L. D. Lieker, 2026-12-08 (1.1.0-1.3.0: 2026-12-11, 1.4.0-1.5.1: 2026-12-14, 1.6.0-1.7.0: 2026-12-17), Version 1.7.0
(function () {
  const BTN = {trigger: 0, grip: 1, stick: 3, x: 4};        // WebXR xr-standard gamepad buttons
  const PULL = 0.5;                                    // a trigger / grip counts as held from half way
  let xr = null, holdT0 = null, sent = false, menuT0 = null, frac = 0, dots = [false, false];
  let confetti = [], seenConfetti = null, trigArmed = false, nrSent = false, quitT0 = null, quitF = 0, quitSent = false;
  if (navigator.xr && navigator.xr.requestSession) {   // remember the session to read the controllers
    const orig = navigator.xr.requestSession.bind(navigator.xr);
    navigator.xr.requestSession = async (...a) => { const s = await orig(...a); xr = s;
      s.addEventListener('end', () => { xr = null; }); return s; };
  }
  const R = () => (typeof st === 'object' && st && st.race) ? st.race : null;
  const rsend = (o) => { if (typeof ws === 'object' && ws && ws.readyState === 1) ws.send(JSON.stringify({race: o})); };
  const MIRRORED = typeof MIRROR !== 'undefined' && MIRROR;
  const ANON = new URLSearchParams(location.search).has('anon');   // projector: no names

  function goMenu() {
    const r = R(); if (!r) return;
    rsend({menu: true});
    if (r.vr_menu) return;                             // in-VR menu: same page, the referee shows the menu
    const port = location.protocol === 'https:' ? r.lobby.https : r.lobby.http;
    const url = location.protocol + '//' + location.hostname + ':' + port + '/';
    if (xr) { const s = xr; s.end().catch(() => {}).finally(() => { location.href = url; }); } else location.href = url;
  }
  document.addEventListener('keydown', (e) => {
    const r0 = R();
    if (!MIRRORED && r0 && r0.vmenu) {                 // desktop test of the in-VR menu: arrows + Enter
      const k = {ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', Enter: 'select'}[e.key];
      if (k) { rsend({nav: k}); e.preventDefault(); } return; }
    if (MIRRORED || e.repeat || !R()) return;
    if (e.key === 'Enter') rsend(r0 && r0.state === 'results' && r0.new_race ? {new_race: true} : {ready: true});
    if (e.key === 'm') goMenu();
    if (e.key === 'q' && r0 && r0.quit_s) rsend({quit: true});
  });

  function input(now) {                                // both ready buttons held / both sticks clicked
    const r = R(); if (!r || MIRRORED || !xr) { frac = 0; return; }
    const pads = {left: null, right: null};
    for (const src of xr.inputSources) if (src.gamepad && (src.handedness in pads)) pads[src.handedness] = src.gamepad;
    const val = (g, i) => (g && g.buttons.length > i) ? Math.max(g.buttons[i].value || 0, g.buttons[i].pressed ? 1 : 0) : 0;
    const names = r.ready_buttons || ['trigger'];
    let both = false; dots = [false, false];
    for (const n of names) { const l = val(pads.left, BTN[n]) >= PULL, rr = val(pads.right, BTN[n]) >= PULL;
      if (n === names[0]) dots = [l, rr]; if (l && rr) both = true; }
    const canReady = (r.state === 'ready' || (r.state === 'results' && !r.new_race)) && !r.ready;
    if (r.state === 'results' && r.new_race) {          // NEW RACE: a fresh pull of either trigger
      const pull = Math.max(val(pads.left, BTN.trigger), val(pads.right, BTN.trigger)) >= PULL;
      if (!pull) trigArmed = !!r.btn_ok;
      else if (trigArmed && !nrSent) { nrSent = true; trigArmed = false; rsend({new_race: true}); }
    } else { trigArmed = false; nrSent = false; }
    if (both && canReady) { if (holdT0 === null) holdT0 = now; frac = Math.min(1, (now - holdT0) / (r.hold_s * 1000));
      if (frac >= 1 && !sent) { rsend({ready: true}); sent = true; } }
    else { holdT0 = null; frac = 0; sent = false; }
    if (r.quit_s && val(pads.left, BTN.x) >= PULL) {    // hold left X = quit to the race menu
      if (quitT0 === null) quitT0 = now; quitF = Math.min(1, (now - quitT0) / (r.quit_s * 1000));
      if (quitF >= 1 && !quitSent) { quitSent = true; rsend({quit: true}); } }
    else { quitT0 = null; quitF = 0; quitSent = false; }
    const clicks = val(pads.left, BTN.stick) >= PULL && val(pads.right, BTN.stick) >= PULL;
    if (clicks && r.state !== 'running' && r.state !== 'countdown') {
      if (menuT0 === null) menuT0 = now; else if (now - menuT0 > 600) { menuT0 = null; goMenu(); } }
    else menuT0 = null;
  }

  function txt(text, x, y, size, color, maxW) {
    ctx.font = `bold ${size}px system-ui,sans-serif`;
    if (maxW) { const w = ctx.measureText(text).width; if (w > maxW) { size = Math.floor(size * maxW / w); ctx.font = `bold ${size}px system-ui,sans-serif`; } }
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    ctx.lineWidth = Math.max(3, size / 6); ctx.strokeStyle = 'rgba(0,0,0,0.85)'; ctx.strokeText(text, x, y);
    ctx.fillStyle = color || '#fff'; ctx.fillText(text, x, y); return size;
  }
  function box(x, y, w, h, a) { ctx.fillStyle = `rgba(0,0,0,${a || 0.6})`; ctx.fillRect(x, y, w, h); }
  function fmt(s) { if (s === null || s === undefined) return '-:--.--'; const m = Math.floor(s / 60), q = s - 60 * m;
    return m + ':' + (q < 10 ? '0' : '') + q.toFixed(2); }
  function fillText(text, x, y, size, f, maxW) {      // grey letters that fill with green from the left
    ctx.font = `bold ${size}px system-ui,sans-serif`;
    let w = ctx.measureText(text).width; if (maxW && w > maxW) { size = Math.floor(size * maxW / w); ctx.font = `bold ${size}px system-ui,sans-serif`; w = ctx.measureText(text).width; }
    txt(text, x, y, size, 'rgba(200,200,200,0.85)');
    if (f > 0) { ctx.save(); ctx.beginPath(); ctx.rect(x - w / 2, y - size, w * f, size * 2); ctx.clip();
      ctx.fillStyle = '#3f3'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, x, y); ctx.restore(); }
  }

  let menuGone = false, lobbyGone = false, navDir = null, navT = 0, navN = 0, trigWas = true;
  function menuInput(r, now) {                         // sticks: direction with repeat; trigger (either hand): select
    if (MIRRORED || !xr) return;
    const pads = [];
    for (const src of xr.inputSources) if (src.gamepad) pads.push(src.gamepad);
    let ax = 0, ay = 0, trig = false;
    for (const g of pads) {
      const x = g.axes.length >= 4 ? g.axes[2] : 0, y = g.axes.length >= 4 ? g.axes[3] : 0;
      if (Math.hypot(x, y) > Math.hypot(ax, ay)) { ax = x; ay = y; }
      if (g.buttons.length > 0 && Math.max(g.buttons[0].value || 0, g.buttons[0].pressed ? 1 : 0) >= PULL) trig = true;
    }
    const dir = Math.max(Math.abs(ax), Math.abs(ay)) < 0.6 ? null :
      Math.abs(ay) >= Math.abs(ax) ? (ay < 0 ? 'up' : 'down') : (ax < 0 ? 'left' : 'right');
    if (dir !== navDir) { navDir = dir; navN = 0; navT = now; if (dir) { rsend({nav: dir}); navN = 1; } }
    else if (dir && now - navT >= (navN === 1 ? 400 : (r.repeat_s || 0.25) * 1000)) { rsend({nav: dir}); navN++; navT = now; }
    if (trig && !trigWas) rsend({nav: 'select'});
    trigWas = trig;
  }
  function drawMenu(r) {
    const W = cv.width, H = cv.height, fs = Math.round(H * 0.045);
    box(W * 0.1, H * 0.06, W * 0.8, H * 0.88, 0.8);
    ctx.fillStyle = r.color; ctx.fillRect(W * 0.1, H * 0.06, W * 0.8, fs * 0.25);
    txt(`Go2 race  ${r.tag}`, W / 2, H * 0.06 + fs * 1.2, Math.round(fs * 1.1), r.color, W * 0.7);
    if (r.kb) {                                        // letter grid
      const k = r.kb, cols = k.cols, cw = W * 0.7 / cols, chh = fs * 1.6, x0 = W * 0.15, y0 = H * 0.06 + fs * 4.8;
      txt('NEW NAME', W / 2, H * 0.06 + fs * 2.6, Math.round(fs * 0.7), '#ccc');
      box(W * 0.2, H * 0.06 + fs * 3.0, W * 0.6, fs * 1.4, 0.9);
      txt((ANON ? '•'.repeat((k.text || '').length) : (k.text || '')) + '_', W / 2, H * 0.06 + fs * 3.7, fs, '#fff', W * 0.56);
      const letters = k.keys.filter(c => c.length === 1), extra = k.keys.filter(c => c.length > 1);
      k.keys.forEach((c, i) => {
        const col = i % cols, rowi = Math.floor(i / cols);
        const isX = c.length > 1, xi = isX ? extra.indexOf(c) : col;
        const w = isX ? W * 0.7 / extra.length : cw, x = x0 + xi * w, y = y0 + (isX ? Math.ceil(letters.length / cols) : rowi) * chh;
        ctx.fillStyle = i === k.i ? r.color : 'rgba(255,255,255,0.12)'; ctx.fillRect(x + 3, y + 3, w - 6, chh - 6);
        txt(c.length === 1 ? (k.upper ? c : c.toLowerCase()) : c, x + w / 2, y + chh / 2, Math.round(fs * (isX ? 0.6 : 0.8)), '#fff', w - 10);
      });
    } else {
      const rh = fs * 2.1, y0 = H * 0.06 + fs * 3.0;
      r.rows.forEach((row, i) => {
        const y = y0 + i * rh, on = i === r.row, go = row.value === 'READY UP';
        if (on) { ctx.fillStyle = go ? 'rgba(40,170,70,0.9)' : 'rgba(255,255,255,0.16)'; ctx.fillRect(W * 0.13, y, W * 0.74, rh - 6); }
        else if (go) { ctx.fillStyle = 'rgba(40,170,70,0.45)'; ctx.fillRect(W * 0.13, y, W * 0.74, rh - 6); }
        if (go) { txt((row.go_text || 'READY UP') + ' ▶', W / 2, y + rh / 2 - 3, Math.round(fs * 1.1), '#fff', W * 0.7); return; }
        if (row.label2) { txt(row.label, W * 0.25, y + rh * 0.28, Math.round(fs * 0.62), '#bbb', W * 0.2);   // English
                          txt(row.label2, W * 0.25, y + rh * 0.62, Math.round(fs * 0.62), '#bbb', W * 0.2); }  // Japanese below
        else txt(row.label, W * 0.25, y + rh * 0.42, Math.round(fs * 0.7), '#bbb', W * 0.2);
        const val = ANON && row.anon !== undefined ? row.anon : row.value, sub = ANON && row.anon_sub !== undefined ? row.anon_sub : row.sub;
        txt((on && row.lr ? '◀  ' : '') + val + (on && row.lr ? '  ▶' : ''), W * 0.6, y + rh * 0.38, fs, '#fff', W * 0.45);
        if (sub) txt(sub, W * 0.6, y + rh * 0.78, Math.round(fs * 0.5), '#ccc', W * 0.45);
      });
    }
    const hy = H * 0.94 - fs * 1.0;
    if (r.error) txt(r.error, W / 2, hy - fs * 1.1, Math.round(fs * 0.6), '#f66', W * 0.76);
    else if (r.status) txt(r.status, W / 2, hy - fs * 1.1, Math.round(fs * 0.6), '#ffd23f', W * 0.76);
    txt(r.kb ? 'stick = move   trigger = type   OK = save' : 'stick up/down = choose   left/right = change   trigger = select',
        W / 2, hy, Math.round(fs * 0.55), '#ddd', W * 0.76);
  }
  function hud() {
    const r = R(); if (!r) return;
    if (r.vmenu) {                                     // the race menu inside VR
      if (r.auto_lobby && !MIRRORED && !lobbyGone) {   // other steering: its page via the race menu page
        lobbyGone = true; const port = location.protocol === 'https:' ? r.lobby.https : r.lobby.http;
        const url = location.protocol + '//' + location.hostname + ':' + port + '/';
        if (xr) { const s = xr; s.end().catch(() => {}).finally(() => { location.href = url; }); } else location.href = url;
      }
      menuInput(r, performance.now()); drawMenu(r); return;
    }
    trigWas = true;                                    // a trigger held when the menu opens is not a click
    if (r.menu_now) {                                  // run over: back to the race menu (the next player's turn)
      if (MIRRORED) { txt('back at the race menu', cv.width / 2, cv.height / 2, Math.round(cv.height * 0.05), '#fff'); return; }
      if (!menuGone) { menuGone = true; goMenu(); }
      return;
    }
    const W = cv.width, H = cv.height, fs = Math.round(H * 0.04), top = fs * 1.8 + 8;
    input(performance.now());
    // name + clock (top left)
    const bw = Math.round(W * 0.30), bh = Math.round(fs * 2.6);
    box(8, top, bw, bh); ctx.fillStyle = r.color; ctx.fillRect(8, top, 8, bh);
    txt(ANON ? (r.anon_name || r.tag) : `${r.tag} ${r.name}`, 8 + bw / 2, top + fs * 0.7, Math.round(fs * 0.8), '#fff', bw - 24);
    const clock = r.total !== null ? r.total : r.t;
    txt(r.dnf ? 'Lost' : fmt(clock), 8 + bw / 2, top + fs * 1.85, Math.round(fs * 1.2), r.total !== null ? '#7f7' : '#fff', bw - 24);
    if (r.quit_s && r.quit_text && !ANON) {             // "hold X to quit" (+ Japanese line): red, right of the name box
      const qs = Math.round(fs * 0.75), qx = 8 + bw + 14;
      [r.quit_text, r.quit_text2].filter(Boolean).forEach((t, i) => { const qy = top + fs * 0.7 + i * qs * 1.25;
        ctx.font = `bold ${qs}px system-ui,sans-serif`; const qw = ctx.measureText(t).width;
        ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
        ctx.lineWidth = Math.max(3, qs / 6); ctx.strokeStyle = 'rgba(0,0,0,0.85)'; ctx.strokeText(t, qx, qy);
        ctx.fillStyle = '#ff3030'; ctx.fillText(t, qx, qy);
        if (quitF > 0) { ctx.save(); ctx.beginPath(); ctx.rect(qx, qy - qs, qw * quitF, qs * 2); ctx.clip();
          ctx.fillStyle = '#fff'; ctx.fillText(t, qx, qy); ctx.restore(); } }); }
    if (r.pen) txt(`+${r.pen.toFixed(0)} s penalty`, 8 + bw / 2, top + bh + fs * 0.5, Math.round(fs * 0.6), '#f88', bw);
    // lap chip + checkpoint chips
    let cx = 8; const cy = top + bh + fs * 1.1, ch = Math.round(fs * 1.1);
    const chip = (t, col) => { ctx.font = `bold ${Math.round(fs * 0.55)}px system-ui,sans-serif`;
      const w = ctx.measureText(t).width + fs * 1.4; ctx.fillStyle = col; ctx.fillRect(cx, cy, w, ch);
      txt(t, cx + w / 2, cy + ch / 2, Math.round(fs * 0.55), '#fff', w - 6); cx += w + 6; };
    if (r.lap && r.lap[1] > 1) chip(`LAP ${r.lap[0]}/${r.lap[1]}`, 'rgba(40,90,200,0.85)');
    for (const [n, s] of (r.cps || []))
      chip((s === true ? '✓ ' : s === false ? '✗ ' : '') + n,
           s === true ? 'rgba(30,160,60,0.85)' : s === false ? 'rgba(190,30,30,0.85)' : 'rgba(0,0,0,0.55)');
    // progress bars (bottom left)
    const pw = Math.round(W * 0.42), px = 12, py = H - Math.round(H * 0.12);
    const bar = (y, f, color, t) => { box(px, y, pw, fs * 0.9, 0.55); ctx.fillStyle = color;
      ctx.fillRect(px, y, Math.max(4, pw * f), fs * 0.9); txt(t, px + pw / 2, y + fs * 0.45, Math.round(fs * 0.55), '#fff', pw - 8); };
    bar(py, r.frac || 0, r.color, `YOU  ${Math.round((r.frac || 0) * 100)}%`);
    if (r.opp) bar(py + fs * 1.05, r.opp.frac || 0, r.opp.color,
      `${ANON ? (r.opp.anon || 'opponent') : r.opp.name}  ${r.opp.total !== null ? fmt(r.opp.total) : r.opp.dnf ? 'Lost' : Math.round((r.opp.frac || 0) * 100) + '%'}`);
    // centre
    if (r.state === 'countdown' && r.count !== null) {
      txt('READY?', W / 2, H * 0.36, Math.round(H * 0.16), '#fff');
      txt(String(r.count), W / 2, H * 0.58, Math.round(H * 0.2), '#ffd23f');
    } else if (r.go) txt('GO!', W / 2, H * 0.42, Math.round(H * 0.25), '#3f3');
    else if (r.state === 'ready' || (r.state === 'results' && r.again)) {
      const y = r.state === 'results' ? H * 0.74 : H * 0.55;
      if (r.ready) { txt('✓ READY', W / 2, y, Math.round(fs * 2.2), '#3f3');
        if (r.hint) txt(r.hint, W / 2, y + fs * 1.8, Math.round(fs * 0.9), '#fff', W * 0.8); }
      else { const again = r.state === 'results', big = Math.round(fs * (again ? 1.1 : 1.7));
        box(W * 0.12, y - big * 0.9, W * 0.76, big * 1.8, 0.55);
        fillText(again ? r.hold_text + ' = RACE AGAIN' : r.hold_text, W / 2, y, big, frac, W * 0.72);
        const dy = y + big * 0.9 + fs * 0.8, rr = fs * 0.35;                      // L / R: does the page see each button?
        [[-1, dots[0], 'L'], [1, dots[1], 'R']].forEach(([sx, on, t]) => {
          ctx.beginPath(); ctx.arc(W / 2 + sx * fs * 1.2, dy, rr, 0, 2 * Math.PI);
          ctx.fillStyle = on ? '#3f3' : 'rgba(120,120,120,0.8)'; ctx.fill();
          txt(t, W / 2 + sx * fs * 2.1, dy, Math.round(fs * 0.6), '#ddd'); });
        if (r.hint) txt(r.hint, W / 2, dy + fs * 1.2, Math.round(fs * 0.7), '#ddd', W * 0.8); }
    }
    if (r.state === 'results' && r.new_race) {         // NEW RACE button
      const bw = W * 0.42, bh = fs * 2.4, bx = W / 2 - bw / 2, by = H * 0.76 - bh / 2;
      ctx.fillStyle = r.btn_ok ? 'rgba(40,170,70,0.92)' : 'rgba(90,90,90,0.8)'; ctx.fillRect(bx, by, bw, bh);
      ctx.lineWidth = Math.max(2, fs * 0.12); ctx.strokeStyle = '#fff'; ctx.strokeRect(bx, by, bw, bh);
      txt('NEW RACE ▶', W / 2, by + bh / 2, Math.round(fs * 1.3), '#fff', bw - 20);
      txt(r.btn_ok ? 'pull a trigger' : '...', W / 2, by + bh + fs * 0.7, Math.round(fs * 0.6), '#ddd', bw); }
    if (r.state === 'results') {
      const banner = ANON ? r.anon_banner : r.banner, top = ANON ? r.anon_top : r.top;
      if (r.record) txt('NEW RECORD!', W / 2, H * 0.22 - fs * 1.0, Math.round(fs * 1.5), '#ffd23f', W * 0.7);
      if (banner) { const [big, small] = banner;
        box(W * 0.15, H * 0.22, W * 0.7, fs * 4.2, 0.7);
        txt(big, W / 2, H * 0.22 + fs * 1.6, Math.round(fs * 2.2), big.includes('WIN') ? '#ffd23f' : '#fff', W * 0.66);
        if (small) txt(small, W / 2, H * 0.22 + fs * 3.4, fs, '#fff', W * 0.66); }
      if (top && top.length) { const y0 = H * 0.22 + fs * 4.6, rh = fs * 1.1, tw = W * 0.44;
        box(W / 2 - tw / 2, y0, tw, rh * (top.length + 1) + 8, 0.7);
        txt(`TOP ${top.length}  ${r.group || ''}`, W / 2, y0 + rh * 0.6, Math.round(fs * 0.7), '#fff', tw - 10);
        top.forEach((q, i) => txt(`${q[0]}.  ${q[1]}   ${q[2]}`, W / 2, y0 + rh * (i + 1.6), Math.round(fs * 0.7),
                                    q[3] ? '#ffd23f' : '#fff', tw - 10)); }
    }
    if (r.state !== 'running' && r.state !== 'countdown')
      txt('click BOTH sticks = race menu', W - W * 0.16, top + fs * 0.4, Math.round(fs * 0.55), '#ccc', W * 0.3);
    // confetti
    if (seenConfetti === null) seenConfetti = r.confetti;
    if (r.confetti !== seenConfetti) { seenConfetti = r.confetti;
      const cols = ['#ff6b0d', '#7a33b8', '#26cc4d', '#f2d926', '#3388f2', '#f24d8c'], t0 = performance.now();
      for (let i = 0; i < 160; i++) confetti.push({x: W * Math.random(), y: -H * 0.3 * Math.random(), vx: (Math.random() - 0.5) * 2,
        vy: 1 + 2.5 * Math.random(), a: Math.random() * 6, va: (Math.random() - 0.5) * 0.3, c: cols[i % cols.length], t0}); }
    const tn = performance.now();
    confetti = confetti.filter(p => tn - p.t0 < (r.confetti_s || 4) * 1000);
    for (const p of confetti) { p.x += p.vx * H / 500; p.y += p.vy * H / 500; p.a += p.va;
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.a); ctx.fillStyle = p.c; ctx.fillRect(-H / 100, -H / 160, H / 50, H / 80); ctx.restore(); }
    if (r.msg) txt(r.msg, W / 2, H - fs * 0.5, Math.round(fs * 0.6), '#ddd', W * 0.5);
  }

  if (ANON) {                                          // projector mirror: picture only, no key line / status strip
    const STRIP = 0.072;                               // the page's status strip = fs * 1.8 = H * 0.04 * 1.8
    const css = document.createElement('style');
    css.textContent = '#bar{display:none!important}body{overflow:hidden}';
    document.head.appendChild(css);
    const crop = () => { const c = document.getElementById('c');   // fill the frame: no black bars left
      if (!c || !c.width || !c.height) return;
      const a = c.width / c.height, vw = innerWidth, vh = innerHeight;
      const h = Math.ceil(Math.max(vh / (1 - STRIP), vw / a)), w = Math.ceil(h * a);
      Object.assign(c.style, {maxWidth: 'none', width: w + 'px', height: h + 'px',
        marginTop: (-Math.round(h * STRIP)) + 'px', marginLeft: (-Math.round((w - vw) / 2)) + 'px'}); };
    window.addEventListener('resize', crop); setInterval(crop, 1000); crop();
  }

  const base = draw;                                   // the page's own picture first, then the race on top
  draw = function () { base(); try { hud(); } catch (e) { console.error('race hud', e); } };
})();
