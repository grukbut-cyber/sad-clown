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

const userDataDir = "/tmp/sad-clown-qa-v04-" + Date.now();
const dbgPort = 9245;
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
async function touchTap(lx, ly, waitMs = 500) {
  const [x, y] = toVp(lx, ly);
  await cdp("Input.dispatchTouchEvent", { type: "touchStart", touchPoints: [{ x, y, id: 1 }] });
  await sleep(40);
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

try {
  await cdp("Page.navigate", { url: "http://127.0.0.1:" + port + "/" });
  await sleep(4800);

  // 1. Title Screen on launch!
  await shot("v04-01-title-screen.png");

  // Tap NEW GAME (x=108, y=307) -> ENTER CART (x=108, y=376) -> SKIP Tutorial (x=186, y=138)
  await tap(108, 307, 550);
  await tap(108, 376, 650);
  await tap(186, 138, 500);

  // 4-dir walk in Home Cart
  await test4Dir("home_cart", [
    ["LEFT", 72, 312],
    ["UP", 108, 286],
    ["RIGHT", 148, 312],
    ["DOWN", 108, 334],
  ]);

  // 2. REST hotspot in Home Cart (x=36, y=292)
  await tap(36, 292, 550);
  await shot("v04-06-rest-night.png");
  // Tap WAKE TO NIGHT 2 (x=108, y=288)
  await tap(108, 288, 650);

  // 3. Open SHOP (x=150, y=454) -> GIFTS tab (x=104, y=32) -> buy Spiced Lantern Tea & Pressed Moonflower
  await tap(150, 454, 550);
  await tap(104, 32, 450);
  // Buy 1st gift (Spiced Lantern Tea, 5T, x=186, y=198) & 2nd gift (Pressed Moonflower, 5T, x=186, y=244)
  await tap(186, 198, 450);
  await tap(186, 244, 450);

  // 4. Open POSTCARD PHOTO MODE (POSTCARD button in wardrobe right_vb: x=166, y=116)
  await tap(166, 116, 650);
  await shot("v04-05-postcard-mode.png");
  // Close Postcard (X button bottom-right: x=196, y=446)
  await tap(196, 446, 500);

  // 5. Open MAP (x=20, y=454) -> Tap MOONLIT BIG TOP (x=108, y=256)
  await tap(20, 454, 500);
  await tap(108, 256, 750);
  await shot("v04-02-big-top.png");

  // 4-dir walk in Moonlit Big Top
  await test4Dir("big_top", [
    ["LEFT", 68, 326],
    ["UP", 108, 296],
    ["RIGHT", 148, 326],
    ["DOWN", 108, 348],
  ]);

  // 6. Talk to Vesper at ringside (pos 36, 268 -> body center x=36, y=242) -> GIFT button (x=144, y=260) -> Give 1st gift
  await tap(36, 242, 600);
  await tap(172, 256, 500);
  await tap(108, 334, 550);
  await shot("v04-04-gift-giving.png");
  // Tap Leave (2nd button after gift reaction: x=108, y=366)
  await tap(108, 366, 500);

  // 7. Tap Center Ring Spotlight hotspot (x=108, y=264) -> Midnight Stage Show!
  await tap(108, 264, 600);
  // Pick 1st act (Moonlit Mime around x=108, y=246)
  await tap(108, 246, 500);
  // Advance Beat 1 -> Beat 2 -> Final Bow
  await tap(108, 246, 450);
  await tap(108, 246, 450);
  await tap(108, 246, 650);
  await shot("v04-03-stage-show.png");

  // 8. Reload page & verify Title Screen shows CONTINUE (NIGHT 2)
  await cdp("Page.reload");
  await sleep(4500);
  await shot("v04-07-reload-title.png");

  console.log("CONSOLE_ERRORS:", consoleErrors.length);
  if (consoleErrors.length) console.log(consoleErrors);
  console.log("PAGE_ERRORS:", pageErrors.length);
  if (pageErrors.length) console.log(pageErrors);
} finally {
  ws.close();
  chrome.kill("SIGKILL");
  server.close();
}
