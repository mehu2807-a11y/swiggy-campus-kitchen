import os, time, shutil, subprocess, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
import imageio_ffmpeg

ROOT = r"d:\Swiggy"
RAW_VID_DIR = os.path.join(ROOT, "_raw_video")
OUT_MP4 = os.path.join(ROOT, "Swiggy_Campus_Kitchen_Demo.mp4")
FRAMES_DIR = os.path.join(ROOT, "_video_frames")

os.makedirs(RAW_VID_DIR, exist_ok=True)
if os.path.exists(FRAMES_DIR):
    shutil.rmtree(FRAMES_DIR)
os.makedirs(FRAMES_DIR, exist_ok=True)

# 1. Start local static server in background thread serving d:\Swiggy
class QuietHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)
    def log_message(self, format, *args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
port = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE_URL = f"http://127.0.0.1:{port}/index.html"
print(f"Local server running at {BASE_URL}")

HUD_JS = """
(() => {
  if (document.getElementById('demoHudWrap')) return;
  const style = document.createElement('style');
  style.textContent = `
    #demoCursor {
      position: fixed; left: 960px; top: 540px; z-index: 999999;
      width: 26px; height: 26px; margin: -13px 0 0 -13px;
      border-radius: 50%; background: rgba(255, 82, 0, 0.92);
      border: 3px solid #FFFFFF; box-shadow: 0 4px 18px rgba(255,82,0,0.65);
      pointer-events: none; transition: left 0.45s cubic-bezier(.22,1,.36,1), top 0.45s cubic-bezier(.22,1,.36,1), transform 0.14s ease;
    }
    #demoCursor.click { transform: scale(1.65); background: #1BA672; }
    #demoHudWrap {
      position: fixed; bottom: 22px; left: 50%; transform: translateX(-50%);
      z-index: 999998; pointer-events: none; width: min(92vw, 980px);
      display: flex; justify-content: center;
    }
    #demoHudCard {
      background: rgba(24, 28, 41, 0.93); backdrop-filter: blur(10px);
      color: #FFFFFF; border: 1.5px solid rgba(255, 130, 67, 0.65);
      border-radius: 9999px; padding: 12px 26px;
      box-shadow: 0 18px 46px rgba(0, 0, 0, 0.38);
      display: flex; align-items: center; gap: 14px;
      font-family: "Plus Jakarta Sans", system-ui, sans-serif;
    }
    #demoHudStep {
      background: #FF5200; color: #FFFFFF; font-size: 12px; font-weight: 800;
      letter-spacing: 0.08em; padding: 4px 11px; border-radius: 9999px; white-space: nowrap;
    }
    #demoHudText { font-size: 16px; font-weight: 700; color: #F8FAFC; }
  `;
  document.head.appendChild(style);
  const cur = document.createElement('div');
  cur.id = 'demoCursor';
  document.body.appendChild(cur);

  const hud = document.createElement('div');
  hud.id = 'demoHudWrap';
  hud.innerHTML = `<div id="demoHudCard"><span id="demoHudStep">INTRO</span><span id="demoHudText">Welcome to Swiggy Campus Kitchen</span></div>`;
  document.body.appendChild(hud);

  window.__setDemoHud = (step, text) => {
    document.getElementById('demoHudStep').textContent = step;
    document.getElementById('demoHudText').textContent = text;
  };
  window.__moveCursorTo = (x, y, clickIt) => {
    const c = document.getElementById('demoCursor');
    c.style.left = x + 'px';
    c.style.top = y + 'px';
    if (clickIt) {
      setTimeout(() => { c.classList.add('click'); setTimeout(() => c.classList.remove('click'), 220); }, 420);
    }
  };
})();
"""

def set_hud(page, step, text):
    page.evaluate("([s, t]) => { window.__setDemoHud && window.__setDemoHud(s, t); }", [step, text])

def glide_click(page, selector, wait_after=0.9):
    loc = page.locator(selector).first
    loc.scroll_into_view_if_needed()
    time.sleep(0.25)
    box = loc.bounding_box()
    if box:
        cx = box["x"] + box["width"] / 2
        cy = box["y"] + box["height"] / 2
        page.evaluate("([x, y]) => window.__moveCursorTo && window.__moveCursorTo(x, y, true)", [cx, cy])
        time.sleep(0.55)
    loc.click()
    time.sleep(wait_after)

def glide_fill(page, selector, value, wait_after=0.45):
    loc = page.locator(selector).first
    loc.scroll_into_view_if_needed()
    box = loc.bounding_box()
    if box:
        page.evaluate("([x, y]) => window.__moveCursorTo && window.__moveCursorTo(x, y, true)", [box["x"] + box["width"]/2, box["y"] + box["height"]/2])
        time.sleep(0.45)
    loc.fill(value)
    time.sleep(wait_after)

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(
            viewport={"width": 1600, "height": 900},
            record_video_dir=RAW_VID_DIR,
            record_video_size={"width": 1600, "height": 900}
        )
        page = context.new_page()
        page.goto(BASE_URL, wait_until="networkidle")
        page.evaluate(HUD_JS)

        # 1. Opening Storefront & Pincode Mapping (382355)
        set_hud(page, "1 / 8 · PINCODE STORE", "Opening Swiggy Campus Kitchen — mapped to IIT Gandhinagar (382355)")
        time.sleep(2.4)

        set_hud(page, "1 / 8 · PINCODE CHECK", "Testing an unmapped pincode (999999) locks ordering & opens Campus Waitlist")
        glide_fill(page, "#topPincodeInput", "999999", 0.4)
        glide_click(page, "#topPincodeForm button[type=submit]", 2.0)

        set_hud(page, "1 / 8 · RETURN TO 382355", "Switching back to 382355 restores the IIT Gandhinagar store")
        glide_click(page, "[data-switch-pin='382355']", 1.8)

        # 2. Checkout Window & Mess Menu Overview
        set_hud(page, "2 / 8 · CHECKOUT WINDOW", "Live 11 AM–3 PM Checkout Window + Verified Mess Menu (Keep Rice/Dal, Replace Lauki)")
        time.sleep(2.2)

        # 3. Scroll to Menu & Add Dishes
        set_hud(page, "3 / 8 · BROWSE & ADD", "Scrolling to tonight's menu & reserving Paneer Butter Masala (₹59) + Raita Combo (₹35)")
        page.evaluate("window.scrollTo({top: 880, behavior: 'smooth'})")
        time.sleep(1.3)
        glide_click(page, "[data-add-dish='paneer-butter']", 0.9)
        glide_click(page, "[data-add-dish='raita-gulab']", 1.0)

        set_hud(page, "3 / 8 · CART DRAWER", "Opening slide-out Cart Drawer with bill breakdown & proceeding to Checkout")
        glide_click(page, "#cartTriggerBtn", 1.6)
        glide_click(page, "#proceedCheckoutBtn", 1.6)

        # 4. Student Checkout Window
        set_hud(page, "4 / 8 · STUDENT CHECKOUT", "Step 1–3 Checkout: Pickup Desk, Student Coupon CAMPUS10 (−₹10) & Payment Mode")
        glide_fill(page, "#checkoutName", "Riya Patel", 0.4)
        glide_fill(page, "#checkoutPhone", "9876501234", 0.4)
        glide_fill(page, "#checkoutRoom", "Hostel B · 204", 0.4)
        glide_click(page, "[data-coupon='CAMPUS10']", 1.2)
        glide_click(page, "[data-pay-val='Campus Wallet']", 1.2)

        set_hud(page, "4 / 8 · PLACE ORDER", "Placing order for ₹84 — auto-generates single-use CK-XXXX pickup pass")
        glide_click(page, "#placeOrderBtn", 2.2)

        # 5. Extract Newly Created Pickup Code & Show QR Ticket
        order_code = page.locator(".ticket-code-big").first.inner_text().strip()
        set_hud(page, "5 / 8 · PICKUP PASS", f"Order {order_code} created! Status = Reserved until batch minimum locks at cutoff")
        time.sleep(2.4)
        glide_click(page, "#closeTicketModalBtn", 0.8)

        # 6. Restaurant Partner Portal: Confirm, Prepare, Mark Ready
        set_hud(page, "6 / 8 · KITCHEN LOGIN", "Signing into Restaurant Partner Portal (SpiceCraft Kitchen · PIN 382355)")
        glide_click(page, "#authTriggerBtn", 0.9)
        glide_click(page, "[data-auth-tab='restaurant']", 0.8)
        glide_fill(page, "#restIdInput", "kitchen@spicecraft.in", 0.35)
        glide_fill(page, "#restPassInput", "kitchen123", 0.35)
        glide_click(page, "#restSubmitBtn", 1.8)

        set_hud(page, "6 / 8 · PRODUCTION SHEET", "Kitchen views net batch kg & confirms all reserved orders for cooking")
        glide_click(page, "#batchConfirmAllBtn", 1.6)

        set_hud(page, "6 / 8 · PREP & READY", f"Kitchen transitions {order_code} from Confirmed → Preparing → Ready for 8 PM pickup")
        glide_click(page, "[data-rest-tab='orders']", 1.2)
        page.select_option(f"select[data-order-status='{order_code}']", "Preparing")
        time.sleep(1.1)
        page.select_option(f"select[data-order-status='{order_code}']", "Ready")
        time.sleep(1.3)

        # 7. Pickup Verification & Duplicate Scan Rejection
        set_hud(page, "7 / 8 · PICKUP SCANNER", f"8:00 PM Hostel Pickup: Scanning {order_code} verifies & marks meal Collected")
        glide_click(page, "[data-rest-tab='scanner']", 1.0)
        glide_fill(page, "#restScanInput", order_code, 0.5)
        glide_click(page, "#restScanBtn", 1.9)

        set_hud(page, "7 / 8 · DUPLICATE GUARD", f"Re-scanning {order_code} is automatically rejected to prevent double pickup!")
        glide_click(page, "#restScanBtn", 2.1)

        # 8. Admin Console: Stores Matrix & 60->61 Simulator
        set_hud(page, "8 / 8 · ADMIN CONSOLE", "Signing into Admin Console (PIN 382355 Ops, Pincode Matrix & 60→61 Simulator)")
        glide_click(page, "#restLogoutBtn", 0.8)
        glide_click(page, "#authTriggerBtn", 0.8)
        glide_click(page, "[data-auth-tab='admin']", 0.7)
        glide_fill(page, "#adminPhoneInput", "9699977086", 0.35)
        glide_fill(page, "#adminPassInput", "admin", 0.35)
        glide_click(page, "#adminAuthForm button[type=submit]", 1.6)

        glide_click(page, "[data-admin-tab='stores']", 1.8)
        glide_click(page, "[data-admin-tab='simulator']", 1.3)
        glide_click(page, "[data-sim-preset='61']", 2.0)

        set_hud(page, "COMPLETE · READY TO LAUNCH", "Full end-to-end flow: Order → Checkout → Kitchen Prep → QR Pickup → Admin Ops")
        glide_click(page, "#adminBackToStoreBtn", 2.2)

        video_path = page.video.path()
        context.close()
        browser.close()
finally:
    server.shutdown()

print("Raw recorded webm:", video_path)

# 2. Convert WebM -> Crisp Silent 1080p-compatible MP4 (-an removes any audio track)
ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
cmd = [
    ffmpeg_exe, "-y",
    "-i", video_path,
    "-ss", "0.4",             # trim initial blank navigation moment cleanly
    "-vf", "scale=1920:1080:flags=lanczos,fps=30",
    "-an",                    # strictly NO audio track
    "-c:v", "libx264",
    "-preset", "medium",
    "-crf", "20",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    OUT_MP4
]
subprocess.run(cmd, check=True)
print("Saved silent MP4:", OUT_MP4, "Size bytes:", os.path.getsize(OUT_MP4))

# 3. Extract 6 verification frames across the video to visually inspect
for idx, sec in enumerate([2, 12, 22, 33, 44, 54], 1):
    out_png = os.path.join(FRAMES_DIR, f"frame_{idx}.png")
    subprocess.run([ffmpeg_exe, "-y", "-ss", str(sec), "-i", OUT_MP4, "-frames:v", "1", out_png],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# Cleanup raw webm temp folder
shutil.rmtree(RAW_VID_DIR, ignore_errors=True)
print("Extracted frames:", sorted(os.listdir(FRAMES_DIR)))
