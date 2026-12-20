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
  ".ico": "image/x-icon", ".wav": "audio/wav",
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

const userDataDir = "/tmp/sad-clown-qa-v03-" + Date.now();
const dbgPort = 9243;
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
async function tap(lx, ly, waitMs = 650) {
  const [x, y] = toVp(lx, ly);
  await cdp("Input.dispatchMouseEvent", { type: "mouseMoved", x, y });
  await sleep(20);
  await cdp("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: 1 });
  await sleep(50);
  await cdp("Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", clickCount: 1 });
  await sleep(waitMs);
}
async function touchTap(lx, ly, waitMs = 700) {
  const [x, y] = toVp(lx, ly);
  await cdp("Input.dispatchTouchEvent", { type: "touchStart", touchPoints: [{ x, y, id: 1 }] });
  await sleep(50);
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
    await touchTap(lx, ly, 650);
    const cur = await snapBuf();
    const changed = !prev.equals(cur);
    results.push(dir + ":" + (changed ? "MOVED" : "STATIC"));
    prev = cur;
  }
  console.log("4-dir", zoneName, "=>", results.join(" "));
}

try {
  await cdp("Page.navigate", { url: "http://127.0.0.1:" + port + "/" });
  await sleep(5500);

  // 1. Confirm Character Creator ("ENTER CART" button near bottom of creator overlay: x=108, y=428)
  await tap(108, 376, 900);
  // Skip Tutorial ("SKIP" button top-right of tutorial card: x=186, y=138)
  await tap(186, 138, 700);

  // Verify Home Cart with ambient glow & 5-button HUD + 4-direction walk
  await test4Dir("home_cart", [
    ["LEFT", 62, 310],
    ["UP", 108, 282],
    ["RIGHT", 152, 310],
    ["DOWN", 108, 336],
  ]);
  await shot("v03-05-ambient-home.png");

  // 2. Open MAP (bottom-left button: x=20, y=454) -> Tap VELVET FORTUNE TENT (4th option: x=108, y=286)
  await tap(20, 454, 600);
  await tap(108, 246, 1000);
  await shot("v03-01-fortune-tent.png");

  // Test 4-direction walk in Velvet Fortune Tent
  await test4Dir("fortune_tent", [
    ["LEFT", 64, 344],
    ["UP", 108, 306],
    ["RIGHT", 152, 344],
    ["DOWN", 108, 368],
  ]);

  // 3. Talk to Sable (pos 54, 286 -> body center around 54, 252)
  await tap(54, 252, 800);
  await shot("v03-04-sable-dialogue.png");
  // Pick 3rd choice ("Admire her brass moon pin", guaranteed tokens + 2 bond) around x=108, y=408
  await tap(108, 398, 650);
  // Tap "> Continue" around x=108, y=354
  await tap(108, 358, 700);

  // 4. Open Lantern Ring Toss via booth hotspot (x=166, y=156)
  await tap(166, 156, 800);
  // Toss 1st ring (button around x=108, y=386)
  await tap(108, 312, 550);
  await shot("v03-02-minigame.png");
  // Toss 2nd & 3rd rings to finish a full round
  await tap(108, 312, 550);
  await tap(108, 312, 650);

  // Switch to MIDNIGHT TAROT tab inside mini-game overlay (right tab: x=156, y=54)
  await tap(156, 54, 600);
  // Pick middle tarot card II (x=108, y=152)
  await tap(108, 152, 700);
  await shot("v03-06-tarot-draw.png");
  // Close mini-game overlay (X button: x=198, y=34)
  await tap(198, 34, 600);

  // 5. Open TROUPE JOURNAL (bottom bar 2nd button: x=68, y=454)
  await tap(68, 454, 700);
  await shot("v03-03-journal-bonds.png");
  // Switch to KEEPSAKES tab (right tab: x=156, y=52)
  await tap(156, 52, 650);
  await shot("v03-07-journal-keepsakes.png");
  // Close Journal (X button: x=198, y=32)
  await tap(198, 32, 600);

  // 6. Reload page & verify v0.3 save persists (should reload directly into Velvet Fortune Tent with updated tokens!)
  await cdp("Page.reload");
  await sleep(5000);
  await shot("v03-08-reload-persisted.png");

  console.log("CONSOLE_ERRORS:", consoleErrors.length);
  if (consoleErrors.length) console.log(consoleErrors);
  console.log("PAGE_ERRORS:", pageErrors.length);
  if (pageErrors.length) console.log(pageErrors);
} finally {
  ws.close();
  chrome.kill("SIGKILL");
  server.close();
}
