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

const userDataDir = "/tmp/sad-clown-qa-v07b2-" + Date.now();
const dbgPort = 9262;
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
  await sleep(4500);

  // 1. Title Screen -> NEW GAME -> Character Creator (Female goth star-bodysuit base!)
  await tap(108, 307, 600);
  await shot("v07b-01-creator-female.png");

  // 2. Cycle BODY > to Male, HAIR >, COLOR >, MAKEUP >
  await tap(196, 198, 400);
  await tap(196, 308, 350);
  await tap(196, 330, 350);
  await tap(196, 352, 400);
  await shot("v07b-02-creator-male.png");

  // Back to Female + signature Gothic Ponytail + Midnight + Gothic Tear
  await tap(64, 198, 350);
  await tap(64, 308, 300);
  await tap(64, 330, 300);
  await tap(64, 352, 350);

  // ENTER TRAIN CART -> SKIP Tutorial
  await tap(108, 382, 600);
  await tap(186, 138, 500);

  // 3. Verify 4-direction touch walk in Home Cart with new goth-circus Female walking sprite!
  await test4Dir("home_cart", [
    ["LEFT", 72, 296],
    ["UP", 108, 268],
    ["RIGHT", 146, 296],
    ["DOWN", 108, 326],
  ]);
  await shot("v07b-05-home-cart-walk.png");

  // 4. Open BAG (x=110, y=454) -> Equip Patchwork Duster (+1 COZY, row 1: y=218) + Rust Skirt (+1 COZY, row 5: y=338) + Soft Nightcap (+1 COZY, row 7: y=398)
  await tap(110, 454, 500);
  await tap(192, 218, 450); // Equip Patchwork Duster (+1 COZY)
  await tap(192, 338, 450); // Equip Rust Skirt (+1 COZY)
  await tap(192, 398, 450); // Equip Soft Nightcap (+1 COZY) -> COZY=4 -> MOOD: COZY!
  await shot("v07b-03-wardrobe-cozy-outfit.png");

  // 5. Switch to SHOP tab (x=66, y=31) -> filter COAT (x=68, y=194) -> buy & equip Ringmaster Jacket (+2 BOLD)
  await tap(66, 31, 450);
  await tap(68, 194, 450);
  // Row 2 in SHOP COAT is Ringmaster Jacket (y=248), Row 1 is Velvet Opera Coat (y=218)
  await tap(192, 248, 450); // Buy Ringmaster Jacket (+2 BOLD)
  await tap(192, 248, 450); // Equip Ringmaster Jacket
  // Switch to HAT filter (x=148, y=194) -> Row 1 is Ticket-Stub Top Hat (+2 BOLD, y=218)
  await tap(148, 194, 450);
  await tap(192, 218, 450); // Buy Top Hat (+2 BOLD)
  await tap(192, 218, 450); // Equip Top Hat -> BOLD=5 -> MOOD: BOLD!
  await shot("v07b-04-wardrobe-bold-crown.png");

  console.log("CONSOLE_ERRORS:", consoleErrors.length);
  console.log("PAGE_ERRORS:", pageErrors.length);
  if (consoleErrors.length) console.log("Console errors:", consoleErrors);
  if (pageErrors.length) console.log("Page errors:", pageErrors);
} finally {
  ws.close();
  chrome.kill();
  server.close();
}
