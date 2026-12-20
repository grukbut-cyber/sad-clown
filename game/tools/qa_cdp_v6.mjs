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

const userDataDir = "/tmp/sad-clown-qa-v06-" + Date.now();
const dbgPort = 9251;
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
    await touchTap(lx, ly, 550);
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

  // 1. Title Screen -> NEW GAME -> ENTER CART -> SKIP Tutorial
  await tap(108, 307, 550);
  await tap(108, 376, 650);
  await tap(186, 138, 500);

  // 2. Open MAP (x=20, y=454) -> Starlit Station (6th zone button near y=336)
  await tap(20, 454, 550);
  await tap(108, 270, 850);
  await shot("v06-01-starlit-station.png");

  // 3. Verify 4-direction tap-to-walk on Starlit Station platform
  await test4Dir("station", [
    ["LEFT", 68, 316],
    ["UP", 104, 286],
    ["RIGHT", 142, 316],
    ["DOWN", 104, 344],
  ]);

  // 4. Open Brass Postbox (right: x=174, y=248), read Night 1 letter, collect enclosure
  await tap(174, 248, 650);
  await shot("v06-03-postbox-letter.png");
  // Tap COLLECT ENCLOSURE button (inside letter card at x=108, y=214)
  await tap(108, 214, 550);
  // Close Postbox (X at x=192, y=42)
  await tap(192, 42, 550);

  // 5. Tap Two-Character Banter duo (center-back: x=110, y=242)
  await tap(110, 242, 650);
  await shot("v06-04-duo-banter.png");
  // Step through 3 lines (> NEXT at bottom of banter card: x=108, y=407)
  await tap(108, 407, 450);
  await tap(108, 407, 450);
  await tap(108, 407, 550);
  // Pick first chime-in choice (x=108, y=378)
  await tap(108, 378, 550);
  // Tap > DONE (x=108, y=407)
  await tap(108, 407, 550);

  // 6. Open Troupe Notice Board (left: x=48, y=244) -> see "Share a Troupe Chat" ready to CLAIM!
  await tap(48, 244, 650);
  await shot("v06-02-notice-board.png");
  // Tap CLAIM button on first favor card (right side around x=166, y=150)
  await tap(166, 150, 550);
  // Close Notice Board (X at x=192, y=48)
  await tap(192, 48, 550);

  // 7. Reload page & verify persistence (Title Screen -> CONTINUE NIGHT 1)
  await cdp("Page.reload");
  await sleep(4500);
  await tap(108, 274, 800);

  console.log("CONSOLE_ERRORS:", consoleErrors.length);
  if (consoleErrors.length) console.log(consoleErrors);
  console.log("PAGE_ERRORS:", pageErrors.length);
  if (pageErrors.length) console.log(pageErrors);
} finally {
  ws.close();
  chrome.kill("SIGKILL");
  server.close();
}
