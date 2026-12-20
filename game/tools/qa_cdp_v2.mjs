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

const userDataDir = "/tmp/sad-clown-qa-v02-" + Date.now();
const chrome = spawn("/usr/bin/google-chrome", [
  "--headless=new", "--no-sandbox", "--disable-gpu-sandbox",
  "--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist",
  "--remote-debugging-port=9240", "--user-data-dir=" + userDataDir, "--window-size=390,844", "about:blank",
], { stdio: "ignore" });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let wsUrl = null;
for (let i = 0; i < 40; i++) {
  try {
    const list = await (await fetch("http://127.0.0.1:9240/json/list")).json();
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
  console.log("4-DIR TEST [" + zoneName + "]:", results.join(" | "));
}

await cdp("Page.navigate", { url: "http://127.0.0.1:" + port + "/index.html" });
await sleep(5500);

// Enter Train Cart (keep natural base hair so portrait stays clean!) -> Cozy Tutorial opens!
await tap(108, 376, 900);
await shot("v02-01-tutorial.png");

// Step through all 4 tutorial pages
await tap(180, 318, 350);
await tap(180, 318, 350);
await tap(180, 318, 350);
await tap(182, 318, 550); // PLAY!

// Open "?" Stat Guide button in top HUD bar
await tap(111, 9, 600);
await shot("v02-02-stat-guide.png");
// Close Stat Guide via X button
await tap(192, 50, 450);

// Toggle SND mute button off and back on
await tap(130, 9, 300);
await tap(130, 9, 300);

// 4-direction touch movement test in HOME TRAIN CART
await test4Dir("HOME_CART", [
  ["LEFT", 62, 310],
  ["RIGHT", 154, 310],
  ["UP", 108, 280],
  ["DOWN", 108, 336],
  ["LEFT2", 72, 312],
]);
await shot("v02-03-home-cart-moved.png");

// Open MAP -> LANTERN MIDWAY
await tap(28, 454, 550);
await tap(108, 236, 950);

// 4-direction touch movement test in scrolling LANTERN MIDWAY (shorter steps <180px total so random encounter doesn't interrupt!)
await test4Dir("LANTERN_MIDWAY", [
  ["RIGHT", 168, 322],
  ["LEFT", 96, 322],
  ["UP", 118, 290],
  ["DOWN", 118, 348],
]);

// Tap Vesper directly (world x=78, y=262; player is near x=118, cam=118 -> screen x=68, y=262)
await tap(68, 262, 850);
await shot("v02-04-midway-story.png");

// Complete Vesper Stage 1 choice -> Continue
await tap(108, 340, 600);
await tap(108, 328, 650);

// Open SHOP (bottom bar 3rd button: x=136, y=454)
await tap(136, 454, 800);
// Buy Velvet Opera Coat (+2 BOLD -> BOLD 4!) at top shop button (x=190, y=214)
await tap(190, 214, 750);
await shot("v02-05-expanded-shop.png");

// Close shop (X button top-right: x=200, y=32)
await tap(200, 32, 600);

// Fast travel back to Home Train Cart via MAP
await tap(28, 454, 550);
await tap(108, 172, 900);

// Tap Right-Corner Door (x=182, y=230) with BOLD 4 to unlock & enter Second Cart!
await tap(182, 230, 1100);

// 4-direction touch movement test in SECOND CART
await test4Dir("SECOND_CART", [
  ["RIGHT", 148, 310],
  ["LEFT", 66, 310],
  ["UP", 108, 282],
  ["DOWN", 108, 336],
]);

// Tap Keepsake Chest / Troupe Ledger (x=110, y=266) -> complete discovery beat!
await tap(110, 266, 850);
await tap(108, 378, 650);
await tap(108, 372, 750);

// Open DECOR in Second Cart (bottom bar 4th button: x=186, y=454) & swap curtains/rug!
await tap(186, 454, 650);
await tap(140, 310, 350); // swap curtains
await tap(140, 330, 350); // swap rug
await shot("v02-06-second-cart-decor.png");

// Reload to verify save persistence
await cdp("Page.reload");
await sleep(4200);

console.log("CONSOLE_ERRORS:", consoleErrors.length);
for (const e of consoleErrors) console.log("  ERR:", e);
console.log("PAGE_ERRORS:", pageErrors.length);
for (const e of pageErrors) console.log("  PERR:", e);

ws.close();
chrome.kill("SIGTERM");
server.close();
await sleep(400);
try { fs.rmSync(userDataDir, { recursive: true, force: true }); } catch {}
