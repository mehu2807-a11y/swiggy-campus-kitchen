import os, json
from pptx import Presentation
from pptx.util import Pt, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn
from lxml import etree

with open(r"d:\Swiggy\survey_stats.json", "r", encoding="utf-8") as f:
    STATS = json.load(f)

ORANGE = RGBColor(0xFF, 0x52, 0x00)
AMBER = RGBColor(0xFC, 0x80, 0x19)
SOFT_OR = RGBColor(0xFF, 0xED, 0xE3)
WARM_BG = RGBColor(0xFF, 0xF8, 0xF4)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CHARCOAL = RGBColor(0x1F, 0x24, 0x33)
DARK_2 = RGBColor(0x2B, 0x31, 0x46)
SLATE = RGBColor(0x4B, 0x50, 0x63)
MUTED = RGBColor(0x7B, 0x80, 0x90)
BORDER = RGBColor(0xEA, 0xE4, 0xDF)
GREEN = RGBColor(0x1B, 0xA6, 0x72)
GREEN_BG = RGBColor(0xE8, 0xF7, 0xF0)
RED = RGBColor(0xE2, 0x37, 0x44)
RED_BG = RGBColor(0xFE, 0xEC, 0xEE)
AMBER_BG = RGBColor(0xFE, 0xF3, 0xC7)
AMBER_TXT = RGBColor(0x92, 0x40, 0x0E)
BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)
BLUE = RGBColor(0x25, 0x63, 0xEB)

FONT = "Segoe UI"
HERO_IMG = r"d:\Swiggy\assets\hero-plate.jpg"
PANEER_IMG = r"d:\Swiggy\assets\paneer.jpg"
DAL_IMG = r"d:\Swiggy\assets\dal-makhani.jpg"
CHART_S1 = r"d:\Swiggy\charts\chart_s1_abc.png"
CHART_S4_WF = r"d:\Swiggy\charts\chart_s4_waterfall.png"
CHART_S4_CL = r"d:\Swiggy\charts\chart_s4_cliff.png"

prs = Presentation()
prs.slide_width = Cm(33.87)
prs.slide_height = Cm(19.05)
BLANK = prs.slide_layouts[6]
TOTAL = 5

def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color

def set_opacity(shape, alpha_pct):
    spPr = shape._element.spPr
    sf = spPr.find(qn("a:solidFill"))
    if sf is None: return
    clr = sf.find(qn("a:srgbClr"))
    if clr is None: return
    for old in clr.findall(qn("a:alpha")): clr.remove(old)
    a = OxmlElement("a:alpha")
    a.set("val", str(int(alpha_pct * 1000)))
    clr.append(a)

def add_morph(slide, speed="med"):
    sld = slide._element
    xml = (
        f'<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
        f'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        f'xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main">'
        f'<mc:Choice Requires="p159"><p:transition spd="{speed}" advClick="1"><p159:morph option="byObject"/></p:transition></mc:Choice>'
        f'<mc:Fallback><p:transition spd="{speed}" advClick="1"><p:fade/></p:transition></mc:Fallback>'
        f'</mc:AlternateContent>'
    )
    ac = etree.fromstring(xml)
    ext = sld.find(qn("p:extLst"))
    sld.insert(list(sld).index(ext), ac) if ext is not None else sld.append(ac)

def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text

def add_rect(slide, name, x, y, w, h, fill=None, border=None, border_pt=1.0, rounded=False, opacity=100):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE, Cm(x), Cm(y), Cm(w), Cm(h))
    sh.name = name
    if rounded:
        try: sh.adjustments[0] = 0.08
        except Exception: pass
    if fill is None: sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
        if opacity < 100: set_opacity(sh, opacity)
    if border is None: sh.line.fill.background()
    else: sh.line.color.rgb = border; sh.line.width = Pt(border_pt)
    sh.shadow.inherit = False
    return sh

def add_circle(slide, name, x, y, d, fill, opacity=100):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, Cm(x), Cm(y), Cm(d), Cm(d))
    sh.name = name
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if opacity < 100: set_opacity(sh, opacity)
    sh.line.fill.background(); sh.shadow.inherit = False
    return sh

def add_text(slide, name, x, y, w, h, text, size=14, color=CHARCOAL, bold=False, align=PP_ALIGN.LEFT, line_spacing=1.18):
    tb = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tb.name = name
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = Cm(0.05); tf.margin_right = Cm(0.05)
    tf.margin_top = Cm(0.02); tf.margin_bottom = Cm(0.02)
    p = tf.paragraphs[0]; p.alignment = align; p.line_spacing = line_spacing
    r = p.add_run(); r.text = text; r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return tb

def add_pill(slide, name, x, y, w, h, text, bg, fg, size=9.5, bold=True):
    sh = add_rect(slide, name, x, y, w, h, fill=bg, rounded=True)
    try: sh.adjustments[0] = 0.5
    except Exception: pass
    tf = sh.text_frame; tf.word_wrap = False; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text; r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = fg
    return sh

def add_pic(slide, name, path, x, y, w):
    pic = slide.shapes.add_picture(path, Cm(x), Cm(y), width=Cm(w))
    pic.name = name
    return pic

def add_footer(slide, n, text, dark=False):
    fg = RGBColor(0xA6, 0xAC, 0xBC) if dark else MUTED
    add_text(slide, f"#s{n}-ft", 1.3, 18.05, 28.0, 0.7, text, size=8.5, color=fg)
    add_text(slide, f"#s{n}-pg", 29.8, 18.05, 2.8, 0.7, f"{n} / {TOTAL}", size=9, color=(AMBER if dark else ORANGE), bold=True, align=PP_ALIGN.RIGHT)

def add_actors(slide, orb_pos, orb_d, orb_op, stripe_x, stripe_w, dot_pos, plate_spec=None, dark=False):
    add_circle(slide, "!!scene-orb", orb_pos[0], orb_pos[1], orb_d, ORANGE, opacity=orb_op)
    add_rect(slide, "!!scene-stripe", stripe_x, 0.0, stripe_w, 0.28, fill=ORANGE)
    add_circle(slide, "!!scene-dot", dot_pos[0], dot_pos[1], 1.1, AMBER, opacity=(40 if dark else 28))
    if plate_spec:
        add_pic(slide, "!!actor-plate", HERO_IMG, plate_spec[0], plate_spec[1], plate_spec[2])

# ==========================================================================
# SLIDE 1 — Campus Insight (Short, Punchy + Survey + Links)
# ==========================================================================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, CHARCOAL)
add_actors(s1, (21.5, -2.5), 17.5, 16, 0.0, 12.0, (1.3, 16.75), (19.8, 2.5, 12.6), dark=True)

add_pill(s1, "#s1-ey", 1.35, 1.3, 8.6, 0.78, "FOOD FOR THOUGHT 2.0  ·  SWIGGY CAMPUS KITCHEN", DARK_2, AMBER, size=9.0)
add_text(s1, "#s1-t", 1.35, 2.35, 17.0, 2.8, "Swiggy Campus\nKitchen", size=38, color=WHITE, bold=True, line_spacing=1.05)
add_text(s1, "#s1-h", 1.35, 5.45, 16.8, 1.4, "What if dinner is fine —\nexcept for the sabzi?", size=19, color=AMBER, bold=True, line_spacing=1.18)
add_text(s1, "#s1-s", 1.35, 7.15, 16.4, 1.3, "Students already paid for rice, roti & dal. Buying a ₹150–₹200 second meal to replace one item is expensive.", size=13, color=RGBColor(0xD3, 0xD7, 0xE2))

add_rect(s1, "#s1-kpi", 1.35, 8.85, 16.5, 3.35, fill=DARK_2, rounded=True)
add_text(s1, "#s1-kn", 1.8, 9.2, 5.6, 1.65, f"{STATS['X_yes']} / {STATS['N']}", size=40, color=ORANGE, bold=True)
add_text(s1, "#s1-kp", 1.8, 10.85, 5.2, 0.7, f"{STATS['X_pct']}% of respondents", size=11.5, color=WHITE, bold=True)
add_text(s1, "#s1-kc", 7.35, 9.15, 10.1, 2.75,
         "kept part of their mess dinner but wanted to replace JUST ONE item in the last 7 days.\n\nDecision: Top barrier was 3 PM cutoff (32%) — extend to 4 PM.",
         size=10.5, color=RGBColor(0xE2, 0xE6, 0xF0), line_spacing=1.25)

add_rect(s1, "#s1-chbg", 19.6, 12.15, 12.95, 5.45, fill=WHITE, rounded=True)
add_pic(s1, "#s1-ch", CHART_S1, 20.15, 12.45, 11.4)

add_pill(s1, "#s1-p1", 1.35, 12.65, 5.2, 0.82, "Keep the mess.", WHITE, CHARCOAL, size=12)
add_pill(s1, "#s1-p2", 6.85, 12.65, 5.8, 0.82, "Upgrade the meal.", ORANGE, WHITE, size=12)
gh_p = add_pill(s1, "#s1-gh", 1.35, 13.9, 16.8, 0.78, "Repo: https://github.com/mehu2807-a11y/swiggy-campus-kitchen  ↗", DARK_2, AMBER, size=8.4)
gh_p.click_action.hyperlink.address = "https://github.com/mehu2807-a11y/swiggy-campus-kitchen"
xl_p = add_pill(s1, "#s1-xl", 1.35, 14.85, 16.8, 0.78, "Survey: .../swiggy-campus-kitchen/blob/main/IITGN_Survey_Results.xlsx  ↗", RGBColor(0x1E, 0x3A, 0x30), GREEN, size=8.0)
xl_p.click_action.hyperlink.address = "https://github.com/mehu2807-a11y/swiggy-campus-kitchen/blob/main/IITGN_Survey_Results.xlsx"
add_footer(s1, 1, "IIT Gandhinagar · Palaj (382355)  |  22 Dec 2026  |  Google Form survey (N = 53; 1 Yes+N/A on Q4)", dark=True)
add_notes(s1, "Hook with the hostel dinner dilemma: keep rice, roti & dal, replace only the sabzi. 45/53 (84.9%) students wanted this in the past 7 days.")

# ==========================================================================
# SLIDE 2 — Proposed Solution: Mess++
# ==========================================================================
s2 = prs.slides.add_slide(BLANK)
set_bg(s2, WARM_BG); add_morph(s2)
add_actors(s2, (-5.5, 9.5), 14.0, 11, 11.0, 12.0, (31.2, 2.2), (22.2, 10.2, 9.8))

add_pill(s2, "#s2-k", 1.35, 1.15, 5.8, 0.72, "02  ·  PROPOSED SOLUTION", SOFT_OR, ORANGE, size=9.2)
add_text(s2, "#s2-t", 1.35, 2.05, 20.5, 1.3, "Keep the mess. Upgrade the meal.", size=29, color=CHARCOAL, bold=True)
add_text(s2, "#s2-l", 1.35, 3.35, 19.6, 1.4, "1 pincode (382355) = 1 Campus Kitchen store. Students book one sealed 150 g side before cutoff; 1 vetted kitchen cooks a confirmed batch for 8 PM pickup.", size=13, color=SLATE, line_spacing=1.28)

cols = [
    ("ALREADY ON PLATE", "Rice, roti, dal\n& lauki sabzi", "Paid mess base stays — zero double meals.", WHITE, BORDER, CHARCOAL),
    ("CHOOSE AN ADD-ON", "Paneer ₹59 or\nDal Makhani ₹39", "150 g side cooked fresh by 1 approved kitchen.", ORANGE, ORANGE, WHITE),
    ("CHECKOUT & PICKUP", "11 AM – 3 PM\n→ 8:00 PM Drop", "No group chat. Single-use QR code pass.", WHITE, BORDER, CHARCOAL),
]
for i, (k, h, b, bgc, bdc, txc) in enumerate(cols):
    cx = 1.35 + i * 6.3
    add_rect(s2, f"#s2-c-{i}", cx, 5.2, 5.85, 4.85, fill=bgc, border=bdc, rounded=True)
    add_text(s2, f"#s2-ck-{i}", cx + 0.4, 5.55, 5.05, 0.5, k, size=8.8, color=(SOFT_OR if i == 1 else ORANGE), bold=True)
    add_text(s2, f"#s2-ch-{i}", cx + 0.4, 6.18, 5.05, 1.5, h, size=14.8, color=txc, bold=True, line_spacing=1.2)
    add_text(s2, f"#s2-cb-{i}", cx + 0.4, 7.95, 5.05, 1.8, b, size=10.4, color=(WHITE if i == 1 else SLATE), line_spacing=1.26)

add_rect(s2, "#s2-f1", 1.35, 10.6, 9.1, 4.8, fill=WHITE, border=BORDER, rounded=True)
add_pic(s2, "#s2-f1i", PANEER_IMG, 1.65, 11.0, 3.85)
add_text(s2, "#s2-f1t", 5.8, 10.95, 4.35, 1.15, "Paneer Butter Masala\n150 g · 14 g protein", size=11.8, color=CHARCOAL, bold=True)
add_text(s2, "#s2-f1p", 5.8, 12.2, 4.2, 1.0, "₹59", size=25, color=ORANGE, bold=True)
add_text(s2, "#s2-f1s", 5.8, 13.45, 4.35, 1.5, "vs ₹189 full outside meal\nAuto-reversed if min missed", size=9.2, color=MUTED)

add_rect(s2, "#s2-f2", 10.85, 10.6, 9.1, 4.8, fill=WHITE, border=BORDER, rounded=True)
add_pic(s2, "#s2-f2i", DAL_IMG, 11.15, 11.0, 3.85)
add_text(s2, "#s2-f2t", 15.3, 10.95, 4.35, 1.15, "Dal Makhani\n150 g · Value Pick", size=11.8, color=CHARCOAL, bold=True)
add_text(s2, "#s2-f2p", 15.3, 12.2, 4.2, 1.0, "₹39", size=25, color=ORANGE, bold=True)
add_text(s2, "#s2-f2s", 15.3, 13.45, 4.35, 1.5, "Live web app deployed:\nPIN 382355 (IITGN)", size=9.2, color=MUTED)

add_rect(s2, "#s2-ph", 22.8, 1.15, 9.1, 8.8, fill=CHARCOAL, rounded=True)
add_rect(s2, "#s2-sc", 23.15, 1.5, 8.4, 8.1, fill=WHITE, rounded=True)
add_pill(s2, "#s2-pp", 23.5, 1.85, 7.7, 0.72, "PIN 382355 · IIT GANDHINAGAR", SOFT_OR, ORANGE, size=8.5)
add_text(s2, "#s2-phh", 23.5, 2.75, 7.7, 0.9, "Mess++ Tonight", size=15.5, color=CHARCOAL, bold=True)
add_text(s2, "#s2-phm", 23.5, 3.55, 7.7, 0.8, "✓ Rice  ✓ Roti  ✓ Dal  ✕ Lauki", size=10.2, color=GREEN, bold=True)
add_rect(s2, "#s2-phi", 23.5, 4.35, 7.7, 1.75, fill=WARM_BG, border=ORANGE, rounded=True)
add_text(s2, "#s2-phit", 23.85, 4.55, 7.0, 1.35, "Paneer Butter Masala (150 g)\n₹59  ·  Batch 48 / 60  ✓ Min met", size=11, color=CHARCOAL, bold=True)
add_pill(s2, "#s2-phs", 23.5, 6.4, 7.7, 0.75, "Reserved · Awaiting batch lock", AMBER_BG, AMBER_TXT, size=9)
cta_p = add_pill(s2, "#s2-phc", 23.5, 7.45, 7.7, 0.95, "Try Live Site ↗", ORANGE, WHITE, size=11.5)
cta_p.click_action.hyperlink.address = "https://mehu2807-a11y.github.io/swiggy-campus-kitchen/"

add_pill(s2, "#s2-bot", 1.35, 16.0, 18.6, 0.9, "Live Prototype: https://mehu2807-a11y.github.io/swiggy-campus-kitchen/", WHITE, CHARCOAL, size=10.2)
add_footer(s2, 2, "Illustrative menu & prices — replace with dated written kitchen quotes before launch.")
add_notes(s2, "Present Mess++ and the working IIT Gandhinagar (382355) web app.")

# ==========================================================================
# SLIDE 3 — Operating Model
# ==========================================================================
s3 = prs.slides.add_slide(BLANK)
set_bg(s3, WHITE); add_morph(s3)
add_actors(s3, (25.0, 11.2), 15.0, 9, 21.87, 12.0, (1.5, 2.2), (36.0, 10.6, 10.6))

add_pill(s3, "#s3-k", 1.35, 1.15, 6.2, 0.72, "03  ·  OPERATING MODEL", SOFT_OR, ORANGE, size=9.2)
add_text(s3, "#s3-t", 1.35, 2.05, 30.5, 1.45, "60 individual choices become one kitchen batch.", size=36, color=CHARCOAL, bold=True)

stages = [
    ("STAGE 01", "Before Booking", "Verify mess menu, forecast demand & compare written quotes.", "LIVE / MANUAL", BLUE_BG, BLUE),
    ("STAGE 02", "11 AM – 3 PM", "Students book individually inside Checkout Window at fixed price.", "LIVE WEB APP", SOFT_OR, ORANGE),
    ("STAGE 03", "3:00 PM Cutoff", "Check minimum (34), trip cap (60) & release confirmed batch.", "SIMULATED RULE", AMBER_BG, AMBER_TXT),
    ("STAGE 04", "8:00 PM Pickup", "Scan single-use CK-XXXX QR pass; reject duplicate scans.", "TEAM-BUILT", GREEN_BG, GREEN),
]
for i, (sl, tm, ds, bd, bbg, bfg) in enumerate(stages):
    sx = 1.35 + i * 8.05
    add_rect(s3, f"#s3-s-{i}", sx, 4.3, 7.15, 5.1, fill=WARM_BG, border=BORDER, rounded=True)
    add_text(s3, f"#s3-sn-{i}", sx + 0.4, 4.65, 3.2, 0.5, sl, size=9, color=ORANGE, bold=True)
    add_text(s3, f"#s3-st-{i}", sx + 0.4, 5.25, 6.3, 0.8, tm, size=17.5, color=CHARCOAL, bold=True)
    add_text(s3, f"#s3-sd-{i}", sx + 0.4, 6.18, 6.3, 1.9, ds, size=11.5, color=SLATE, line_spacing=1.28)
    add_pill(s3, f"#s3-sb-{i}", sx + 0.4, 8.25, 3.7, 0.68, bd, bbg, bfg, size=8.2)
    if i < 3: add_text(s3, f"#s3-ar-{i}", sx + 7.22, 6.2, 0.78, 0.9, "→", size=24, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)

add_rect(s3, "#s3-by", 1.35, 10.35, 15.1, 2.35, fill=GREEN_BG, border=GREEN, border_pt=1.5, rounded=True)
add_text(s3, "#s3-byt", 1.85, 10.68, 14.0, 0.75, "✓  MINIMUM MET (≥ 34 Portions)  →  CONFIRM & COOK", size=14, color=GREEN, bold=True)
add_text(s3, "#s3-byb", 1.85, 11.42, 14.0, 0.95, "Kitchen gets exact production sheet (60 × 150 g = 9.0 kg). Sealed batch dispatches at 7:15 PM.", size=11.0, color=CHARCOAL)

add_rect(s3, "#s3-bn", 17.4, 10.35, 15.1, 2.35, fill=RED_BG, border=RED, border_pt=1.5, rounded=True)
add_text(s3, "#s3-bnt", 17.9, 10.68, 14.2, 0.72, "✕  MIN MISSED (< 34)  →  CANCEL & REVERSE", size=13, color=RED, bold=True)
add_text(s3, "#s3-bnb", 17.9, 11.45, 14.0, 0.95, "Order status = Cancelled; payment status tracked separately ('Refund Initiated'). Zero auto-substitutions.", size=11.0, color=CHARCOAL)

stk = [
    ("KITCHEN PARTNER", "Zero speculative waste — cooks confirmed quantities only."),
    ("DELIVERY PARTNER", "Compensated trip with known load (≤60 portions) & bounded wait."),
    ("STUDENT", "15-sec QR pickup at hostel desk — or clear cancellation."),
]
for i, (h, t) in enumerate(stk):
    kx = 1.35 + i * 10.6
    add_rect(s3, f"#s3-k-{i}", kx, 13.5, 9.95, 3.6, fill=(CHARCOAL if i == 2 else WHITE), border=BORDER, rounded=True)
    add_text(s3, f"#s3-kh-{i}", kx + 0.45, 13.9, 9.0, 0.65, h, size=10, color=(AMBER if i == 2 else ORANGE), bold=True)
    add_text(s3, f"#s3-kb-{i}", kx + 0.45, 14.65, 9.0, 2.0, t, size=12, color=(WHITE if i == 2 else SLATE), line_spacing=1.28)

add_footer(s3, 3, "Illustrative 60-portion dinner. Optional Swiggy MCP for menu lookup; bidding, batching & pickup are team-built.")
add_notes(s3, "Walk through the 4 stages and how payment status stays separate from order status.")

# ==========================================================================
# SLIDE 4 — Business Impact + IITGN 3,200-Student Guesstimate Summary
# ==========================================================================
s4 = prs.slides.add_slide(BLANK)
set_bg(s4, WHITE); add_morph(s4)
add_actors(s4, (-4.5, -3.5), 13.5, 10, 0.0, 33.87, (31.0, 15.8), (36.0, 10.6, 10.6))

add_pill(s4, "#s4-k", 1.35, 1.15, 6.2, 0.72, "04  ·  BUSINESS IMPACT", SOFT_OR, ORANGE, size=9.2)
add_text(s4, "#s4-t", 1.35, 2.0, 30.5, 1.4, "Can a ₹59 side pay for its own delivery?", size=36, color=CHARCOAL, bold=True)

add_rect(s4, "#s4-wfb", 1.35, 3.7, 19.6, 10.3, fill=WARM_BG, border=BORDER, rounded=True)
add_text(s4, "#s4-wfh", 1.8, 3.98, 18.6, 0.65, "One Illustrative 60-Portion Paneer Dinner (Scenario — Not Swiggy Financials)", size=11, color=CHARCOAL, bold=True)
add_pic(s4, "#s4-wfi", CHART_S4_WF, 1.65, 4.7, 18.9)

add_rect(s4, "#s4-clb", 21.6, 3.7, 10.95, 7.6, fill=WHITE, border=BORDER, rounded=True)
add_pic(s4, "#s4-cli", CHART_S4_CL, 21.85, 4.05, 10.45)

add_rect(s4, "#s4-db", 21.6, 11.75, 10.95, 2.25, fill=RED_BG, border=RED, border_pt=1.5, rounded=True)
add_text(s4, "#s4-dt", 22.0, 11.98, 10.1, 0.65, "⚠  DISPLACEMENT STRESS TEST", size=10, color=RED, bold=True)
add_text(s4, "#s4-ds", 22.0, 12.6, 10.1, 1.25, "Survey: 11/53 (20.8%) used Swiggy/Zomato.\nAt 60 portions ≈ 12.5 × ₹20 = ₹250 → wipes ₹240!", size=9.8, color=CHARCOAL, line_spacing=1.24)

ev = [
    ("60 → 61 TRIP CLIFF", "₹240  →  ₹69", "Portion 61 triggers 2nd ₹180 trip!", AMBER_BG, AMBER_TXT),
    ("IITGN BASE GUESSTIMATE (185/NT)", "₹64.2K / mo @ ₹69", "Restaurant: ₹53.3K/mo · Post-disp: +₹46.0K/mo", GREEN_BG, GREEN),
    ("SURVEY MEDIAN SPEND", "₹82.5  (n = 50)", "Both ₹59 & ₹69 stay below all survey avgs!", CHARCOAL, WHITE),
]
for i, (lbl, big, sub, bgc, acc) in enumerate(ev):
    ex = 1.35 + i * 10.55
    add_rect(s4, f"#s4-ev-{i}", ex, 14.55, 10.05, 3.05, fill=bgc, rounded=True)
    add_text(s4, f"#s4-evl-{i}", ex + 0.4, 14.85, 9.2, 0.5, lbl, size=8.5, color=(AMBER if i == 2 else acc), bold=True)
    add_text(s4, f"#s4-evb-{i}", ex + 0.4, 15.35, 9.2, 1.0, big, size=20.5, color=(WHITE if i == 2 else CHARCOAL), bold=True)
    add_text(s4, f"#s4-evs-{i}", ex + 0.4, 16.4, 9.2, 0.95, sub, size=9.6, color=(RGBColor(0xD0, 0xD4, 0xDF) if i == 2 else SLATE))

add_footer(s4, 4, "Scenario assumes ₹47 payout (incl. pack), ₹3 variable, ₹180/trip (≤60), ₹120 desk. IITGN guesstimate: 3,200 × 84.9% × 34.0% × 20%/night × 24 nights.")
add_notes(s4, "Show the ₹240 waterfall, the 60->61 trip cliff, 20.8% displacement risk, and how pricing at ₹69 (still below ₹72 likely WTP and ₹82.5 median spend) unlocks +₹46.0K/mo post-displacement.")

# ==========================================================================
# SLIDE 5 — Execution Ask & Growth
# ==========================================================================
s5 = prs.slides.add_slide(BLANK)
set_bg(s5, CHARCOAL); add_morph(s5)
add_actors(s5, (20.5, 4.0), 19.0, 16, 0.0, 16.0, (1.6, 15.5), (22.2, 10.1, 9.9), dark=True)

add_pill(s5, "#s5-k", 1.35, 1.15, 6.2, 0.72, "05  ·  PILOT ASK & ROADMAP", DARK_2, AMBER, size=9.2)
add_text(s5, "#s5-t", 1.35, 2.05, 29.0, 1.45, "Prove one dinner before expanding the menu.", size=36, color=WHITE, bold=True)

add_rect(s5, "#s5-l", 1.35, 3.85, 18.2, 10.5, fill=DARK_2, rounded=True)
add_text(s5, "#s5-ah", 1.85, 4.25, 17.2, 0.6, "THE ASK  ·  8-DINNER TEST AT IIT GANDHINAGAR (382355)", size=9.5, color=AMBER, bold=True)
add_text(s5, "#s5-ab", 1.85, 4.9, 17.2, 1.5, "1 kitchen per dinner · 2 sides (Paneer, Dal) · 1 staffed pickup zone\nTest extended 4:00 PM cutoff directly informed by our survey.", size=13.5, color=WHITE, line_spacing=1.28)

add_rect(s5, "#s5-bg", 1.85, 6.65, 17.2, 2.6, fill=CHARCOAL, rounded=True)
add_text(s5, "#s5-bn", 2.25, 7.1, 6.5, 1.15, "₹28,400", size=34, color=ORANGE, bold=True)
add_text(s5, "#s5-bc", 8.95, 7.0, 9.7, 1.9, "+ ₹3,000 contingency reserve (₹31,400 gross before receipts).\nAt 480 paid portions (₹59) = ₹28,320 collected\n(₹80 short after ₹2,000 setup).", size=10.2, color=RGBColor(0xD3, 0xD7, 0xE2), line_spacing=1.24)

add_text(s5, "#s5-gh", 1.85, 9.6, 17.2, 0.55, "EXPAND ONLY IF ALL 4 GATES PASS", size=9.5, color=GREEN, bold=True)
gates = ["≥ 30% paid 14-day repeat", "≥ 95% on-time availability", "Positive contrib. after displacement", "Zero unresolved safety issues"]
for i, g in enumerate(gates):
    gx = 1.85 + (i % 2) * 8.75; gy = 10.25 + (i // 2) * 1.45
    add_rect(s5, f"#s5-gt-{i}", gx, gy, 8.35, 1.12, fill=RGBColor(0x23, 0x3A, 0x33), rounded=True)
    add_text(s5, f"#s5-gtt-{i}", gx + 0.3, gy + 0.25, 7.75, 0.65, f"✓  {g}", size=11.5, color=WHITE, bold=True)

paths = [
    ("IF kitchen costs drop at volume", "→ Group price-drop tiers (binding savings only)"),
    ("IF regional dishes requested", "→ Reverse Kitchen weekend specials"),
    ("IF club demand & volume hold", "→ Campus OS for events & festivals"),
]
for i, (c, n) in enumerate(paths):
    py = 3.85 + i * 2.15
    add_rect(s5, f"#s5-p-{i}", 20.4, py, 12.15, 1.82, fill=WHITE, rounded=True)
    add_text(s5, f"#s5-pc-{i}", 20.8, py + 0.22, 11.4, 0.55, c, size=10, color=ORANGE, bold=True)
    add_text(s5, f"#s5-pn-{i}", 20.8, py + 0.82, 11.4, 0.78, n, size=12, color=CHARCOAL, bold=True)

add_text(s5, "#s5-cl", 1.35, 15.05, 19.0, 2.0, "One campus. One dinner.\nOne question: will students pay again?", size=25, color=WHITE, bold=True, line_spacing=1.18)
add_footer(s5, 5, "Live Demo: https://mehu2807-a11y.github.io/swiggy-campus-kitchen/  |  Proposed thresholds & illustrative budget.", dark=True)
add_notes(s5, "Ask for the 8-dinner pilot, highlight the 4 strict gates, and close with the live prototype link.")

OUT = r"d:\Swiggy\Swiggy_Campus_Kitchen_Submission_5Slides.pptx"
prs.save(OUT)
print("Saved:", OUT, "Slides:", len(prs.slides), "Size:", os.path.getsize(OUT))
