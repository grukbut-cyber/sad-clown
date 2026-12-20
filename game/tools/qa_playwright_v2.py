import asyncio, threading, http.server, socketserver
from pathlib import Path
from playwright.async_api import async_playwright

WEB_DIR = "/workspace/projects/sad-clown/web-export"
SHOT_DIR = Path("/workspace/projects/sad-clown/screenshots")
SHOT_DIR.mkdir(parents=True, exist_ok=True)

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)
    def log_message(self, format, *args):
        pass

httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
port = httpd.server_address[1]
t = threading.Thread(target=httpd.serve_forever, daemon=True)
t.start()

# Logical 216x468 -> viewport 390x844
VW, VH = 390, 844
LW, LH = 216, 468
def to_vp(lx, ly):
    return (lx * VW / LW, ly * VH / LH)

async def tap(page, lx, ly, wait=0.55):
    x, y = to_vp(lx, ly)
    await page.mouse.click(x, y)
    await asyncio.sleep(wait)

async def main():
    console_errors = []
    page_errors = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl"])
        ctx = await browser.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=2)
        page = await ctx.new_page()
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        await page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")
        # Wait for Godot canvas to boot & render Character Creator
        await page.wait_for_selector("canvas", timeout=30000)
        await asyncio.sleep(4.0)

        # 1. Character Creator screenshot
        await page.screenshot(path=str(SHOT_DIR / "01-character-creator.png"))
        print("Captured 01-character-creator.png")

        # Test cycling a look option (e.g., makeup >) then tap ENTER TRAIN CART (bottom of creator panel ~ y=444)
        await tap(page, 108, 444, wait=1.0)
        # Fallback tap slightly higher if needed
        await tap(page, 108, 430, wait=0.8)

        # 2. Home Train Cart screenshot
        await page.screenshot(path=str(SHOT_DIR / "02-home-cart.png"))
        print("Captured 02-home-cart.png")

        # Open MAP (bottom-left button: x=28, y=454)
        await tap(page, 28, 454, wait=0.8)
        # Tap LANTERN MIDWAY (3rd zone button in map overlay: y ~ 260)
        await tap(page, 108, 255, wait=1.2)

        # 3. Lantern Midway night zone screenshot
        await page.screenshot(path=str(SHOT_DIR / "03-night-zone.png"))
        print("Captured 03-night-zone.png")

        # Tap VESPER (on boardwalk left: x=78, y=260; camera starts at x=132 so screen_x = 78 - (132 - 108) = 54)
        await tap(page, 54, 260, wait=1.0)
        # 4. Encounter Dialogue screenshot
        await page.screenshot(path=str(SHOT_DIR / "04-encounter-dialogue.png"))
        print("Captured 04-encounter-dialogue.png")

        # Choose first dialogue option (y ~ 340) then close/continue (y ~ 420)
        await tap(page, 108, 345, wait=0.8)
        await tap(page, 108, 420, wait=0.8)

        # Open SHOP (bottom bar 3rd button: x=136, y=454)
        await tap(page, 136, 454, wait=1.0)
        # 5. Wardrobe & Shop screenshot
        await page.screenshot(path=str(SHOT_DIR / "05-wardrobe-shop.png"))
        print("Captured 05-wardrobe-shop.png")

        # Close shop (top-right X button: x=198, y=32)
        await tap(page, 198, 32, wait=0.8)

        # Walk right in Midway to pick up Crowbar (hold ArrowRight)
        await page.keyboard.down("ArrowRight")
        await asyncio.sleep(3.8)
        await page.keyboard.up("ArrowRight")
        await asyncio.sleep(0.5)
        # Tap Crowbar on right edge (world x=394, cam x=324 -> screen x = 394 - (324 - 108) = 178, y=344)
        await tap(page, 178, 344, wait=1.0)

        # Fast travel back to Home Train Cart via MAP
        await tap(page, 28, 454, wait=0.8)
        await tap(page, 108, 180, wait=1.0)

        # Tap Right-Corner Door (x=182, y=230) to unlock & enter Second Cart!
        await tap(page, 182, 230, wait=1.2)
        # 6. Second Cart screenshot
        await page.screenshot(path=str(SHOT_DIR / "06-second-cart.png"))
        print("Captured 06-second-cart.png")

        # Pick up Crescent Clown Hat in Second Cart (x=146, y=250)
        await tap(page, 146, 250, wait=1.0)

        # Reload page to verify save persistence!
        await page.reload(wait_until="networkidle")
        await page.wait_for_selector("canvas", timeout=30000)
        await asyncio.sleep(3.5)
        await page.screenshot(path=str(SHOT_DIR / "07-after-reload.png"))
        print("Captured 07-after-reload.png")

        await browser.close()

    httpd.shutdown()
    print(f"CONSOLE_ERRORS: {len(console_errors)}")
    for e in console_errors: print("  ERR:", e)
    print(f"PAGE_ERRORS: {len(page_errors)}")
    for e in page_errors: print("  PERR:", e)

asyncio.run(main())
