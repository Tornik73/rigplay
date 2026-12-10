// RigPlay layout editor: add, edit, move and delete apps, pages and tiles on the phone,
// then save them to config.json on the PC. Also imports and exports game presets.
//
// Loaded after the main script in index.html and builds on its globals
// (cfg, app, pages, render, renderHome, build, appIcon, COLORS, I, svg, el, ...).
// How to use: Home → Customize (or long-press the app name above the tabs).
(() => {
"use strict";

// ---------------------------------------------------------------- styles
document.head.appendChild(Object.assign(document.createElement("style"), { textContent: `
  :root { --blue:#0a84ff; --sep:rgba(84,84,88,.55); --fill:rgba(118,118,128,.24); --card:#2c2c2e; }
  body.editing .dock { opacity:.35; pointer-events:none; transition:opacity .3s; }
  body.editing.at-home .seg { display:flex; }
  body.editing .seg { min-height:38px; }

  /* toolbar */
  .ed-bar { display:flex; align-items:center; gap:6px; width:100%; min-width:0; }
  .ed-bar .grow { flex:1; }
  .ed-tabs { display:flex; gap:6px; overflow-x:auto; scrollbar-width:none; min-width:0; touch-action:pan-x; }
  .ed-tabs::-webkit-scrollbar { display:none; }
  .ed-pill { flex:none; display:flex; align-items:center; gap:6px; padding:7px 16px; border-radius:999px; font-size:clamp(12px, 3.6vh, 16px);
             font-weight:600; background:rgba(255,255,255,.1); color:var(--dim); white-space:nowrap; transition:background .15s, color .15s, transform .15s var(--spring); }
  .ed-pill svg { width:1.15em; height:1.15em; }
  .ed-pill.on { background:#fff; color:#000; }
  .ed-pill.on::after { content:""; width:.42em; height:.42em; margin-left:2px; border-right:2px solid; border-bottom:2px solid; transform:rotate(45deg) translateY(-30%); opacity:.5; }
  .ed-pill.primary { background:var(--blue); color:#fff; }
  .ed-pill.ghost { background:none; color:#fff; }
  .ed-pill.ed-support { color:var(--dim); font-weight:500; }
  .ed-pill.ed-support svg { color:#ff5e5b; }
  .ed-pill.round { padding:7px 9px; }
  .ed-pill:active { transform:scale(.93); }
  .ed-name { display:flex; align-items:center; gap:8px; font-size:clamp(15px, 4.6vh, 22px); font-weight:700; padding:2px 6px 2px 2px; border-radius:12px; flex:none; }
  .ed-name .app { width:clamp(26px, 6.5vh, 34px); box-shadow:none; }
  .ed-name .app::after, .ed-name .app .lbl { display:none; }
  .ed-name:active { background:rgba(255,255,255,.1); }

  /* jiggle mode */
  .ed-cell { position:relative; min-height:0; min-width:0; }
  .ed-wob { position:absolute; inset:0; animation:edJig .32s ease-in-out infinite alternate; }
  .ed-cell.tilecell .tile { position:absolute; inset:0; }
  @keyframes edJig { from { transform:rotate(-.55deg); } to { transform:rotate(.55deg); } }
  .hicon.ed-cell .ed-wob { position:relative; inset:auto; display:flex; flex-direction:column; align-items:center; gap:6cqh; animation-duration:.26s; }
  @keyframes edJigBig { from { transform:rotate(-1.6deg); } to { transform:rotate(1.6deg); } }
  .hicon.ed-cell .ed-wob { animation-name:edJigBig; }
  .ed-cell.lift { z-index:5; }
  .ed-cell.lift .ed-wob { animation:none; transform:scale(1.07); filter:drop-shadow(0 16px 26px rgba(0,0,0,.6)); transition:transform .25s var(--spring); }
  .ed-cell.lift .ed-x { opacity:0; }
  .ed-cell.bye { transition:transform .25s var(--ease), opacity .2s; transform:scale(.2) !important; opacity:0; }
  .ed-cell.pop .ed-wob { animation:edPop .5s var(--spring), edJig .32s ease-in-out .5s infinite alternate; }
  .hicon.ed-cell.pop .ed-wob { animation:edPop .5s var(--spring), edJigBig .26s ease-in-out .5s infinite alternate; }
  @keyframes edPop { from { transform:scale(.3); opacity:0; } to { transform:none; opacity:1; } }
  .ed-x { position:absolute; top:-7px; left:-7px; z-index:3; width:26px; height:26px; border-radius:50%; display:grid; place-items:center;
          background:rgba(72,72,76,.97); box-shadow:0 2px 8px rgba(0,0,0,.5); animation:edBadge .4s var(--spring) both; transition:opacity .15s; }
  .ed-x svg { width:15px; height:15px; stroke-width:3; }
  .hicon .ed-x { top:-4px; left:calc(50% - min(31cqh, 32cqw) - 8px); }
  @keyframes edBadge { from { transform:scale(0); } }
  .ed-add { border:2px dashed rgba(255,255,255,.25); background:rgba(255,255,255,.04) !important; display:grid; place-items:center; color:var(--dim);
            border-radius:var(--radius); position:absolute; inset:0; transition:background .15s, transform .15s var(--spring); }
  .ed-add:active { background:rgba(255,255,255,.12) !important; transform:scale(.97); }
  .ed-add > div { display:flex; flex-direction:column; align-items:center; gap:6px; font-weight:600; font-size:clamp(12px, 3.4vh, 16px); }
  .ed-add svg { width:clamp(22px, 7vh, 34px); height:clamp(22px, 7vh, 34px); }
  .hicon .ed-add { position:relative; inset:auto; width:min(62cqh, 64cqw); aspect-ratio:1; border-radius:24%; }
  .ed-empty { grid-column:1 / -1; display:grid; place-items:center; color:var(--faint); font-size:15px; }

  /* sheets (iOS grouped form) */
  .ed-scrim { position:fixed; inset:0; z-index:20; display:flex; align-items:center; justify-content:center; padding:10px;
              background:rgba(0,0,0,.5); opacity:0; transition:opacity .25s var(--ease); }
  .ed-scrim.on { opacity:1; }
  .ed-sheet { width:min(620px, 100%); max-height:100%; display:flex; flex-direction:column; border-radius:22px; overflow:hidden;
              background:rgba(28,28,30,.97); backdrop-filter:blur(30px); box-shadow:0 30px 90px rgba(0,0,0,.7);
              transform:translateY(46px) scale(.95); opacity:0; transition:transform .5s var(--spring), opacity .25s var(--ease); }
  .ed-scrim.on .ed-sheet { transform:none; opacity:1; }
  .ed-scrim.alert .ed-sheet { width:min(300px, 100%); text-align:center; }
  .ed-head { flex:none; display:grid; grid-template-columns:1fr auto 1fr; align-items:center; padding:12px 16px; border-bottom:.5px solid var(--sep); }
  .ed-head b { font-size:17px; font-weight:600; }
  .ed-head span { font-size:17px; color:var(--blue); }
  .ed-head span:last-child { text-align:right; font-weight:600; }
  .ed-head span:active { opacity:.5; }
  .ed-body { overflow:auto; padding:2px 16px 18px; touch-action:pan-x pan-y; overscroll-behavior:contain; }
  .ed-gt { margin:18px 0 6px 16px; font-size:13px; color:rgba(235,235,245,.6); text-transform:uppercase; letter-spacing:.02em; }
  .ed-foot { margin:6px 16px 0; font-size:13px; color:rgba(235,235,245,.6); line-height:1.35; }
  .ed-card { background:var(--card); border-radius:12px; overflow:hidden; }
  .ed-row { display:flex; align-items:center; gap:12px; min-height:46px; padding:6px 16px; font-size:16px; }
  .ed-row + .ed-row { box-shadow:inset 0 .5px 0 var(--sep); }
  .ed-row > label { flex:none; }
  .ed-row .val { margin-left:auto; color:var(--dim); }
  .ed-sheet input { flex:1; min-width:0; background:none; border:0; outline:none; color:#fff; font:inherit; text-align:right;
                    user-select:text; -webkit-user-select:text; }
  .ed-sheet input::placeholder { color:rgba(235,235,245,.3); }
  .ed-sheet input.bad { color:#ff453a; }
  .ed-act { justify-content:center; color:var(--blue); }
  .ed-act.danger { color:#ff453a; }
  .ed-act:active, .ed-list:active { background:rgba(255,255,255,.08); }
  .ed-list .sub2 { font-size:13px; color:var(--dim); margin-top:2px; }
  .ed-list .app { width:38px; flex:none; box-shadow:none; }
  .ed-list .app::after { display:none; }
  .ed-list .chev { margin-left:auto; width:9px; height:9px; border-right:2px solid var(--faint); border-top:2px solid var(--faint); transform:rotate(45deg); flex:none; }
  .ed-seg { display:flex; flex:1; padding:2px; border-radius:9px; background:var(--fill); }
  .ed-seg div { flex:1; padding:6px 4px; text-align:center; border-radius:7px; font-size:13px; font-weight:600; transition:background .2s, box-shadow .2s; }
  .ed-seg div.on { background:#636366; box-shadow:0 3px 8px rgba(0,0,0,.25); }
  .ed-sw { margin-left:auto; flex:none; position:relative; width:51px; height:31px; border-radius:16px; background:var(--fill); transition:background .25s; }
  .ed-sw::after { content:""; position:absolute; top:2px; left:2px; width:27px; height:27px; border-radius:50%; background:#fff;
                  box-shadow:0 3px 8px rgba(0,0,0,.3); transition:transform .3s var(--spring); }
  .ed-sw.on { background:#30d158; }
  .ed-sw.on::after { transform:translateX(20px); }
  .ed-step { margin-left:auto; display:flex; align-items:center; gap:14px; }
  .ed-step b { min-width:22px; text-align:center; font-variant-numeric:tabular-nums; }
  .ed-step i { width:44px; height:30px; display:grid; place-items:center; border-radius:8px; background:var(--fill); font-style:normal; }
  .ed-step i:active { background:#636366; }
  .ed-step i svg { width:16px; height:16px; }
  .ed-colors { display:flex; flex-wrap:wrap; gap:12px; padding:12px 16px; }
  .ed-colors i { width:32px; height:32px; border-radius:50%; background:var(--c); transition:transform .25s var(--spring), box-shadow .2s; }
  .ed-colors i.on { box-shadow:0 0 0 3px var(--card), 0 0 0 5px var(--c); transform:scale(.9); }
  .ed-icons { display:grid; grid-template-columns:repeat(auto-fill, minmax(44px, 1fr)); gap:8px; padding:12px; }
  .ed-icons i { aspect-ratio:1; display:grid; place-items:center; border-radius:11px; background:var(--fill); color:#fff; transition:background .15s, transform .2s var(--spring); }
  .ed-icons i svg { width:58%; height:58%; }
  .ed-icons i.big svg { width:100%; height:100%; }
  .ed-icons i.on { background:var(--blue); transform:scale(1.06); }
  .ed-test { flex:none; padding:5px 12px; border-radius:999px; background:var(--fill); color:var(--blue); font-size:14px; font-weight:600; }
  .ed-test:active, .ed-test.hit { background:var(--blue); color:#fff; }
  .ed-err { margin:14px 0 0; padding:10px 14px; border-radius:12px; background:rgba(255,69,58,.16); color:#ff6961; font-size:14px; line-height:1.35; }
  .ed-err:empty { display:none; }
  .ed-shake { animation:edShake .4s; }
  @keyframes edShake { 20%, 60% { transform:translateX(-8px); } 40%, 80% { transform:translateX(8px); } }
  .ed-alert-msg { padding:18px 16px 16px; }
  .ed-alert-msg b { display:block; font-size:17px; margin-bottom:4px; }
  .ed-alert-msg div { font-size:13px; color:rgba(235,235,245,.75); line-height:1.35; }
  .ed-alert-btns { display:flex; border-top:.5px solid var(--sep); }
  .ed-alert-btns span { flex:1; padding:12px; color:var(--blue); font-size:17px; }
  .ed-alert-btns span + span { border-left:.5px solid var(--sep); font-weight:600; }
  .ed-alert-btns span.danger { color:#ff453a; }
  .ed-alert-btns span:active { background:rgba(255,255,255,.08); }

  .ed-toast { position:fixed; left:50%; top:12px; z-index:30; display:flex; align-items:center; gap:8px; padding:10px 18px; border-radius:999px;
              background:rgba(44,44,48,.96); backdrop-filter:blur(20px); box-shadow:0 10px 30px rgba(0,0,0,.5); font-size:15px; font-weight:600;
              transform:translate(-50%, -80px); transition:transform .5s var(--spring); }
  .ed-toast.on { transform:translate(-50%, 0); }
  .ed-toast svg { width:18px; height:18px; color:#30d158; stroke-width:3; }
  @media (prefers-reduced-motion: reduce) { .ed-wob { animation:none !important; } }
`}));

// ---------------------------------------------------------------- helpers
const EI = {
  pencil:  '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13.5 6.5l4 4"/>',
  share:   '<path d="M12 3v12M7.5 7.5L12 3l4.5 4.5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/>',
  install: '<path d="M12 3v12M7.5 10.5L12 15l4.5-4.5"/><path d="M5 15v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4"/>',
  history: '<path d="M3.5 12a8.5 8.5 0 1 0 2.5-6"/><path d="M3 4v4h4"/><path d="M12 8v4.5l3 2"/>',
  check:   '<path d="M5 12.5l4.5 4.5L19 7"/>',
  heart:   '<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.6 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/>',
};
const esvg = n => `<svg viewBox="0 0 24 24">${EI[n]}</svg>`;
const clone = o => JSON.parse(JSON.stringify(o));
const COLOR_NAMES = Object.keys(COLORS);
const TILE_ICONS = Object.keys(I).filter(k => !["back", "plus", "minus", "grid", "expand", "server", "wifi"].includes(k));
const TYPES = [["button", "Button"], ["toggle", "Switch"], ["encoder", "− / +"], ["volume", "Volume"], ["nowplaying", "Music"]];
const ED = { on: false, mode: "home", draft: null, app: 0, page: 0, dirty: false };
let KEYS = null;

function stripIds(apps) {
  const a = clone(apps);
  a.forEach(x => x.pages.forEach(p => p.controls.forEach(c => delete c.id)));
  return a;
}
const uids = new WeakMap(); let uidN = 0;
const uid = o => { if (!uids.has(o)) uids.set(o, ++uidN); return uids.get(o); };

async function api(method, url, body) {
  const r = await fetch(url, { method, headers: body ? { "Content-Type": "application/json" } : {},
                               body: body ? JSON.stringify(body) : undefined, cache: "no-store" });
  let j = {};
  try { j = await r.json(); } catch {}
  if (!r.ok || j.ok === false) throw new Error(j.error || `The PC answered ${r.status}`);
  return j;
}
function loadKeys() {
  if (KEYS) return;
  api("GET", "/api/keys").then(j => { KEYS = new Set([...j.keys, ...j.media]); }).catch(() => {});
}
const keyOk = k => !k || !KEYS || k.toLowerCase().replace(/\s/g, "").split("+").every(p => KEYS.has(p));
const uniqueName = (name, except) => {
  const taken = new Set(ED.draft.filter(a => a !== except).map(a => a.name.toLowerCase()));
  if (!taken.has(name.toLowerCase())) return name;
  for (let n = 2; ; n++) if (!taken.has(`${name} ${n}`.toLowerCase())) return `${name} ${n}`;
};
const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "preset";

// macro text <-> list:  "esc, 500, down*6, enter"
function macroText(m) {
  const out = [];
  for (let i = 0; i < (m || []).length; ) {
    let n = 1;
    while (typeof m[i] === "string" && m[i + n] === m[i]) n++;
    out.push(n > 1 ? `${m[i]}*${n}` : String(m[i])); i += n;
  }
  return out.join(", ");
}
function parseMacro(text) {
  const steps = [];
  for (const raw of text.split(",").map(s => s.trim()).filter(Boolean)) {
    if (/^\d+$/.test(raw)) { steps.push(+raw); continue; }
    const m = raw.match(/^(.+?)\s*[*x×]\s*(\d+)$/);
    const key = (m ? m[1] : raw).toLowerCase().replace(/\s/g, "");
    if (!keyOk(key)) throw new Error(`Macro: unknown key "${key}"`);
    for (let i = 0; i < (m ? Math.min(+m[2], 30) : 1); i++) steps.push(key);
  }
  return steps;
}

// rects are in screen space; the page may be turned 90° (portrait), so convert to local space
const toLocal = (dx, dy) => rotated() ? [dy, -dx] : [dx, dy];
function flip(container, mutate) {
  const before = new Map();
  container.querySelectorAll("[data-k]").forEach(n => before.set(n.dataset.k, n.getBoundingClientRect()));
  mutate();
  container.querySelectorAll("[data-k]").forEach(n => {
    const b = before.get(n.dataset.k); if (!b || n.classList.contains("lift")) return;
    const a = n.getBoundingClientRect();
    const [x, y] = toLocal(b.left - a.left, b.top - a.top);
    if (!x && !y) return;
    n.style.transition = "none"; n.style.transform = `translate(${x}px, ${y}px)`;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      n.style.transition = "transform .38s var(--spring)"; n.style.transform = "";
    }));
  });
}

function toast(text) {
  const t = el("div", "ed-toast", esvg("check")); t.append(text);
  document.body.appendChild(t);
  requestAnimationFrame(() => requestAnimationFrame(() => t.classList.add("on")));
  setTimeout(() => { t.classList.remove("on"); setTimeout(() => t.remove(), 500); }, 2200);
}

// tap = press and release without moving; drag = move past a few pixels
function pressable(node, { tap, drag, longpress }) {
  let pid = null, x0, y0, moved, lp;
  node.addEventListener("pointerdown", e => {
    if (pid !== null || e.edClaimed) return;   // an inner control already took this touch
    e.edClaimed = true;
    pid = e.pointerId; x0 = e.clientX; y0 = e.clientY; moved = false;
    try { node.setPointerCapture(pid); } catch {}
    if (longpress) lp = setTimeout(() => { lp = null; moved = true; buzz(20); longpress(); }, 550);
  });
  node.addEventListener("pointermove", e => {
    if (e.pointerId !== pid) return;
    if (!moved && Math.hypot(e.clientX - x0, e.clientY - y0) > 10) {
      moved = true; clearTimeout(lp);
      if (drag) drag.start(e);
    }
    if (moved && drag && drag.active) drag.move(e);
  });
  const end = e => {
    if (e.pointerId !== pid) return;
    pid = null; clearTimeout(lp);
    if (drag && drag.active) drag.end(e);
    else if (!moved && e.type === "pointerup" && tap) tap(e);
  };
  ["pointerup", "pointercancel"].forEach(t => node.addEventListener(t, end));
}

// drag to reorder inside a container: items carry data-k; onDrop gets the new key order
function reorder(cell, container, onDrop) {
  const d = { active: false };
  let grab, last = null, quiet = 0;
  const follow = e => {           // the lifted item sticks to the finger
    cell.style.transition = "none"; cell.style.transform = "";
    const r = cell.getBoundingClientRect();
    const [x, y] = toLocal(e.clientX - grab[0] - r.left, e.clientY - grab[1] - r.top);
    cell.style.transform = `translate(${x}px, ${y}px)`;
  };
  d.start = e => {
    const r = cell.getBoundingClientRect();
    grab = [e.clientX - r.left, e.clientY - r.top]; last = null;
    d.active = true; cell.classList.add("lift"); buzz(12);
  };
  d.move = e => {
    follow(e);
    const over = document.elementsFromPoint(e.clientX, e.clientY)
      .map(n => n.closest && n.closest("[data-k]")).find(n => n && n !== cell && container.contains(n));
    if (!over || over === last || over.classList.contains("ed-fixed") || performance.now() < quiet) return;
    last = over; quiet = performance.now() + 220;    // let the others slide before the next swap
    const all = [...container.querySelectorAll("[data-k]")];
    const after = all.indexOf(over) > all.indexOf(cell);
    flip(container, () => over.parentNode.insertBefore(cell, after ? over.nextSibling : over));
    follow(e); buzz(6);
  };
  d.end = () => {
    d.active = false;
    const keys = [...container.querySelectorAll("[data-k]")].map(n => n.dataset.k).filter(k => k !== "add");
    cell.style.transition = "transform .35s var(--spring)"; cell.style.transform = "";
    setTimeout(() => { cell.classList.remove("lift"); onDrop(keys); }, 260);
  };
  return d;
}
const byKeys = (list, keys) => keys.map(k => list.find(o => String(uid(o)) === k)).filter(Boolean);
const touch = () => { ED.dirty = true; };

// ---------------------------------------------------------------- sheets
function sheet({ title, done = "Done", cancel = "Cancel", body, onDone, alert }) {
  const scrim = el("div", "ed-scrim" + (alert ? " alert" : ""));
  const card = el("div", "ed-sheet");
  scrim.appendChild(card);
  const close = () => { scrim.classList.remove("on"); setTimeout(() => scrim.remove(), 300); };
  if (!alert) {
    const head = el("div", "ed-head");
    const c = el("span"); c.textContent = cancel || ""; const t = el("b"); t.textContent = title;
    const d = el("span"); d.textContent = done || "";
    head.append(c, t, d); card.appendChild(head);
    pressable(c, { tap: close });
    const err = el("div", "ed-err");
    pressable(d, { tap: async () => {
      try { if (onDone && (await onDone()) === false) return; close(); }
      catch (e) { err.textContent = e.message; card.classList.remove("ed-shake"); void card.offsetWidth; card.classList.add("ed-shake"); buzz([20, 40, 20]); }
    } });
    const b = el("div", "ed-body"); card.appendChild(b);
    const fill = () => { b.innerHTML = ""; b.appendChild(err); body(b, fill, close); };
    fill();
  } else body(card, null, close);
  pressable(scrim, { tap: e => { if (e.target === scrim && !alert) close(); } });
  document.body.appendChild(scrim);
  requestAnimationFrame(() => requestAnimationFrame(() => scrim.classList.add("on")));
  return close;
}
function confirmBox(title, msg, ok, onOk, danger = true) {
  sheet({ alert: true, body: (card, _, close) => {
    card.innerHTML = `<div class="ed-alert-msg"><b></b><div></div></div><div class="ed-alert-btns"><span>Cancel</span><span></span></div>`;
    card.querySelector("b").textContent = title; card.querySelector(".ed-alert-msg div").textContent = msg;
    const [no, yes] = card.querySelectorAll(".ed-alert-btns span");
    yes.textContent = ok; if (danger) yes.classList.add("danger");
    pressable(no, { tap: close }); pressable(yes, { tap: () => { close(); onOk(); } });
  } });
}
const info = (title, msg) => sheet({ alert: true, body: (card, _, close) => {
  card.innerHTML = `<div class="ed-alert-msg"><b></b><div></div></div><div class="ed-alert-btns"><span>OK</span></div>`;
  card.querySelector("b").textContent = title; card.querySelector(".ed-alert-msg div").textContent = msg;
  pressable(card.querySelector(".ed-alert-btns span"), { tap: close });
} });

// form building blocks
function group(parent, title, foot) {
  if (title) parent.appendChild(el("div", "ed-gt")).textContent = title;
  const c = parent.appendChild(el("div", "ed-card"));
  if (foot) parent.appendChild(el("div", "ed-foot")).textContent = foot;
  return c;
}
function row(g, label) {
  const r = g.appendChild(el("div", "ed-row"));
  if (label) r.appendChild(el("label")).textContent = label;
  return r;
}
function text(g, label, value, set, ph, check) {
  const r = row(g, label), i = r.appendChild(el("input"));
  i.value = value ?? ""; i.placeholder = ph || ""; i.spellcheck = false; i.autocapitalize = "off";
  i.oninput = () => { set(i.value); if (check) i.classList.toggle("bad", !check(i.value)); };
  if (check) i.classList.toggle("bad", !check(i.value));
  return r;
}
function keyField(g, label, value, set) {
  const r = text(g, label, value, v => set(v.trim().toLowerCase()), "e.g. num7, shift+i", keyOk);
  const i = r.querySelector("input"); i.setAttribute("list", "ed-keys");
  if (!document.getElementById("ed-keys") && KEYS) {
    const dl = document.body.appendChild(el("datalist")); dl.id = "ed-keys";
    [...KEYS].forEach(k => dl.appendChild(Object.assign(document.createElement("option"), { value: k })));
  }
  const t = r.appendChild(el("div", "ed-test")); t.textContent = "Test";
  pressable(t, { tap: () => {
    const k = i.value.trim().toLowerCase();
    if (!k || !keyOk(k)) { buzz([20, 40, 20]); return; }
    send({ t: "test", key: k }); buzz(15); t.classList.add("hit"); setTimeout(() => t.classList.remove("hit"), 250);
  } });
}
function seg(g, label, options, value, set) {
  const r = row(g, label), s = r.appendChild(el("div", "ed-seg"));
  options.forEach(([v, name]) => {
    const o = s.appendChild(el("div", v === value ? "on" : "")); o.textContent = name;
    pressable(o, { tap: () => { s.querySelectorAll("div").forEach(x => x.classList.toggle("on", x === o)); buzz(8); set(v); } });
  });
}
function sw(g, label, value, set) {
  const r = row(g, label), s = r.appendChild(el("div", "ed-sw" + (value ? " on" : "")));
  pressable(r, { tap: () => { s.classList.toggle("on"); buzz(10); set(s.classList.contains("on")); } });
}
function stepper(g, label, value, min, max, set, step = 1) {
  const r = row(g, label), s = r.appendChild(el("div", "ed-step"));
  s.innerHTML = `<i>${svg("minus")}</i><b>${value}</b><i>${svg("plus")}</i>`;
  const [m, v, p] = s.children;
  const go = d => { value = Math.min(max, Math.max(min, value + d * step)); v.textContent = value; buzz(8); set(value); };
  pressable(m, { tap: () => go(-1) }); pressable(p, { tap: () => go(+1) });
}
function colors(g, value, set) {
  const w = g.appendChild(el("div", "ed-colors"));
  COLOR_NAMES.forEach(n => {
    const d = w.appendChild(el("i", n === value ? "on" : "")); d.style.setProperty("--c", COLORS[n]);
    pressable(d, { tap: () => { w.querySelectorAll("i").forEach(x => x.classList.toggle("on", x === d)); buzz(8); set(n); } });
  });
}
function icons(g, list, value, set) {
  const w = g.appendChild(el("div", "ed-icons"));
  list.forEach(n => {
    const d = w.appendChild(el("i", (n === value ? "on" : "") + (n === "rally" ? " big" : ""), n === "rally" ? RALLY_ICON : svg(n)));
    pressable(d, { tap: () => { w.querySelectorAll("i").forEach(x => x.classList.toggle("on", x === d)); buzz(8); set(n); } });
  });
}
function action(g, label, fn, danger) {
  const r = row(g); r.classList.add("ed-act"); if (danger) r.classList.add("danger");
  r.textContent = label; pressable(r, { tap: fn });
}

// ---------------------------------------------------------------- tile editor
function tileSheet(page, idx) {
  const isNew = idx == null;
  const c = isNew ? { type: "button", label: "", color: "blue" } : clone(page.controls[idx]);
  let macroMode = !!(c.macro && c.macro.length), macroStr = macroText(c.macro);
  const vjoy = cfg.backend === "vjoy";
  loadKeys();
  sheet({
    title: isNew ? "New Tile" : (c.label || "Tile"), done: isNew ? "Add" : "Done",
    body(b, refill, close) {
      const g = group(b);
      seg(g, null, TYPES, c.type, v => {
        const keep = { label: c.label, color: c.color, icon: c.icon, span: c.span, rows: c.rows };
        Object.keys(c).forEach(k => delete c[k]); Object.assign(c, keep, { type: v });
        if (v === "nowplaying") { c.span = 2; c.rows = 2; delete c.label; }
        else if (c.span === 2 && c.rows === 2) { delete c.span; delete c.rows; }
        if (v === "volume") c.target = "master";
        macroMode = false; macroStr = ""; refill();
      });
      if (c.type !== "nowplaying") text(g, "Name", c.label, v => { c.label = v; }, "Shown on the tile");

      if (c.type === "button" || c.type === "toggle") {
        const k = group(b, "Action", c.type === "button" ? (macroMode
          ? "Keys and pauses in ms, separated by commas. key*6 repeats a key: esc, 500, down*6, 250, enter"
          : "Press Test while the game waits for a key binding.") : "Each tap sends the key once and flips the switch on the phone.");
        if (c.type === "button") seg(k, null, [["key", "Key"], ["macro", "Macro"]], macroMode ? "macro" : "key", v => { macroMode = v === "macro"; refill(); });
        if (macroMode) {
          text(k, "Steps", macroStr, v => { macroStr = v; }, "esc, 500, down*6, enter");
          stepper(k, "Key hold (ms)", c.hold_ms ?? 60, 0, 500, v => { c.hold_ms = v; }, 10);
          stepper(k, "Gap between keys (ms)", c.gap_ms ?? 120, 0, 1000, v => { c.gap_ms = v; }, 10);
        } else {
          keyField(k, "Key", c.key, v => { c.key = v; });
          if (vjoy) text(k, "vJoy button", c.btn, v => { c.btn = v === "" ? undefined : +v; }, "optional", v => v === "" || (+v >= 1 && +v <= 128));
        }
        const o = group(b, "Options");
        if (c.type === "button") sw(o, "Engine start style", c.style === "start", v => { c.style = v ? "start" : undefined; });
        sw(o, "Confirm with a second tap", !!c.guard, v => { c.guard = v || undefined; });
      }
      if (c.type === "encoder") {
        const k = group(b, "Keys");
        keyField(k, "−", c.key_minus, v => { c.key_minus = v; });
        keyField(k, "+", c.key_plus, v => { c.key_plus = v; });
        if (vjoy) {
          text(k, "vJoy −", c.btn_minus, v => { c.btn_minus = v === "" ? undefined : +v; }, "optional");
          text(k, "vJoy +", c.btn_plus, v => { c.btn_plus = v === "" ? undefined : +v; }, "optional");
        }
        sw(group(b), "Repeat while held", !!c.repeat, v => { c.repeat = v || undefined; });
      }
      if (c.type === "volume") {
        const k = group(b, "Controls", c.target === "master" ? "Windows master volume."
          : "Program names or parts of them, separated by commas. Run python mixer.py on the PC to list programs with sound.");
        seg(k, null, [["master", "Whole PC"], ["apps", "Programs"]], c.target === "master" ? "master" : "apps", v => {
          if (v === "master") { c.target = "master"; delete c.apps; } else { delete c.target; c.apps = c.apps || []; }
          refill();
        });
        if (c.target !== "master")
          text(k, "Programs", (c.apps || []).join(", "), v => { c.apps = v.split(/[,\s]+/).filter(Boolean); }, "chrome.exe, spotify");
      }

      const look = group(b, "Look");
      if (c.type !== "nowplaying" && c.style !== "start") {
        colors(look, colorOf(c), v => { c.color = v; });
        icons(look, TILE_ICONS, iconOf(c), v => { c.icon = v; });
      }
      const size = group(b, "Size");
      stepper(size, "Width", c.span || (c.type === "nowplaying" ? 2 : 1), 1, Math.max(1, page.cols || 3), v => { c.span = v; });
      stepper(size, "Height", c.rows || 1, 1, 3, v => { c.rows = v; });

      if (!isNew) {
        const a = group(b);
        action(a, "Duplicate Tile", () => {
          close(); page.controls.splice(idx + 1, 0, clone(page.controls[idx])); touch(); ED.popKey = idx + 1; render();
        });
        action(a, "Delete Tile", () => { close(); removeTile(page, idx); }, true);
      }
    },
    onDone() {
      if (c.type !== "nowplaying" && !(c.label || "").trim()) throw new Error("Give the tile a name.");
      if (c.type === "button" && macroMode) {
        const steps = parseMacro(macroStr);
        if (!steps.some(s => typeof s === "string")) throw new Error("The macro needs at least one key.");
        c.macro = steps; delete c.key; delete c.btn;
      } else { delete c.macro; delete c.hold_ms; delete c.gap_ms; }
      for (const f of ["key", "key_minus", "key_plus"]) {
        if (c[f] && !keyOk(c[f])) throw new Error(`Unknown key "${c[f]}". Use names like a, num7, f5, enter, shift+i.`);
        if (c[f] === "") delete c[f];
      }
      if ((c.type === "button" && !c.macro || c.type === "toggle") && !c.key && c.btn == null) throw new Error("Set a key for this tile.");
      if (c.type === "encoder" && (!(c.key_minus || c.btn_minus) || !(c.key_plus || c.btn_plus))) throw new Error("Set keys for − and +.");
      if (c.type === "volume" && c.target !== "master" && !(c.apps || []).length) throw new Error("Add at least one program name.");
      if (c.span === 1 && c.type !== "nowplaying") delete c.span;
      if (c.rows === 1) delete c.rows;
      Object.keys(c).forEach(k => c[k] === undefined && delete c[k]);
      if (isNew) { page.controls.push(c); ED.popKey = page.controls.length - 1; }
      else page.controls[idx] = c;
      touch(); render();
    },
  });
}
function removeTile(page, idx) {
  const cell = document.querySelector(`#grid [data-k="${uid(page.controls[idx])}"]`);
  buzz(15);
  const go = () => { page.controls.splice(idx, 1); touch(); flip($("grid"), () => render()); };
  if (cell) { cell.classList.add("bye"); setTimeout(go, 200); } else go();
}

// ---------------------------------------------------------------- page and app editors
function pageSheet(A, pi) {
  const p = clone(A.pages[pi]);
  sheet({ title: "Page", body(b, refill, close) {
    const g = group(b);
    text(g, "Name", p.name, v => { p.name = v; }, "Page name");
    stepper(g, "Columns", p.cols || 3, 1, 6, v => { p.cols = v; });
    const m = group(b, "Order");
    if (pi > 0) action(m, "Move Left", () => { close(); [A.pages[pi - 1], A.pages[pi]] = [A.pages[pi], A.pages[pi - 1]]; ED.page = pi - 1; touch(); render(); });
    if (pi < A.pages.length - 1) action(m, "Move Right", () => { close(); [A.pages[pi + 1], A.pages[pi]] = [A.pages[pi], A.pages[pi + 1]]; ED.page = pi + 1; touch(); render(); });
    action(m, "Duplicate Page", () => {
      close(); const cp = clone(A.pages[pi]); cp.name = `${cp.name} copy`.slice(0, 30);
      A.pages.splice(pi + 1, 0, cp); ED.page = pi + 1; touch(); render();
    });
    if (A.pages.length > 1) action(group(b), "Delete Page", () => {
      confirmBox(`Delete "${A.pages[pi].name}"?`, `Its ${A.pages[pi].controls.length} tiles will be removed.`, "Delete", () => {
        close(); A.pages.splice(pi, 1); ED.page = Math.max(0, pi - 1); touch(); render();
      });
    }, true);
  }, onDone() {
    if (!p.name.trim()) throw new Error("Give the page a name.");
    A.pages[pi].name = p.name.trim(); A.pages[pi].cols = p.cols || 3; touch(); render();
  } });
}

function appSheet(ai) {
  const A = ED.draft[ai], a = { name: A.name, icon: A.icon || "gamepad", color: A.color };
  sheet({ title: "App", body(b, refill, close) {
    const g = group(b);
    text(g, "Name", a.name, v => { a.name = v; }, "App name");
    colors(group(b, "Color"), a.color || PAGE_COL[ai % PAGE_COL.length], v => { a.color = v; });
    icons(group(b, "Icon"), ["rally", "gamepad", "car", "flag", "music", "headlight", "gauge", "dial", "wrench", "vr", "camera", "video", "list", "speaker", "key", "bolt"],
          a.icon, v => { a.icon = v; });
    const s = group(b, "Share", "A preset is one app in a small JSON file. Saved presets go to the presets folder next to config.json on the PC; share that file or send it as a pull request.");
    action(s, "Save as Preset on PC", async () => {
      try { const j = await api("POST", "/api/presets", { app: { ...A, ...a } }); toast(`Saved presets/${j.file}`); }
      catch (e) { info("Couldn't save the preset", e.message); }
    });
    action(s, "Download Preset File", () => {
      const data = JSON.stringify({ rigplay: "preset", version: 1, app: { ...A, ...a } }, null, 1);
      const link = Object.assign(document.createElement("a"), {
        href: URL.createObjectURL(new Blob([data], { type: "application/json" })), download: `${slug(a.name)}.rigplay.json` });
      document.body.appendChild(link); link.click(); setTimeout(() => { URL.revokeObjectURL(link.href); link.remove(); }, 1000);
    });
    const m = group(b);
    action(m, "Duplicate App", () => {
      close(); const cp = clone(A); cp.name = uniqueName(A.name); ED.draft.splice(ai + 1, 0, cp); touch(); ED.popKey = ai + 1;
      ED.mode = "home"; render();
    });
    if (ED.draft.length > 1) action(m, "Delete App", () => deleteApp(ai, close), true);
  }, onDone() {
    if (!a.name.trim()) throw new Error("Give the app a name.");
    Object.assign(A, { name: uniqueName(a.name.trim(), A), icon: a.icon, color: a.color });
    touch(); render();
  } });
}
function deleteApp(ai, closeSheet) {
  const A = ED.draft[ai];
  confirmBox(`Delete "${A.name}"?`, "The app and all its pages are removed when you tap Done. Older versions stay in History.", "Delete", () => {
    closeSheet && closeSheet();
    const cell = document.querySelector(`#home [data-k="${uid(A)}"]`);
    const go = () => { ED.draft.splice(ai, 1); ED.app = Math.min(ED.app, ED.draft.length - 1); ED.mode = "home"; touch(); render(); };
    if (cell) { cell.classList.add("bye"); setTimeout(go, 200); } else go();
  });
}

function addAppSheet() {
  let presets = null;
  const file = Object.assign(document.createElement("input"), { type: "file", accept: ".json,application/json" });
  const addApps = (list, from) => {
    list.forEach(a => { a.name = uniqueName(a.name); ED.draft.push(a); });
    ED.popKey = ED.draft.length - 1; touch(); render(); toast(`Added ${list.map(a => a.name).join(", ")}${from ? " from " + from : ""}`);
  };
  sheet({ title: "Add App", done: "", body(b, refill, close) {
    const g = group(b);
    action(g, "New Blank App", () => {
      close();
      ED.draft.push({ name: uniqueName("New App"), icon: "gamepad", color: COLOR_NAMES[ED.draft.length % COLOR_NAMES.length],
                      pages: [{ name: "Main", cols: 3, controls: [] }] });
      touch(); ED.app = ED.draft.length - 1; ED.page = 0; ED.mode = "app"; render(); appSheet(ED.app);
    });
    action(g, "Import Preset File…", () => file.click());
    file.onchange = async () => {
      const f = file.files[0]; if (!f) return;
      try {
        const data = JSON.parse(await f.text());
        const j = await api("POST", "/api/validate", data);
        close(); addApps(j.apps, f.name);
      } catch (e) { info("Couldn't import this file", e.message); }
      file.value = "";
    };
    const p = group(b, "Presets on the PC", presets && !presets.length
      ? "No presets yet. Put .json preset files into the presets folder next to config.json." : null);
    if (presets === null) {
      row(p, "Loading…");
      api("GET", "/api/presets").then(j => { presets = j.presets; refill(); })
        .catch(e => { presets = []; info("Couldn't read presets", e.message); refill(); });
    }
    (presets || []).forEach(x => {
      const r = row(p); r.classList.add("ed-list");
      const ic = appIcon({ icon: x.icon || "gamepad", color: x.color }, 0, false);
      const t = el("div"); t.innerHTML = `<div></div><div class="sub2"></div>`;
      t.firstChild.textContent = x.name;
      t.lastChild.textContent = [x.game, x.author && `by ${x.author}`, x.pages.join(" · ")].filter(Boolean).join(" — ");
      r.append(ic, t, el("i", "chev"));
      pressable(r, { tap: async () => {
        try { const j = await api("GET", `/api/presets/${encodeURIComponent(x.file)}`); close(); addApps(j.apps); }
        catch (e) { info("Couldn't load the preset", e.message); }
      } });
    });
  } });
}

function historySheet() {
  let list = null;
  sheet({ title: "History", done: "", cancel: "Close", body(b, refill, close) {
    const g = group(b, "Saved versions", "Every save keeps the previous config.json in the backups folder (last 30).");
    if (list === null) {
      row(g, "Loading…");
      api("GET", "/api/backups").then(j => { list = j.backups; refill(); }).catch(e => { list = []; info("Couldn't read the history", e.message); refill(); });
      return;
    }
    if (!list.length) row(g, "Nothing saved yet");
    list.forEach(x => {
      const r = row(g); r.classList.add("ed-list");
      const d = new Date(x.time * 1000);
      const t = el("div"); t.innerHTML = `<div></div><div class="sub2"></div>`;
      t.firstChild.textContent = d.toLocaleString([], { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
      t.lastChild.textContent = x.apps;
      r.append(t, el("i", "chev"));
      pressable(r, { tap: () => confirmBox("Restore this version?", "The current layout is kept in History too.", "Restore", async () => {
        try { await api("POST", "/api/backups/restore", { name: x.name }); close(); finish(); applying(); toast("Restored"); }
        catch (e) { info("Couldn't restore", e.message); }
      }, false) });
    });
  } });
}

// ---------------------------------------------------------------- edit-mode screens
function enter(mode) {
  if (!cfg || cfg.editor === false) return;
  releaseAll(); loadKeys();
  Object.assign(ED, { on: true, mode, draft: stripIds(cfg.apps), app: Math.min(app, cfg.apps.length - 1), page: pages[app] || 0, dirty: false });
  buzz([10, 30, 10]); render();
}
function finish() { ED.on = false; document.body.classList.remove("editing"); render(); }
function cancel() {
  if (!ED.dirty) return finish();
  confirmBox("Discard changes?", "Your edits haven't been saved to the PC.", "Discard", finish);
}
function applying() {
  const o = $("overlay").firstElementChild, was = o.textContent;
  o.textContent = "Applying layout…";
  setTimeout(() => { o.textContent = was; }, 8000);
}
async function saveAll(btn) {
  if (!ED.dirty) return finish();
  btn.textContent = "Saving…";
  try {
    await api("PUT", "/api/config", { apps: ED.draft });
    cfg.apps = clone(ED.draft);
    app = Math.min(ED.mode === "app" ? ED.app : app, cfg.apps.length - 1); pages = {}; recent = recent.filter(i => i < cfg.apps.length);
    if (ED.mode === "app") { pages[app] = ED.page; atHome = false; } else atHome = true;
    save(); finish(); applying(); toast("Layout saved");
  } catch (e) {
    btn.textContent = "Done";
    info("Couldn't save", e.message);
  }
}

function bar(items) {
  const seg = $("seg"); seg.innerHTML = "";
  const b = seg.appendChild(el("div", "ed-bar"));
  items.forEach(x => b.appendChild(x));
  return b;
}
function pill(label, cls, fn, icon) {
  const p = el("div", "ed-pill " + (cls || ""), icon ? (EI[icon] ? esvg(icon) : svg(icon)) : "");
  if (label) p.append(label);
  pressable(p, { tap: () => { buzz(8); fn(p); } });
  return p;
}

// small "support the project" link, only on the Customize screen
const SUPPORT_URL = "https://ko-fi.com/yehorkotelevets";
function supportPill() {
  const p = pill("Support", "ghost ed-support", () => window.open(SUPPORT_URL, "_blank"), "heart");
  return p;
}

function editHome() {
  document.body.classList.add("at-home");
  bar([pill("Cancel", "ghost", cancel), el("div", "grow"), supportPill(),
       pill("", "round", historySheet, "history"), pill("", "round", addAppSheet, "plus"), pill("Done", "primary", saveAll)]);
  const home = $("home"); home.innerHTML = "";
  const old = document.querySelector(".dots"); if (old) old.remove();
  const items = ED.draft.map((a, i) => ({ a, i })).concat([{ add: true }]);
  for (let p = 0; p < Math.ceil(items.length / 8); p++) {
    const pg = home.appendChild(el("div", "home-page"));
    items.slice(p * 8, p * 8 + 8).forEach(it => {
      const h = pg.appendChild(el("div", "hicon ed-cell"));
      if (it.add) {
        h.dataset.k = "add"; h.classList.add("ed-fixed");
        const add = el("div", "ed-add", `<div>${svg("plus")}</div>`);
        h.append(add, el("div", "hname")); h.lastChild.textContent = "Add App";
        pressable(add, { tap: () => { buzz(10); addAppSheet(); } });
        return;
      }
      h.dataset.k = uid(it.a);
      if (ED.popKey === it.i) h.classList.add("pop");
      const wob = h.appendChild(el("div", "ed-wob"));
      wob.append(appIcon(it.a, it.i, false), el("div", "hname"));
      wob.lastChild.textContent = it.a.name;
      wob.style.animationDelay = `${-Math.random() * .3}s`;
      if (ED.draft.length > 1) {
        const x = wob.appendChild(el("div", "ed-x", svg("minus")));
        pressable(x, { tap: () => deleteApp(ED.draft.indexOf(it.a)) });
      }
      pressable(wob, {
        tap: () => { buzz(10); ED.app = ED.draft.indexOf(it.a); ED.page = 0; ED.mode = "app"; render(); },
        drag: reorder(h, home, ks => { ED.draft = byKeys(ED.draft, ks); touch(); render(); }),
      });
    });
  }
  ED.popKey = null;
}

function editApp() {
  document.body.classList.remove("at-home");
  const A = ED.draft[ED.app];
  if (ED.page >= A.pages.length) ED.page = 0;
  const P = A.pages[ED.page];

  const name = el("div", "ed-name"); name.append(appIcon(A, ED.app, false)); name.append(A.name);
  pressable(name, { tap: () => { buzz(8); appSheet(ED.app); } });
  const tabs = el("div", "ed-tabs");
  A.pages.forEach((p, i) => tabs.appendChild(pill(p.name, i === ED.page ? "on" : "", () => {
    if (i === ED.page) pageSheet(A, i); else { ED.page = i; render(); }
  })));
  tabs.appendChild(pill("", "round", () => {
    if (A.pages.length >= 12) return info("Too many pages", "An app can have up to 12 pages.");
    A.pages.push({ name: `Page ${A.pages.length + 1}`, cols: 3, controls: [] }); ED.page = A.pages.length - 1; touch(); render();
  }, "plus"));
  bar([pill("", "round", () => { ED.mode = "home"; render(); }, "grid"), name, tabs, el("div", "grow"), pill("Done", "primary", saveAll)]);
  requestAnimationFrame(() => { const on = tabs.querySelector(".on"); on && on.scrollIntoView({ inline: "nearest", block: "nearest" }); });

  const grid = $("grid"); grid.innerHTML = "";
  grid.style.gridTemplateColumns = `repeat(${P.cols || 3}, 1fr)`;
  P.controls.forEach((c, i) => {
    const t = build(c).cloneNode(true);   // a copy: looks the same, but has no press handlers
    t.classList.remove("down", "armed", "lit");
    const cell = grid.appendChild(el("div", "ed-cell tilecell"));
    cell.dataset.k = uid(c);
    cell.style.gridColumn = t.style.gridColumn; cell.style.gridRow = t.style.gridRow;
    t.style.gridColumn = t.style.gridRow = "";
    if (ED.popKey === i) cell.classList.add("pop");
    const wob = cell.appendChild(el("div", "ed-wob"));
    wob.style.animationDelay = `${-Math.random() * .3}s`;
    wob.appendChild(t);
    const x = wob.appendChild(el("div", "ed-x", svg("minus")));
    pressable(x, { tap: () => removeTile(P, P.controls.indexOf(c)) });
    pressable(t, {
      tap: () => { buzz(10); tileSheet(P, P.controls.indexOf(c)); },
      drag: reorder(cell, grid, ks => { P.controls = byKeys(P.controls, ks); touch(); render(); }),
    });
  });
  const add = grid.appendChild(el("div", "ed-cell ed-fixed"));
  add.dataset.k = "add";
  const btn = add.appendChild(el("div", "ed-add", `<div>${svg("plus")}<span>Add Tile</span></div>`));
  pressable(btn, { tap: () => { buzz(10); if (P.controls.length >= 48) return info("Page is full", "A page can hold up to 48 tiles."); tileSheet(P, null); } });
  ED.popKey = null;
}

// ---------------------------------------------------------------- hooks into the main page
const baseRender = window.render, baseHome = window.renderHome;
window.render = function () {
  if (!cfg) return;
  if (!ED.on) {
    document.body.classList.remove("editing");
    baseRender();
    hookTitle();
    return;
  }
  document.body.classList.add("editing");
  if (ED.app >= ED.draft.length) ED.app = 0;
  if (ED.mode === "home") editHome(); else editApp();
};
// ---------------------------------------------------------------- install as an app (PWA)
// Chrome only installs over HTTPS; the PC serves it on https_port with its own certificate.
let installEvent = null;
addEventListener("beforeinstallprompt", e => {
  e.preventDefault(); installEvent = e;
  if (!ED.on && cfg) renderHome();
});
addEventListener("appinstalled", () => { installEvent = null; });
function canInstall() {
  if (window.RigPlay || IOS || STANDALONE) return false;
  if (location.protocol === "https:") return true;
  return !!(cfg && cfg.https_port);
}
function installSheet() {
  if (installEvent) { const e = installEvent; installEvent = null; e.prompt(); return; }
  sheet({ title: "Install App", done: "", cancel: "Close", body(b) {
    if (location.protocol === "https:") {
      const g = group(b, null, "If the browser doesn't offer it, use the menu \u22ee \u2192 Install app or Add to Home screen.");
      row(g, "Tap the menu \u22ee \u2192 Install app");
      return;
    }
    action(group(b, "Step 1", "Lets the phone trust your PC. If Android says it can\u2019t install it here, that\u2019s normal: the file is saved, go to step 2."),
           "Download certificate", () => { location.href = "/ca.crt"; });
    group(b, "Step 2", "Open Settings, search \u201ccertificate\u201d \u2192 Install a certificate \u2192 CA certificate \u2192 Install anyway \u2192 pick RigPlay-CA from Downloads.").remove();
    action(group(b, "Step 3", "The app opens over a secure connection. Then tap Install when Chrome offers it (or menu \u22ee \u2192 Install app)."),
           "Open RigPlay app", () => { location.href = `https://${location.hostname}:${cfg.https_port}/`; });
  } });
}

// Home gets "Install App" and "Customize" icons after the other system icons
window.renderHome = function () {
  baseHome();
  if (!cfg) return;
  const home = $("home");
  function add(name, icon, fn) {
    let pg = home.lastElementChild;
    if (!pg || pg.children.length >= 8) {
      pg = home.appendChild(el("div", "home-page"));
      const n = home.children.length, old = document.querySelector(".dots");
      if (old) old.remove();
      const dots = el("div", "dots", Array.from({ length: n }, (_, i) => `<i class="${i ? "" : "on"}"></i>`).join(""));
      home.parentNode.appendChild(dots);
      home.onscroll = () => { const k = Math.round(home.scrollLeft / home.clientWidth);
        dots.querySelectorAll("i").forEach((d, i) => d.classList.toggle("on", i === k)); };
    }
    const h = pg.appendChild(el("div", "hicon"));
    const ic = el("div", "app", esvg(icon)); ic.style.setProperty("--c", COLORS.graphite); ic.style.color = "#fff";
    h.append(ic, el("div", "hname")); h.lastChild.textContent = name;
    holdable(h, fn, () => {});
  }
  if (canInstall()) add("Install App", "install", installSheet);
  if (cfg.editor !== false) add("Customize", "pencil", () => enter("home"));
};
// long-press the app name above the tabs: edit this app right away
function hookTitle() {
  const t = document.querySelector("#seg .title");
  if (!t || cfg.editor === false) return;
  pressable(t, { longpress: () => enter("app") });
}
if (cfg) render();
})();
