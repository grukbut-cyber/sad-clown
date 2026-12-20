import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";

const WEB_DIR = "/workspace/projects/sad-clown/web-export";
const SHOT_DIR = "/workspace/projects/sad-clown/screenshots";
fs.mkdirSync(SHOT_DIR, { recursive: true });

const MIME = {
  ".html": "text/html", ".js": "application/javascript", ".wasm": "application/wasm",
  ".pck": "application/octet-stream", ".png": "image/png", ".svg": "image/svg+xml",
  ".ico": "image/x-icon", ".wav": "audio/wav", ".webmanifest": "application/manifest+json",
};

const server = http.createServer((req, res) => {
  const urlPath = (req.url || "/").split("?")[0];
  const rel = urlPath === "/" ? "index.html" : urlPath.replace(/^\/+/, "");
  const full = path.join(WEB_DIR, rel);
  if (!fs.existsSync(full) || fs.statSync(full).isDirectory()) { res.writeHead(404); res.end("Not found"); return; }
  res.writeHead(200, { "Content-Type": MIME[path.extname(full)] || "application/octet-stream" });
  fs.createReadStream(full).pipe(res);
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const port = server.address().port;

const userDataDir = "/tmp/sad-clown-qa-v08-" + Date.now();
const dbgPort = 9278;
const chrome = spawn("/usr/bin/google-chrome", [
  "--headless=new", "--no-sandbox", "--disable-gpu-sandbox",
  "--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist",
  "--remote-debugging-port=" + dbgPort, "--user-data-dir=" + userDataDir, "--window-size=390,844", "about:blank",
], { stdio: "ignore" });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let wsUrl = null;
for (let i = 0; i < 40; i++) {
  try {
    const list = await (await fetch("http://127.0.0.1:" + dbgPort + "/json/list")).json();
    const pageTarget = list.find((t) => t.type === "page");
    if (pageTarget) { wsUrl = pageTarget.webSocketDebuggerUrl; break; }
  } catch {}
  await sleep(250);
}
const ws = new WebSocket(wsUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

let nextId = 1;
const pending = new Map();
const consoleErrors = [];
const pageErrors = [];
ws.onmessage = (ev) => {
  const msg = JSON.parse(ev.data.toString());
  if (msg.id && pending.has(msg.id)) {
    const { resolve, reject } = pending.get(msg.id);
    pending.delete(msg.id);
    if (msg.error) reject(new Error(msg.error.message)); else resolve(msg.result);
  } else if (msg.method === "Runtime.consoleAPICalled" && msg.params.type === "error") {
    consoleErrors.push(msg.params.args.map((a) => a.value || a.description).join(" "));
  } else if (msg.method === "Runtime.exceptionThrown") {
    pageErrors.push(msg.params.exceptionDetails?.text || JSON.stringify(msg.params));
  }
};
function cdp(method, params = {}) {
  const id = nextId++;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((resolve, reject) => pending.set(id, { resolve, reject }));
}
await cdp("Page.enable");
await cdp("Runtime.enable");
await cdp("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });

const VW = 390, VH = 844, LW = 216, LH = 468;
const toVp = (lx, ly) => [Math.round(lx * VW / LW), Math.round(ly * VH / LH)];
async function tap(lx, ly, waitMs = 300) {
  const [x, y] = toVp(lx, ly);
  await cdp("Input.dispatchMouseEvent", { type: "mouseMoved", x, y });
  await sleep(15);
  await cdp("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: 1 });
  await sleep(30);
  await cdp("Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", clickCount: 1 });
  await sleep(waitMs);
}
async function touchTap(lx, ly, waitMs = 450) {
  const [x, y] = toVp(lx, ly);
  await cdp("Input.dispatchTouchEvent", { type: "touchStart", touchPoints: [{ x, y }] });
  await sleep(35);
  await cdp("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] });
  await sleep(waitMs);
}
async function snapBuf() {
  const { data } = await cdp("Page.captureScreenshot", { format: "png" });
  return Buffer.from(data, "base64");
}
async function shot(name) {
  const buf = await snapBuf();
  fs.writeFileSync(path.join(SHOT_DIR, name), buf);
  console.log("Captured", name);
  return buf;
}
async function test4Dir(zoneName, taps) {
  let prev = await snapBuf();
  const results = [];
  for (const [dir, lx, ly] of taps) {
    await touchTap(lx, ly, 500);
    const cur = await snapBuf();
    const changed = !prev.equals(cur);
    results.push(dir + ":" + (changed ? "MOVED" : "STATIC"));
    prev = cur;
  }
  console.log("4-dir", zoneName, "=>", results.join(" "));
}
const evalJs = async (expr) => (await cdp("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true })).result?.value;
async function qa(cmd) { await evalJs(`window.sadClownQA && window.sadClownQA(${JSON.stringify(cmd)})`); await sleep(500); }
async function state() { await evalJs("window.sadClownQA && window.sadClownQA('state')"); await sleep(150); return JSON.parse(await evalJs("JSON.stringify(window.__qaState || null)")); }
async function worldTap(wx, wy, camX, waitMs = 500) { await touchTap(wx - (camX - LW / 2), wy, waitMs); }

try {
  // ---------- Part A: fresh game, creator + movement regression ----------
  await cdp("Page.navigate", { url: "http://127.0.0.1:" + port + "/" });
  await sleep(6000);
  await tap(108, 307, 800); // NEW GAME
  await shot("v08-04-creator-regression.png");
  await tap(108, 424, 700); // ENTER TRAIN CART
  await tap(186, 138, 600); // SKIP tutorial
  await test4Dir("home_cart", [
    ["LEFT", 72, 296],
    ["UP", 108, 268],
    ["RIGHT", 146, 296],
    ["DOWN", 108, 326],
  ]);
  await shot("v08-05-home-cart.png");
  await tap(110, 454, 600); // BAG
  await shot("v08-06-wardrobe-regression.png");

  // ---------- Part B: QA seed with adopted companions ----------
  await cdp("Page.navigate", { url: "http://127.0.0.1:" + port + "/?qa=v8" });
  await sleep(6000);
  console.log("QA bridge ready:", await evalJs("!!window.__qaReady"));
  await tap(108, 312, 800); // CONTINUE
  await qa("seed");
  await sleep(600);

  const outdoor = [];
  for (const z of ["midway", "station", "big_top"]) {
    await qa("zone:" + z);
    await sleep(1200);
    let st = await state();
    const before = st.comp_pos;
    if (z === "midway") { await touchTap(170, 350, 1400); }
    else if (z === "station") { await touchTap(60, 340, 1400); }
    else { await touchTap(80, 330, 1400); }
    await sleep(800);
    st = await state();
    const moved = Math.hypot(st.comp_pos[0] - before[0], st.comp_pos[1] - before[1]);
    const dist = Math.hypot(st.comp_pos[0] - st.player_pos[0], st.comp_pos[1] - st.player_pos[1]);
    if (z === "big_top") await shot("v08-01-companion-bigtop.png");
    if (z === "midway") await shot("v08-07-companion-lantern-row.png");
    if (z === "station") await shot("v08-03-companion-station.png");
    const tapsBefore = st.taps;
    await worldTap(st.comp_pos[0], st.comp_pos[1] - 4, st.cam[0], 500);
    await sleep(200);
    const st2 = await state();
    if (z !== "midway") await shot("v08-08-companion-tap-" + z + ".png");
    console.log(`COMPANION ${z}: visible=${st.comp_visible} followed=${moved.toFixed(1)}px dist_to_player=${dist.toFixed(1)} tap_reactions=${st2.taps - tapsBefore} ambience=${st.ambience}`);
    outdoor.push({ z, visible: st.comp_visible, moved, taps: st2.taps - tapsBefore });
  }
  console.log("COMPANION_OUTDOOR_ZONES_OK:", outdoor.filter((o) => o.visible && o.moved > 4).length, "COMPANION_TAP_ZONES_OK:", outdoor.filter((o) => o.taps > 0).length);

  // ---------- Part C: Scrapbook ----------
  // retroactive check: gala + stage show flags flip stamps on
  await evalJs("window.sadClownQA && window.sadClownQA('unlock_more')");
  await sleep(400);
  await qa("zone:home_cart");
  await qa("journal:scrapbook");
  await sleep(700);
  let js = await state();
  console.log("SCRAPBOOK open:", js.journal_open, "tab:", js.journal_tab, "stamps:", js.stamps);
  await shot("v08-02-scrapbook-stamps.png");
  const [wx, wy] = toVp(60, 300);
  for (let k = 0; k < 12; k++) {
    await cdp("Input.dispatchMouseEvent", { type: "mouseWheel", x: wx, y: wy, deltaX: 0, deltaY: 400 });
    await sleep(120);
  }
  await sleep(500);
  await shot("v08-09-scrapbook-memory-notes.png");
  for (let k = 0; k < 0; k++) {
    const [x0, y0] = toVp(108, 380);
    await cdp("Input.dispatchTouchEvent", { type: "touchStart", touchPoints: [{ x: x0, y: y0 }] });
    for (let i = 1; i <= 10; i++) {
      await cdp("Input.dispatchTouchEvent", { type: "touchMove", touchPoints: [{ x: x0, y: y0 - i * 28 }] });
      await sleep(16);
    }
    await cdp("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] });
    await sleep(500);
  }
  await shot("v08-09-scrapbook-memory-notes.png");

  console.log("CONSOLE_ERRORS:", consoleErrors.length, consoleErrors);
  console.log("PAGE_ERRORS:", pageErrors.length, pageErrors);
} finally {
  try { ws.close(); } catch {}
  try { chrome.kill("SIGKILL"); } catch {}
  server.close();
}
