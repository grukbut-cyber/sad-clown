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

const userDataDir = "/tmp/sad-clown-qa-v05-" + Date.now();
const dbgPort = 9249;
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

try {
  await cdp("Page.navigate", { url: "http://127.0.0.1:" + port + "/" });
  await sleep(4800);

  // 1. Title Screen -> NEW GAME -> ENTER CART -> SKIP Tutorial
  await tap(108, 307, 550);
  await tap(108, 376, 650);
  await tap(186, 138, 500);

  // 2. Adopt Moon Cat from Companion Perch (PET hotspot at x=40, y=356)
  await tap(40, 356, 550);
  // Tap FREE button on Moon Cat (first row right side: x=176, y=132)
  await tap(176, 132, 550);
  // Close Companion Picker (X at x=192, y=52)
  await tap(192, 52, 500);

  // 3. Brew Midnight Tea (TEA hotspot at x=82, y=230)
  await tap(82, 230, 550);
  await shot("v05-01-home-companion-furniture.png");

  // 4. Open Antique Gramophone (MUSIC hotspot at x=132, y=166) -> select Starlight Nocturne
  await tap(132, 166, 550);
  // 4th button in Gramophone modal (Starlight Nocturne around x=108, y=296)
  await tap(108, 296, 550);
  await shot("v05-02-gramophone.png");
  // Close Gramophone (X at x=188, y=106)
  await tap(188, 106, 500);

  // 5. 4-dir tap-to-walk test in Home Cart
  await test4Dir("home_cart", [
    ["LEFT", 72, 312],
    ["UP", 108, 286],
    ["RIGHT", 148, 312],
    ["DOWN", 108, 334],
  ]);

  // 6. Rest -> Night 2 (Starfall Night!)
  await tap(36, 292, 550);
  await tap(108, 288, 700);
  await sleep(600);
  await shot("v05-03-weather-night.png");

  // 7. Rest -> Night 3 (Lantern Festival + unlocks Starlight Gala!)
  await tap(36, 292, 550);
  await tap(108, 288, 700);

  // 8. Open MAP (x=20, y=454) -> Moonlit Big Top (x=108, y=256)
  await tap(20, 454, 500);
  await tap(108, 256, 750);

  // 9. Trigger glowing STARLIGHT GALA banner hotspot (x=108, y=146)!
  await tap(108, 146, 650);
  await shot("v05-04-starlight-gala.png");
  // Advance Beat 1 -> Beat 2 -> Beat 3 -> Finale Reward Showcase (button at bottom of gala card: x=108, y=418)
  await tap(108, 418, 550);
  await tap(108, 418, 550);
  await tap(108, 418, 700);
  await shot("v05-05-gala-outfit-crown.png");
  // Return to Big Top
  await tap(108, 418, 550);

  // 10. Return to Home Cart -> unlock Second Cart (BOLD >= 4 from Gala Coat & Crown!) -> Keepsake Wall!
  await tap(20, 454, 500);
  await tap(108, 115, 700);
  // Tap Right-Corner Door (x=182, y=232) to open & enter Second Cart!
  await tap(182, 232, 800);
  // Tap Keepsake Wall hotspot in Second Cart (x=156, y=148)
  await tap(156, 148, 650);
  await shot("v05-06-keepsake-wall.png");
  // Close Keepsake Wall (X at x=192, y=42)
  await tap(192, 42, 450);

  // 11. Reload page & verify persistence (Title Screen -> Continue Night 3)
  await cdp("Page.reload");
  await sleep(4500);
  // Tap CONTINUE (NIGHT 3) at x=108, y=274
  await tap(108, 274, 700);

  console.log("CONSOLE_ERRORS:", consoleErrors.length);
  if (consoleErrors.length) console.log(consoleErrors);
  console.log("PAGE_ERRORS:", pageErrors.length);
  if (pageErrors.length) console.log(pageErrors);
} finally {
  ws.close();
  chrome.kill("SIGKILL");
  server.close();
}
