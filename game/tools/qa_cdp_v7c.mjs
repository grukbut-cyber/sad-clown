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

const userDataDir = "/tmp/sad-clown-qa-v07c-" + Date.now();
const dbgPort = 9264;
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

try {
  await cdp("Page.navigate", { url: "http://127.0.0.1:" + port + "/" });
  await sleep(4500);

  // Title Screen -> NEW GAME -> Character Creator
  await tap(108, 307, 600);

  // 1. Petite + Petite height + Subtle bust
  await tap(64, 220, 250);
  await tap(64, 220, 250);
  await tap(64, 242, 250);
  await tap(64, 264, 350);
  await shot("v07c-01-creator-petite-subtle.png");

  // 2. Curvy + Average height + Dramatic bust
  await tap(196, 220, 250);
  await tap(196, 220, 250);
  await tap(196, 242, 250);
  await tap(196, 264, 250);
  await tap(196, 264, 250);
  await tap(196, 264, 350);
  await shot("v07c-02-creator-curvy-dramatic.png");

  // 3. Full-Figured + Tall height + Full bust + Jaw bob (4) + Antique gold/blonde (3)
  await tap(196, 220, 250);
  await tap(196, 220, 250);
  await tap(196, 242, 250);
  await tap(64, 264, 250);
  for (let i = 0; i < 4; i++) await tap(196, 308, 220);
  for (let i = 0; i < 3; i++) await tap(196, 330, 220);
  await sleep(300);
  await shot("v07c-03-creator-fullfigured-blonde-bob.png");

  // 4. Enter Train Cart -> Skip Tutorial -> 4-dir Home Cart Walk
  await tap(108, 382, 600);
  await tap(186, 138, 500);
  await test4Dir("home_cart", [
    ["LEFT", 72, 296],
    ["UP", 108, 268],
    ["RIGHT", 146, 296],
    ["DOWN", 108, 326],
  ]);
  await shot("v07c-04-home-cart-walk.png");

  console.log("CONSOLE_ERRORS:", consoleErrors.length, consoleErrors);
  console.log("PAGE_ERRORS:", pageErrors.length, pageErrors);
} finally {
  try { ws.close(); } catch {}
  try { chrome.kill("SIGKILL"); } catch {}
  server.close();
}
