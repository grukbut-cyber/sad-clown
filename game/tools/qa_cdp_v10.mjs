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

const userDataDir = "/tmp/sad-clown-qa-v10-" + Date.now();
const dbgPort = 9290;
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
if (!wsUrl) throw new Error("Failed to connect to Chrome CDP");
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
async function tap(lx, ly, waitMs = 350) {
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
async function qa(cmd) { await evalJs(`window.sadClownQA && window.sadClownQA(${JSON.stringify(cmd)})`); await sleep(450); }
async function state() { await evalJs("window.sadClownQA && window.sadClownQA('state')"); await sleep(150); return JSON.parse(await evalJs("JSON.stringify(window.__qaState || null)")); }

try {
  await cdp("Page.navigate", { url: "http://127.0.0.1:" + port + "/?qa=v10" });
  await sleep(6500);

  // 1. Check Title, Safe-Area CSS, Manifest, and Service Worker
  const meta = JSON.parse(await evalJs(`JSON.stringify({
    title: document.title,
    viewport: document.querySelector('meta[name=viewport]')?.content || '',
    hasSafeCss: !!document.getElementById('sad-clown-safe-area'),
    manifest: !!document.querySelector('link[rel=manifest]')
  })`));
  console.log("HTML_META:", JSON.stringify(meta));

  // Wait for Service Worker to install & activate
  const swStatus = await evalJs(`(async () => {
    if (!('serviceWorker' in navigator)) return { supported: false };
    const reg = await navigator.serviceWorker.ready;
    const keys = await caches.keys();
    return { supported: true, active: !!reg.active, state: reg.active?.state || 'none', caches: keys };
  })()`);
  console.log("SW_STATUS:", JSON.stringify(swStatus));

  // Verify every precached URL in sw.js returns HTTP 200
  const swText = fs.readFileSync(path.join(WEB_DIR, "sw.js"), "utf8");
  const match = swText.match(/PRECACHE_URLS\s*=\s*(\[[\s\S]*?\]);/);
  const urls = JSON.parse(match[1]);
  const urlChecks = [];
  for (const u of urls) {
    const clean = u === "./" ? "/" : "/" + u.replace(/^\.\//, "");
    const r = await fetch("http://127.0.0.1:" + port + clean);
    urlChecks.push(u + ":" + r.status);
  }
  console.log("PRECACHE_HTTP:", urlChecks.join(" "));

  // 2. Capture v1.0 Title Screen
  await shot("v10-01-title-screen.png");

  // Open Curtain Call from Title Screen & verify it opens cleanly
  await qa("open_curtain_call_title");
  const sTitleCc = await state();
  console.log("TITLE_CURTAIN_CALL:", JSON.stringify({ open: sTitleCc.curtain_call_open, has_playbill: sTitleCc.has_playbill }));
  // Return to Title Screen
  await qa("open_title");
  await sleep(300);

  // 3. New Game -> High-Res Character Creator -> Home Cart -> 4-dir Walk
  await tap(108, 285, 800); // NEW GAME button
  await sleep(600);
  await tap(108, 424, 700); // Confirm Creator
  await tap(186, 138, 600); // Close Tutorial
  await sleep(500);
  await test4Dir("home_cart", [
    ["LEFT", 42, 315],
    ["UP", 108, 250],
    ["RIGHT", 174, 315],
    ["DOWN", 108, 360],
  ]);

  // 4. Populate dressed twilight clown + Velvet Moth companion + stamps
  await qa("populate");
  await sleep(400);

  // Verify Companions Everywhere across zones
  const compZones = [];
  for (const z of ["home_cart", "midway", "big_top", "station"]) {
    await qa("zone:" + z);
    await sleep(300);
    const sz = await state();
    compZones.push(z + ":" + sz.companion + ":" + (sz.comp_visible ? "VIS" : "HID"));
  }
  console.log("COMPANIONS_ZONES:", compZones.join(" "));

  // Verify Scrapbook
  await qa("open_scrapbook");
  await sleep(300);
  const sScrap = await state();
  console.log("SCRAPBOOK:", JSON.stringify({ open: sScrap.journal_open, tab: sScrap.journal_tab, stamps: sScrap.stamps }));

  // 5. Open Bag -> Info, then open Curtain Call in-game (unlocks playbill_v10!)
  await qa("open_info");
  await sleep(300);
  await qa("open_curtain_call");
  await sleep(600);
  const sCc = await state();
  console.log("INGAME_CURTAIN_CALL:", JSON.stringify({ open: sCc.curtain_call_open, has_playbill: sCc.has_playbill, keepsakes_count: sCc.keepsakes_count }));
  await shot("v10-02-curtain-call-top.png");

  // Scroll Curtain Call down to Troupe Cast Roll Call + Archadia Studio Credits
  await qa("scroll_curtain_call");
  await sleep(500);
  await shot("v10-03-curtain-call-credits.png");

  // 6. v0.9 Save Backup & Restore Roundtrip
  await qa("close");
  await qa("export_code");
  const exportedCode = await evalJs("String(window.__qaCode || '')");
  console.log("EXPORT_CODE_PREFIX:", exportedCode.slice(0, 12), "LEN:", exportedCode.length);

  // Bad code rejected
  await evalJs("window.__qaRestoreInput = 'SC1:NOT_VALID_BASE64!!!';");
  await qa("restore");
  const badRes = await evalJs("JSON.stringify(window.__qaRestoreResult || null)");
  console.log("BAD_CODE_RESULT:", badRes);

  // Scramble then restore
  await qa("scramble");
  const sScrambled = await state();
  await evalJs(`window.__qaRestoreInput = ${JSON.stringify(exportedCode)};`);
  await qa("restore");
  const goodRes = await evalJs("JSON.stringify(window.__qaRestoreResult || null)");
  const sRestored = await state();
  console.log("RESTORE_ROUNDTRIP:", JSON.stringify({
    scrambledTokens: sScrambled.tokens,
    restoredTokens: sRestored.tokens,
    restoredNight: sRestored.night,
    restoredComp: sRestored.companion,
    restoredCoat: sRestored.equipped?.coat,
    restoredDye: sRestored.coat_dye,
    restoredPlaybill: sRestored.has_playbill,
    res: JSON.parse(goodRes),
  }));

  console.log("CONSOLE_ERRORS:", consoleErrors.length);
  if (consoleErrors.length) console.log("CONSOLE_ERR_LIST:", consoleErrors);
  console.log("PAGE_ERRORS:", pageErrors.length);
  if (pageErrors.length) console.log("PAGE_ERR_LIST:", pageErrors);
} finally {
  ws.close();
  chrome.kill();
  server.close();
}
