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

const userDataDir = "/tmp/sad-clown-qa-v09-" + Date.now();
const dbgPort = 9289;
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
  const SAFE = process.env.QA_SAFE === "1";
  await cdp("Page.navigate", { url: "http://127.0.0.1:" + port + "/?qa=v9" });
  await sleep(6500);
  const meta = JSON.parse(await evalJs("JSON.stringify({viewport: document.querySelector('meta[name=viewport]').content, css: document.getElementById('sad-clown-safe-area') ? document.getElementById('sad-clown-safe-area').textContent : '', bodyTouch: getComputedStyle(document.body).touchAction, bodySelect: getComputedStyle(document.body).webkitUserSelect || getComputedStyle(document.body).userSelect, bodyCallout: getComputedStyle(document.body).webkitTouchCallout, bodyBg: getComputedStyle(document.body).backgroundColor, manifest: !!document.querySelector('link[rel=manifest]')})"));
  console.log("HTML_META:", JSON.stringify({ viewport: meta.viewport, bodyTouch: meta.bodyTouch, bodySelect: meta.bodySelect, bodyCallout: meta.bodyCallout, bodyBg: meta.bodyBg, manifest: meta.manifest }));
  console.log("SAFE_AREA_CSS:", ["viewport-fit=cover", "env(safe-area-inset-top", "env(safe-area-inset-bottom", "env(safe-area-inset-left", "env(safe-area-inset-right", "touch-action: manipulation", "-webkit-user-select: none", "-webkit-touch-callout: none", "#17112B"].map(k => k + "=" + ((meta.viewport + meta.css).includes(k) ? "OK" : "MISSING")).join(" "));
  if (SAFE) {
    try {
      await cdp("Emulation.setSafeAreaInsetsOverride", { insets: { top: 59, bottom: 34, left: 0, right: 0 } });
      console.log("SAFE_AREA_OVERRIDE: applied top=59 bottom=34");
    } catch (e) { console.log("SAFE_AREA_OVERRIDE failed:", e.message); }
    await sleep(800);
  }
  const rectJs = "JSON.stringify((function(){var c=document.getElementById('canvas').getBoundingClientRect();var b=getComputedStyle(document.body);return {top:c.top,bottom:c.bottom,w:c.width,h:c.height,padTop:b.paddingTop,padBottom:b.paddingBottom,ih:window.innerHeight}})())";
  console.log("CANVAS_RECT:", await evalJs(rectJs));

  await tap(108, 307, 800);
  await sleep(800);
  await shot("v09-03-creator-retina.png");
  await tap(108, 424, 700);
  await tap(186, 138, 600);
  await sleep(600);
  await shot("v09-02-iphone-safearea-home" + (SAFE ? "-sim" : "") + ".png");
  let fresh = await state();
  console.log("FRESH_START tokens:", fresh.tokens, "night:", fresh.night);
  await test4Dir("home_cart", [
    ["LEFT", 72, 296],
    ["UP", 108, 268],
    ["RIGHT", 146, 296],
    ["DOWN", 108, 326],
  ]);

  await qa("seed");
  await qa("populate");
  await qa("zone:home_cart");
  await qa("open_info");
  await sleep(600);
  await qa("copy_code_ui");
  await sleep(500);
  let st = await state();
  console.log("COPY_UI status:", JSON.stringify(st.sb_status), "code_box_len:", st.sb_code_len);
  await evalJs("window.sadClownQA && window.sadClownQA('export_code')");
  await sleep(300);
  const code = String(await evalJs("window.__qaCode"));
  console.log("SAVE_CODE prefix:", code.slice(0, 12), "len:", code.length, "starts_SC1:", code.startsWith("SC1:"));
  const before = await state();
  const snap = (s) => JSON.stringify({ tokens: s.tokens, night: s.night, owned_companions: s.owned_companions, companion: s.companion, stamps: s.stamps, equipped: s.equipped, coat_dye: s.coat_dye, owned_items: s.owned_items, look: s.look, zone: s.zone });
  console.log("POPULATED:", snap(before));
  const [wx, wy] = toVp(110, 330);
  for (let k = 0; k < 8; k++) {
    await cdp("Input.dispatchMouseEvent", { type: "mouseWheel", x: wx, y: wy, deltaX: 0, deltaY: 300 });
    await sleep(120);
  }
  await sleep(400);
  await shot("v09-01-save-backup-ui.png");

  await qa("scramble");
  await sleep(400);
  const scrambled = await state();
  console.log("SCRAMBLED:", snap(scrambled));

  await qa("open_info");
  const bads = ["hello world", "SC1:!!!!notbase64", "SC1:" + Buffer.from('{"foo":1}').toString("base64"), "SC1:" + Buffer.from('[1,2,3]').toString("base64"), "SC1:" + code.slice(4, 60)];
  for (const bad of bads) {
    await evalJs("window.__qaRestoreInput = " + JSON.stringify(bad));
    await evalJs("window.sadClownQA && window.sadClownQA('fill_restore_ui')");
    await sleep(200);
    await qa("load_code_ui");
    await sleep(400);
    const res = await state();
    console.log("INVALID_CODE", JSON.stringify(bad.slice(0, 24)), "-> status:", JSON.stringify(res.sb_status), "tokens_unchanged:", res.tokens === scrambled.tokens, "night_unchanged:", res.night === scrambled.night);
  }
  await evalJs("window.__qaRestoreInput = " + JSON.stringify("SC2:abc"));
  await evalJs("window.sadClownQA && window.sadClownQA('restore')");
  await sleep(300);
  console.log("INVALID_DIRECT:", await evalJs("JSON.stringify(window.__qaRestoreResult)"));
  await qa("open_info");
  for (let k = 0; k < 8; k++) {
    await cdp("Input.dispatchMouseEvent", { type: "mouseWheel", x: wx, y: wy, deltaX: 0, deltaY: 300 });
    await sleep(100);
  }
  await shot("v09-04-invalid-code-rejected.png");

  const messy = code.slice(0, 40) + "\n" + code.slice(40);
  await evalJs("window.__qaRestoreInput = " + JSON.stringify(messy));
  await evalJs("window.sadClownQA && window.sadClownQA('fill_restore_ui')");
  await sleep(200);
  await qa("load_code_ui");
  await sleep(900);
  const restored = await state();
  console.log("RESTORED:", snap(restored), "status:", JSON.stringify(restored.sb_status));
  console.log("ROUNDTRIP_IDENTICAL:", snap(restored) === snap(before));
  await qa("open_info");
  for (let k = 0; k < 8; k++) {
    await cdp("Input.dispatchMouseEvent", { type: "mouseWheel", x: wx, y: wy, deltaX: 0, deltaY: 300 });
    await sleep(100);
  }
  await shot("v09-05-save-restored.png");

  await cdp("Page.navigate", { url: "http://127.0.0.1:" + port + "/?qa=v9" });
  await sleep(6500);
  await tap(108, 312, 900);
  await sleep(800);
  const reloaded = await state();
  console.log("AFTER_RELOAD:", snap(reloaded));
  console.log("RELOAD_PERSISTED:", reloaded.tokens === before.tokens && reloaded.night === before.night && JSON.stringify(reloaded.equipped) === JSON.stringify(before.equipped));

  const zones = [];
  for (const z of ["home_cart", "second_cart", "midway", "fortune_tent", "big_top", "station"]) {
    await qa("zone:" + z);
    await sleep(1200);
    const s = await state();
    zones.push(z + ":" + (s.zone === z ? "OK" : "FAIL") + (s.comp_visible ? "+comp" : "-comp"));
    if (z === "big_top") await shot("v09-06-companion-bigtop.png");
  }
  console.log("ZONES:", zones.join(" "));
  await qa("zone:station");
  await sleep(800);
  let s0 = await state();
  const cb = s0.comp_pos;
  await touchTap(60, 340, 1500);
  await sleep(800);
  s0 = await state();
  console.log("COMPANION_STATION followed:", Math.hypot(s0.comp_pos[0] - cb[0], s0.comp_pos[1] - cb[1]).toFixed(1), "px visible:", s0.comp_visible, "ambience:", s0.ambience);

  await evalJs("window.sadClownQA && window.sadClownQA('unlock_more')");
  await sleep(400);
  await qa("zone:home_cart");
  await qa("journal:scrapbook");
  await sleep(700);
  const js = await state();
  console.log("SCRAPBOOK open:", js.journal_open, "tab:", js.journal_tab, "stamps:", js.stamps);
  await shot("v09-07-scrapbook.png");

  console.log("CONSOLE_ERRORS:", consoleErrors.length, consoleErrors);
  console.log("PAGE_ERRORS:", pageErrors.length, pageErrors);
} finally {
  try { ws.close(); } catch {}
  try { chrome.kill("SIGKILL"); } catch {}
  server.close();
}
