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

const userDataDir = "/tmp/sad-clown-qa-v07-" + Date.now();
const dbgPort = 9258;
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
async function tap(lx, ly, waitMs = 450) {
  const [x, y] = toVp(lx, ly);
  await cdp("Input.dispatchMouseEvent", { type: "mouseMoved", x, y });
  await sleep(15);
  await cdp("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: 1 });
  await sleep(35);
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

const BELLS = [
  [60, 200],  // 0: MOON
  [156, 200], // 1: LANTERN
  [60, 290],  // 2: ROSE
  [156, 290], // 3: STAR
];

try {
  await cdp("Page.navigate", { url: "http://127.0.0.1:" + port + "/" });
  await sleep(4500);

  // 1. Title Screen -> NEW GAME -> ENTER CART -> SKIP Tutorial
  await tap(108, 307, 500);
  await tap(108, 376, 600);
  await tap(186, 138, 450);

  // 2. Verify 4-direction tap-to-walk in Home Cart
  await test4Dir("home_cart", [
    ["LEFT", 72, 296],
    ["UP", 108, 268],
    ["RIGHT", 146, 296],
    ["DOWN", 108, 326],
  ]);

  // 3. Open BAG (x=114, y=454) -> switch to DYE (Atelier) tab (x=94, y=33)
  await tap(114, 454, 500);
  await tap(94, 33, 500);
  // Apply Midnight Indigo (free starter dye, top-right of dye_grid: x=192, y=224)
  await tap(192, 237, 450);
  // Buy & apply Velvet Crimson (4T, row 2 left: x=92, y=246)
  await tap(96, 259, 500);
  await shot("v07-01-atelier-dye.png");

  // 4. Buy & equip Crescent Monocle (4T, row 1: x=190, y=312) and Velvet Opera Capelet (7T, row 3: x=190, y=370)
  await tap(190, 312, 450);
  await tap(190, 370, 450);
  await shot("v07-02-accessories-portrait.png");

  // Close Atelier (X at x=200, y=33)
  await tap(200, 33, 450);

  // 5. Open MAP (x=20, y=454) -> Lantern Midway (2nd/3rd button: x=108, y=154)
  await tap(20, 454, 500);
  await tap(108, 154, 850);

  // 6. Tap Midnight Music Box booth in Lantern Midway (x=118, y=266)
  await tap(118, 266, 600);
  // Wait for Round 1 demo (3 chimes: ~2.2s)
  await sleep(2300);
  await shot("v07-03-music-box.png");

  // Play Round 1: [0, 2, 1]
  for (const b of [0, 2, 1]) await tap(BELLS[b][0], BELLS[b][1], 280);
  await sleep(400);
  // Tap NEXT ROUND (x=108, y=378)
  await tap(108, 378, 450);
  // Wait for Round 2 demo (4 chimes: ~2.8s)
  await sleep(2900);
  // Play Round 2: [1, 0, 3, 2]
  for (const b of [1, 0, 3, 2]) await tap(BELLS[b][0], BELLS[b][1], 280);
  await sleep(400);
  // Tap NEXT ROUND (x=108, y=378)
  await tap(108, 378, 450);
  // Wait for Round 3 demo (5 chimes: ~3.3s)
  await sleep(3400);
  // Play Round 3: [2, 1, 0, 3, 1]
  for (const b of [2, 1, 0, 3, 1]) await tap(BELLS[b][0], BELLS[b][1], 280);
  await sleep(650);
  await shot("v07-04-music-box-win.png");

  // Close Music Box (X at x=188, y=72)
  await tap(188, 72, 400);

  // 7. Full reload persistence check!
  await cdp("Page.reload", {});
  await sleep(4500);
  // Tap CONTINUE on Title Screen (x=108, y=268)
  await tap(108, 307, 700);
  // Open JOURNAL (x=68, y=454) -> KEEPSAKES tab (x=152, y=38)
  await tap(68, 454, 450);
  await tap(152, 38, 450);
  await shot("v07-05-reload-keepsakes.png");

  console.log("CONSOLE_ERRORS:", consoleErrors.length);
  console.log("PAGE_ERRORS:", pageErrors.length);
  if (consoleErrors.length) console.log("Console errors:", consoleErrors);
  if (pageErrors.length) console.log("Page errors:", pageErrors);
} finally {
  ws.close();
  chrome.kill();
  server.close();
}
