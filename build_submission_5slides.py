import os, json, math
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

# Palette (Swiggy Brand Theme)
ORANGE = RGBColor(0xFF, 0x52, 0x00)
AMBER = RGBColor(0xFC, 0x80, 0x19)
SOFT_OR = RGBColor(0xFF, 0xED, 0xE3)
WARM_BG = RGBColor(0xFF, 0xF8, 0xF4)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CHARCOAL = RGBColor(0x1F, 0x24, 0x33)
DARK_2 = RGBColor(0x2B, 0x31, 0x46)
DARK_3 = RGBColor(0x23, 0x28, 0x3A)
SLATE = RGBColor(0x4B, 0x50, 0x63)
LIGHT_TXT = RGBColor(0xD8, 0xDC, 0xE6)
MUTED = RGBColor(0x7B, 0x80, 0x90)
MUTED_DK = RGBColor(0xA6, 0xAC, 0xBC)
BORDER = RGBColor(0xEA, 0xE4, 0xDF)
GREEN = RGBColor(0x1B, 0xA6, 0x72)
GREEN_LT = RGBColor(0x4A, 0xDE, 0x80)
GREEN_BG = RGBColor(0xE8, 0xF7, 0xF0)
GREEN_DK = RGBColor(0x1C, 0x36, 0x2E)
RED = RGBColor(0xE2, 0x37, 0x44)
RED_LT = RGBColor(0xFB, 0x71, 0x85)
RED_BG = RGBColor(0xFE, 0xEC, 0xEE)
RED_DK = RGBColor(0x3B, 0x22, 0x2A)
AMBER_BG = RGBColor(0xFE, 0xF3, 0xC7)
AMBER_TXT = RGBColor(0x92, 0x40, 0x0E)
BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)
BLUE = RGBColor(0x25, 0x63, 0xEB)
PURPLE_BG = RGBColor(0xF3, 0xEE, 0xFF)
PURPLE = RGBColor(0x6D, 0x28, 0xD9)

FONT = "Segoe UI"
HERO_IMG = r"d:\Swiggy\assets\hero-plate.jpg"
PANEER_IMG = r"d:\Swiggy\assets\paneer.jpg"
DAL_IMG = r"d:\Swiggy\assets\dal-makhani.jpg"
WEB_MENU_IMG = r"d:\Swiggy\assets\web-menu-crop.png"
CHART_S1 = r"d:\Swiggy\charts\chart_s1_abc.png"
CHART_S4_WF = r"d:\Swiggy\charts\chart_s4_waterfall.png"
CHART_S4_CL = r"d:\Swiggy\charts\chart_s4_cliff.png"

REPO_URL = "https://github.com/mehu2807-a11y/swiggy-campus-kitchen"
SURVEY_URL = "https://github.com/mehu2807-a11y/swiggy-campus-kitchen/blob/main/IITGN_Survey_Results.xlsx"
LIVE_URL = "https://mehu2807-a11y.github.io/swiggy-campus-kitchen/"
VIDEO_URL = "https://github.com/mehu2807-a11y/swiggy-campus-kitchen/blob/main/Swiggy_Campus_Kitchen_Demo.mp4"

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

def add_rect(slide, name, x, y, w, h, fill=None, border=None, border_pt=1.0, rounded=False, radius=0.07, opacity=100):
    sh = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Cm(x), Cm(y), Cm(w), Cm(h)
    )
    sh.name = name
    if rounded:
        try: sh.adjustments[0] = radius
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

def add_text(slide, name, x, y, w, h, text, size=14, color=CHARCOAL, bold=False, align=PP_ALIGN.LEFT, line_spacing=1.18, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tb.name = name
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = valign
    tf.margin_left = Cm(0.04); tf.margin_right = Cm(0.04)
    tf.margin_top = Cm(0.02); tf.margin_bottom = Cm(0.02)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = line_spacing
        r = p.add_run(); r.text = line
        r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return tb

def add_rich_text(slide, name, x, y, w, h, paragraphs, line_spacing=1.18, space_after=2, valign=MSO_ANCHOR.TOP):
    """paragraphs: list of list of (text, size, color, bold) tuples."""
    tb = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tb.name = name
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = valign
    tf.margin_left = Cm(0.04); tf.margin_right = Cm(0.04)
    tf.margin_top = Cm(0.02); tf.margin_bottom = Cm(0.02)
    for idx, runs in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        for text, size, color, bold in runs:
            r = p.add_run(); r.text = text
            r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return tb

def add_pill(slide, name, x, y, w, h, text, bg, fg, size=9.0, bold=True, align=PP_ALIGN.CENTER, border=None, border_pt=0.75, url=None):
    sh = add_rect(slide, name, x, y, w, h, fill=bg, border=border, border_pt=border_pt, rounded=True, radius=0.5)
    tf = sh.text_frame; tf.word_wrap = False; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Cm(0.18); tf.margin_right = Cm(0.18)
    tf.margin_top = Cm(0.02); tf.margin_bottom = Cm(0.02)
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = text
    r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = fg
    if url:
        sh.click_action.hyperlink.address = url
    return sh

def add_pic(slide, name, path, x, y, w=None, h=None):
    if w is not None and h is not None:
        pic = slide.shapes.add_picture(path, Cm(x), Cm(y), width=Cm(w), height=Cm(h))
    elif w is not None:
        pic = slide.shapes.add_picture(path, Cm(x), Cm(y), width=Cm(w))
    else:
        pic = slide.shapes.add_picture(path, Cm(x), Cm(y), height=Cm(h))
    pic.name = name
    return pic

def add_footer(slide, n, text, dark=False):
    fg = MUTED_DK if dark else MUTED
    add_text(slide, f"#s{n}-ft", 1.25, 18.12, 29.0, 0.65, text, size=8.0, color=fg)
    add_text(slide, f"#s{n}-pg", 30.3, 18.12, 2.32, 0.65, f"{n} / {TOTAL}", size=9.0, color=(AMBER if dark else ORANGE), bold=True, align=PP_ALIGN.RIGHT)

def add_actors(slide, orb_pos, orb_d, orb_op, stripe_x, stripe_w, dot_pos, plate_spec=None, dark=False):
    add_circle(slide, "!!scene-orb", orb_pos[0], orb_pos[1], orb_d, ORANGE, opacity=orb_op)
    add_rect(slide, "!!scene-stripe", stripe_x, 0.0, stripe_w, 0.24, fill=ORANGE)
    add_circle(slide, "!!scene-dot", dot_pos[0], dot_pos[1], 0.95, AMBER, opacity=(36 if dark else 26))
    if plate_spec:
        add_pic(slide, "!!actor-plate", HERO_IMG, plate_spec[0], plate_spec[1], w=plate_spec[2])

# ==========================================================================
# SLIDE 1 — 01 · CAMPUS INSIGHT
# Rubric: student behaviour, unmet need, operational challenge, business opportunity
# ==========================================================================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, CHARCOAL)
add_actors(s1, (22.0, -3.0), 17.5, 15, 0.0, 12.0, (31.6, 17.2), (21.65, 1.15, 10.95), dark=True)

add_pill(s1, "#s1-ey", 1.25, 1.0, 9.6, 0.68, "01  ·  CAMPUS INSIGHT   |   FOOD FOR THOUGHT 2.0", DARK_2, AMBER, size=8.6)
add_text(s1, "#s1-t", 1.25, 1.85, 19.8, 1.22, "Swiggy Campus Kitchen", size=34, color=WHITE, bold=True, line_spacing=1.05)
add_text(s1, "#s1-h", 1.25, 3.16, 19.5, 0.68, "What if dinner is fine — except for the sabzi?", size=17.0, color=AMBER, bold=True)
add_text(s1, "#s1-s", 1.25, 3.92, 19.65, 0.78,
         "Students already paid for rice, roti & dal — buying a ₹150–₹200 second meal for one dish wastes money and food.",
         size=10.3, color=LIGHT_TXT, line_spacing=1.2)

# Primary KPI Card
add_rect(s1, "#s1-kpi", 1.25, 4.92, 19.65, 2.58, fill=DARK_2, border=ORANGE, border_pt=1.0, rounded=True)
add_text(s1, "#s1-kn", 1.62, 5.2, 5.4, 1.15, f"{STATS['X_yes']} / {STATS['N']}", size=34, color=ORANGE, bold=True)
add_text(s1, "#s1-kp", 1.62, 6.48, 5.4, 0.56, f"{STATS['X_pct']}% of respondents", size=10.6, color=WHITE, bold=True)
add_rect(s1, "#s1-kdiv", 7.22, 5.3, 0.04, 1.82, fill=RGBColor(0x47, 0x4E, 0x66))
add_rich_text(s1, "#s1-kc", 7.55, 5.14, 13.0, 2.15, [
    [("kept part of their mess dinner but wanted to replace ", 9.7, LIGHT_TXT, False),
     ("just one item", 9.7, WHITE, True),
     (" in the past 7 days.", 9.7, LIGHT_TXT, False)],
    [("Instead:  ", 9.2, AMBER, True),
     ("17 side only (38%)  ·  15 full meal (33%)  ·  12 made do (27%).", 9.2, WHITE, False)],
    [("Decision:  ", 9.2, GREEN_LT, True),
     ("Top barrier = 3 PM cutoff (32%) → pilot will test 4:00 PM.", 9.2, LIGHT_TXT, False)],
], line_spacing=1.24, space_after=4, valign=MSO_ANCHOR.MIDDLE)

# 2x2 Rubric Breakdown Cards
rubric_s1 = [
    ("STUDENT BEHAVIOUR", AMBER, "45/53 mix paid mess base with outside sides or full meals. Valid spend (n=50): median ₹82.5, mean ₹92.1 (side-only ₹94.4)."),
    ("UNMET NEED", ORANGE, "No affordable single-dish upgrade. Students overpay for duplicate carbs or skip protein (12/45 made do or skipped)."),
    ("OPERATIONAL CHALLENGE", RED_LT, "60.4% of barriers are ops fixes: 3 PM cutoff too early (32%) & pickup walk/timing (28%). Only 17% cite price."),
    ("BUSINESS OPPORTUNITY", GREEN_LT, "79.2% (42/53) did NOT use Swiggy/Zomato — net-new demand! 18/53 (34%) high intent (4–5/5) → ~923 IITGN pool."),
]
for i, (tag, acc, body) in enumerate(rubric_s1):
    col, row = i % 2, i // 2
    cx = 1.25 + col * 10.05
    cy = 7.82 + row * 2.56
    add_rect(s1, f"#s1-r-{i}", cx, cy, 9.6, 2.26, fill=DARK_3, border=RGBColor(0x3A, 0x41, 0x58), rounded=True)
    add_rect(s1, f"#s1-ra-{i}", cx, cy + 0.35, 0.14, 1.56, fill=acc)
    add_text(s1, f"#s1-rt-{i}", cx + 0.42, cy + 0.25, 8.9, 0.46, tag, size=8.5, color=acc, bold=True)
    add_text(s1, f"#s1-rb-{i}", cx + 0.42, cy + 0.76, 8.85, 1.28, body, size=9.1, color=LIGHT_TXT, line_spacing=1.22)

# Tagline + Stacked Full Clickable Links (Repo, Survey Excel, Live App)
add_pill(s1, "#s1-p1", 1.25, 13.08, 4.35, 0.70, "Keep the mess.", WHITE, CHARCOAL, size=10.5)
add_pill(s1, "#s1-p2", 5.82, 13.08, 4.95, 0.70, "Upgrade the meal.", ORANGE, WHITE, size=10.5)
add_pill(s1, "#s1-p3", 11.0, 13.08, 9.9, 0.70, "3,200 IITGN students  ×  84.9%  ×  34.0%  =  923 interested", DARK_2, AMBER, size=8.6, border=RGBColor(0x45, 0x4D, 0x65))

add_pill(s1, "#s1-gh", 1.25, 14.05, 19.65, 0.72,
         f"Repo:  {REPO_URL}  ↗", DARK_2, AMBER, size=8.3, align=PP_ALIGN.LEFT, border=RGBColor(0x47, 0x4E, 0x66), url=REPO_URL)
add_pill(s1, "#s1-xl", 1.25, 14.92, 19.65, 0.72,
         f"Survey Excel:  {SURVEY_URL}  ↗", GREEN_DK, GREEN_LT, size=7.45, align=PP_ALIGN.LEFT, border=GREEN, url=SURVEY_URL)
add_pill(s1, "#s1-lv", 1.25, 15.79, 19.65, 0.72,
         f"Live Website:  {LIVE_URL}  ↗", DARK_2, WHITE, size=8.3, align=PP_ALIGN.LEFT, border=ORANGE, url=LIVE_URL)

add_text(s1, "#s1-subnote", 1.25, 16.72, 19.65, 0.65,
         "Decision: Start with 1 kitchen, 2 sides, 1 desk at PIN 382355 (Palaj) — validate demand before adding complexity.",
         size=9.0, color=MUTED_DK)

# Right Column: Hero photo (!!actor-plate above) + Survey ABC chart card + mini takeaway bar
add_rect(s1, "#s1-chbg", 21.65, 9.75, 10.95, 5.45, fill=WHITE, rounded=True)
add_text(s1, "#s1-cht", 22.0, 9.95, 10.2, 0.45, "QUALIFYING DINNER ALTERNATIVES (N = 45 YES)", size=7.8, color=MUTED, bold=True)
add_pic(s1, "#s1-ch", CHART_S1, 21.95, 10.45, w=10.35)

add_rect(s1, "#s1-bcard", 21.65, 15.5, 10.95, 1.85, fill=DARK_2, border=RGBColor(0x3A, 0x41, 0x58), rounded=True)
add_rich_text(s1, "#s1-bc", 22.0, 15.68, 10.25, 1.5, [
    [("TOP BARRIERS TO ADOPTION  (N = 53)", 8.0, AMBER, True)],
    [("• 3 PM cutoff too early: ", 9.0, WHITE, True), ("17 (32%)", 9.0, ORANGE, True),
     ("   • Walk / timing: ", 9.0, WHITE, True), ("15 (28%)", 9.0, ORANGE, True)],
    [("• Price too high: ", 8.8, LIGHT_TXT, False), ("9 (17%)", 8.8, WHITE, True),
     ("   • Prefer full meal: ", 8.8, LIGHT_TXT, False), ("7 (13%)", 8.8, WHITE, True)],
], line_spacing=1.28, space_after=2)

add_footer(s1, 1, "IIT Gandhinagar · Palaj (382355)  |  22 Dec 2026  |  Google Form survey (N = 53; 1 Yes+N/A on Q4; 7 skip-logic mismatches flagged in Excel)", dark=True)
add_notes(s1,
    "SLIDE 1 — CAMPUS INSIGHT: Hook judges with the hostel dinner dilemma: students already paid for rice, roti, and dal, "
    "but often hate just the sabzi. 45/53 (84.9%) IITGN respondents wanted to replace just 1 mess item in the past 7 days "
    "(17 bought a side, 15 bought a full meal, 12 made do/skipped, 1 N/A). Highlight all 4 insight dimensions: behaviour, "
    "unmet need (median spend ₹82.5, mean ₹92.1), operational challenge (60.4% of barriers = 3 PM cutoff + pickup walk/timing), "
    "and opportunity (79.2% non-Swiggy occasions = net-new demand; 3,200 × 84.9% × 34.0% = 923 interested pool). "
    "Point to the clickable GitHub repo, Survey Excel, and Live Website links. Be transparent: 7 skip-logic mismatches are flagged in Excel."
)

# ==========================================================================
# SLIDE 2 — 02 · PROPOSED SOLUTION
# Rubric: product, AI-powered solution, tool, automation, marketing/community, partnership, ops improvement
# ==========================================================================
s2 = prs.slides.add_slide(BLANK)
set_bg(s2, WARM_BG); add_morph(s2)
add_actors(s2, (-6.0, 10.5), 14.0, 10, 10.9, 12.0, (32.1, 0.55), (36.0, 10.2, 9.2))

add_pill(s2, "#s2-k", 1.25, 0.95, 6.4, 0.65, "02  ·  PROPOSED SOLUTION", SOFT_OR, ORANGE, size=8.8)
add_text(s2, "#s2-t", 1.25, 1.72, 20.5, 1.15, "Keep the mess. Upgrade the meal.", size=29, color=CHARCOAL, bold=True)
add_text(s2, "#s2-l", 1.25, 2.9, 20.5, 0.72,
         "Mess++ unites product, automation, partnership & ops — 1 pincode (382355) = 1 campus store.",
         size=10.6, color=SLATE, line_spacing=1.2)

# 2x2 Solution Pillars (explicitly hits Product / Automation & Tool / Partnership & Ops / AI & Community)
sol_cards = [
    ("PRODUCT  ·  PINCODE STOREFRONT", "1 Pincode = 1 Campus Store",
     "PIN 382355 unlocks IITGN's Mess++ menu: 150 g sides (₹39–₹89; ₹69 test) beside mess dinner. 11–3 PM window (test 4 PM).",
     WHITE, BORDER, CHARCOAL, ORANGE, SLATE),
    ("AUTOMATION  &  PLATFORM TOOL", "Batch-Lock & QR Engine",
     "No group chats. Rules check min (34) & trip cap (60), build exact kg sheets, track refunds separately & reject duplicate QR scans.",
     ORANGE, ORANGE, WHITE, SOFT_OR, WHITE),
    ("PARTNERSHIP  &  OPS IMPROVEMENT", "1 Kitchen · 1 Staffed Desk",
     "Single vetted kitchen (SpiceCraft demo) cooks confirmed counts only; sealed batch arrives at 1 staffed desk. Zero extra handoffs.",
     WHITE, BORDER, CHARCOAL, GREEN, SLATE),
    ("FORECASTING (AI ROADMAP) & COMMUNITY", "Demand-Led, Margin-Safe",
     "Comparable-nights baseline today (ML/AI added only when held-out error beats baseline). Group drops unlock on binding quotes.",
     WHITE, BORDER, CHARCOAL, BLUE, SLATE),
]
for i, (tag, head, body, bgc, bdc, txc, acc, body_c) in enumerate(sol_cards):
    col, row = i % 2, i // 2
    cx = 1.25 + col * 10.25
    cy = 3.92 + row * 2.9
    add_rect(s2, f"#s2-c-{i}", cx, cy, 9.8, 2.64, fill=bgc, border=bdc, rounded=True)
    if i != 1:
        add_rect(s2, f"#s2-ca-{i}", cx + 0.35, cy, 2.6, 0.1, fill=acc)
    add_text(s2, f"#s2-ck-{i}", cx + 0.35, cy + 0.24, 9.1, 0.42, tag, size=7.8, color=acc, bold=True)
    add_text(s2, f"#s2-ch-{i}", cx + 0.35, cy + 0.66, 9.1, 0.54, head, size=13.0, color=txc, bold=True)
    add_text(s2, f"#s2-cb-{i}", cx + 0.35, cy + 1.24, 9.1, 1.18, body, size=8.65, color=body_c, line_spacing=1.2)

# Two Hero Dish Cards
add_rect(s2, "#s2-f1", 1.25, 9.9, 9.8, 4.18, fill=WHITE, border=BORDER, rounded=True)
add_pic(s2, "#s2-f1i", PANEER_IMG, 1.55, 10.25, w=3.48)
add_text(s2, "#s2-f1k", 5.32, 10.18, 5.4, 0.4, "HERO SIDE · 14g PROTEIN", size=7.8, color=ORANGE, bold=True)
add_text(s2, "#s2-f1t", 5.32, 10.58, 5.4, 0.9, "Paneer Butter Masala\n150 g sealed bowl", size=11.6, color=CHARCOAL, bold=True, line_spacing=1.15)
add_text(s2, "#s2-f1p", 5.32, 11.62, 5.4, 0.78, "₹59  (₹69 test)", size=17.5, color=ORANGE, bold=True)
add_text(s2, "#s2-f1s", 5.32, 12.48, 5.4, 1.32, "vs ₹189 full outside meal\nAuto-reversed if <34 min missed\nNo duplicate carbs paid twice", size=8.7, color=SLATE, line_spacing=1.24)

add_rect(s2, "#s2-f2", 11.5, 9.9, 9.8, 4.18, fill=WHITE, border=BORDER, rounded=True)
add_pic(s2, "#s2-f2i", DAL_IMG, 11.8, 10.25, w=3.48)
add_text(s2, "#s2-f2k", 15.57, 10.18, 5.4, 0.4, "VALUE PICK · 150 g", size=7.8, color=GREEN, bold=True)
add_text(s2, "#s2-f2t", 15.57, 10.58, 5.4, 0.9, "Dal Makhani\n150 g sealed bowl", size=11.6, color=CHARCOAL, bold=True, line_spacing=1.15)
add_text(s2, "#s2-f2p", 15.57, 11.62, 5.4, 0.78, "₹39", size=20.5, color=ORANGE, bold=True)
add_text(s2, "#s2-f2s", 15.57, 12.48, 5.4, 1.32, "6 items live in prototype (₹35–₹89)\nUnmapped PINs → Admin Waitlist\nZero auto-substitutions", size=8.7, color=SLATE, line_spacing=1.24)

# Deliberate V1 Scope Bar + Clickable Live Links
add_rect(s2, "#s2-scbar", 1.25, 14.42, 20.05, 0.92, fill=CHARCOAL, rounded=True)
add_rich_text(s2, "#s2-sctx", 1.6, 14.56, 19.35, 0.64, [
    [("BUILT NOW (PROTOTYPE):  ", 8.6, AMBER, True),
     ("Student Checkout · Restaurant Production/QR · Ops Console & 60→61 Trip-Cliff Sim  ", 8.6, WHITE, False),
     ("  |  OUT OF V1:  ", 8.6, RED_LT, True),
     ("Multi-vendor plates · group chats", 8.6, LIGHT_TXT, False)],
], valign=MSO_ANCHOR.MIDDLE)

add_pill(s2, "#s2-bot1", 1.25, 15.65, 12.85, 0.85,
         f"Live Prototype:  {LIVE_URL}  ↗", WHITE, CHARCOAL, size=9.0, align=PP_ALIGN.LEFT, border=ORANGE, border_pt=1.25, url=LIVE_URL)
add_pill(s2, "#s2-bot2", 14.35, 15.65, 6.95, 0.85,
         "Watch 1:05 Demo Video (GitHub)  ↗", ORANGE, WHITE, size=9.2, url=VIDEO_URL)

add_text(s2, "#s2-note", 1.25, 16.75, 20.05, 0.62,
         "Why Swiggy vs. WhatsApp? Platform automates supplier vetting, failed-batch refunds, trip caps & pickup reconciliation.",
         size=9.2, color=SLATE, bold=True)

# Right Column: Phone Mockup + Live Web App Screenshot
add_rect(s2, "#s2-ph", 22.1, 0.95, 10.5, 9.85, fill=CHARCOAL, rounded=True, radius=0.06)
add_rect(s2, "#s2-sc", 22.45, 1.3, 9.8, 9.15, fill=WHITE, rounded=True, radius=0.05)
add_pill(s2, "#s2-pp", 22.8, 1.62, 9.1, 0.65, "PIN 382355  ·  IIT GANDHINAGAR", SOFT_OR, ORANGE, size=8.4)
add_text(s2, "#s2-phh", 22.8, 2.42, 9.1, 0.68, "Mess++ Tonight", size=15.0, color=CHARCOAL, bold=True)
add_text(s2, "#s2-phm", 22.8, 3.12, 9.1, 0.52, "✓ Rice   ✓ Roti   ✓ Dal   ✕ Lauki", size=10.2, color=GREEN, bold=True)
add_text(s2, "#s2-phw", 22.8, 3.68, 9.1, 0.48, "Checkout Window: 11 AM – 3 PM  (Testing 4 PM)", size=8.4, color=SLATE, bold=True)
add_rect(s2, "#s2-phi", 22.8, 4.25, 9.1, 1.92, fill=WARM_BG, border=ORANGE, border_pt=1.2, rounded=True)
add_text(s2, "#s2-phit", 23.12, 4.42, 8.46, 1.56, "Paneer Butter Masala (150 g)\n₹59  ·  Batch 48 / 60  ·  ✓ Min 34 met\nPickup: Hostel Mess Courtyard · 8:00 PM", size=9.0, color=CHARCOAL, bold=True, line_spacing=1.28, valign=MSO_ANCHOR.MIDDLE)
add_pill(s2, "#s2-phs", 22.8, 6.42, 9.1, 0.72, "Status: Reserved · Awaiting batch lock", AMBER_BG, AMBER_TXT, size=8.8)
add_pill(s2, "#s2-phq", 22.8, 7.32, 9.1, 0.7, "Payment tracked separately · Auto-refund if <34", GREEN_BG, GREEN, size=8.1)
add_pill(s2, "#s2-phc", 22.8, 8.28, 9.1, 0.92, "Try Live Site  ↗", ORANGE, WHITE, size=11.0, url=LIVE_URL)
add_text(s2, "#s2-phd", 22.8, 9.35, 9.1, 0.85, "Demo state — simulated checkout\nNo real charge during walkthrough", size=8.0, color=MUTED, align=PP_ALIGN.CENTER, line_spacing=1.2)

# Live Website Screenshot Card below phone
add_rect(s2, "#s2-wcard", 22.1, 11.15, 10.5, 6.22, fill=WHITE, border=BORDER, rounded=True)
add_text(s2, "#s2-wcap", 22.45, 11.35, 9.8, 0.42, "LIVE STOREFRONT SCREENSHOT  (PIN 382355)", size=7.8, color=ORANGE, bold=True)
add_pic(s2, "#s2-wimg", WEB_MENU_IMG, 22.42, 11.82, w=9.86)

add_footer(s2, 2, "Illustrative menu & prices — replace with dated written kitchen quotes before live pilot. Demo app uses simulated payments & synthetic store SpiceCraft Kitchen.")
add_notes(s2,
    "SLIDE 2 — PROPOSED SOLUTION: Show that Mess++ spans product, automation, partnership, operational design, and "
    "community/forecasting roadmap (baseline forecast today, AI/ML only once history beats baseline). "
    "Point to the phone mockup showing 'Reserved · Awaiting batch lock' (not 'On its way') and the real screenshot of the live "
    "PIN 382355 IITGN web app with 3 portals built. Mention the clickable 1:05 demo video on GitHub."
)

# ==========================================================================
# SLIDE 3 — 03 · USER JOURNEY & EXPERIENCE
# Rubric: students, restaurant partners, delivery partners, internal teams — interact & benefit
# ==========================================================================
s3 = prs.slides.add_slide(BLANK)
set_bg(s3, WHITE); add_morph(s3)
add_actors(s3, (26.5, 11.5), 14.0, 8, 21.87, 12.0, (32.0, 0.65), (36.0, 10.2, 9.2))

add_pill(s3, "#s3-k", 1.25, 0.95, 7.2, 0.65, "03  ·  USER JOURNEY & EXPERIENCE", SOFT_OR, ORANGE, size=8.8)
add_text(s3, "#s3-t", 1.25, 1.66, 30.8, 1.18, "60 individual choices become one kitchen batch.", size=31.5, color=CHARCOAL, bold=True)
add_text(s3, "#s3-sub", 1.25, 2.98, 30.8, 0.62,
         "End-to-end daily workflow with live demo labels — order status and payment status stay strictly separated at every step.",
         size=11.0, color=SLATE)

# 5 Connected Timeline Stages
stages = [
    ("01 · PREV EVE", "Plan & Quote", "Verify mess menu, baseline forecast; pick 1 vetted kitchen quote + backup.", "MANUAL / PLAN", BLUE_BG, BLUE),
    ("02 · 11 AM–3 PM*", "Reserve Side", "Enter PIN 382355, pick side, apply coupon & pay inside Checkout Window.", "LIVE WEB APP", SOFT_OR, ORANGE),
    ("03 · CUTOFF LOCK", "Batch Check", "Auto-check min (34) & trip cap (60); release kg sheet or cancel safely.", "SIMULATED RULE", AMBER_BG, AMBER_TXT),
    ("04 · 6:00–7:30 PM", "Cook & Dispatch", "Kitchen cooks exact confirmed count only; sealed batch handed to rider.", "LIVE PROD SHEET", PURPLE_BG, PURPLE),
    ("05 · 8:00–8:45 PM", "QR Pickup", "Student shows CK-XXXX pass at hostel desk; duplicate scans rejected.", "LIVE SCANNER", GREEN_BG, GREEN),
]
for i, (sl, tm, ds, bd, bbg, bfg) in enumerate(stages):
    sx = 1.25 + i * 6.38
    add_rect(s3, f"#s3-s-{i}", sx, 3.72, 5.82, 4.65, fill=WARM_BG, border=BORDER, rounded=True)
    add_text(s3, f"#s3-sn-{i}", sx + 0.32, 3.98, 5.2, 0.42, sl, size=8.1, color=ORANGE, bold=True)
    add_text(s3, f"#s3-st-{i}", sx + 0.32, 4.46, 5.2, 0.66, tm, size=14.6, color=CHARCOAL, bold=True)
    add_text(s3, f"#s3-sd-{i}", sx + 0.32, 5.22, 5.2, 2.05, ds, size=9.8, color=SLATE, line_spacing=1.24)
    add_pill(s3, f"#s3-sb-{i}", sx + 0.32, 7.45, 3.65, 0.6, bd, bbg, bfg, size=7.6)
    if i < 4:
        add_text(s3, f"#s3-ar-{i}", sx + 5.84, 5.45, 0.52, 0.8, "→", size=20, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)

# Decision Branch (Min Met vs Min Missed)
add_rect(s3, "#s3-by", 1.25, 8.75, 15.35, 2.15, fill=GREEN_BG, border=GREEN, border_pt=1.4, rounded=True)
add_text(s3, "#s3-byt", 1.65, 8.98, 14.55, 0.58, "✓  MINIMUM MET (≥ 34 Portions)  →  CONFIRM, COOK & DELIVER", size=11.6, color=GREEN, bold=True)
add_text(s3, "#s3-byb", 1.65, 9.6, 14.55, 1.05,
         "States: reserved → confirmed → preparing → ready → collected.\nKitchen receives exact sheet (e.g., 60 × 150 g = 9.0 kg). Sealed dispatch at 7:15 PM.",
         size=9.7, color=CHARCOAL, line_spacing=1.25)

add_rect(s3, "#s3-bn", 17.0, 8.75, 15.62, 2.15, fill=RED_BG, border=RED, border_pt=1.4, rounded=True)
add_text(s3, "#s3-bnt", 17.4, 8.98, 14.8, 0.58, "✕  MIN MISSED (< 34 Portions)  →  CANCEL & REVERSE PAYMENT", size=11.6, color=RED, bold=True)
add_text(s3, "#s3-bnb", 17.4, 9.6, 14.8, 1.05,
         "Order status = Cancelled; payment tracked separately as 'Refund Initiated'.\nZero auto-substitutions; backup kitchen used only with explicit student opt-in.",
         size=9.7, color=CHARCOAL, line_spacing=1.25)

# Section Label for All 4 Stakeholders
add_text(s3, "#s3-shlbl", 1.25, 11.2, 31.3, 0.48, "HOW EACH STAKEHOLDER INTERACTS  &  BENEFITS", size=8.8, color=ORANGE, bold=True)

# 4 Stakeholder Experience Cards (Explicitly covers ALL 4 actors in rubric!)
actors = [
    ("STUDENTS", CHARCOAL, AMBER, WHITE, LIGHT_TXT,
     "Enter PIN, pick side, pay in Checkout Window, get live 5-step tracker & single-use CK-XXXX QR pass.",
     "15-sec pickup at hostel desk · ₹39–₹69 vs ₹189 meal · no group chat · guaranteed refund if <34."),
    ("RESTAURANT PARTNERS", WHITE, ORANGE, CHARCOAL, SLATE,
     "Submit tiered written quote (30/60/100 bands), view auto kg production sheet & verify handoff.",
     "Zero speculative waste · cooks confirmed demand only · ₹53.3K/mo est. net profit at IITGN base."),
    ("DELIVERY PARTNERS", WHITE, AMBER, CHARCOAL, SLATE,
     "Accept scheduled 7:15 PM single-drop manifest with sealed batch load & hostel desk contact.",
     "Known ≤60-portion load · bounded wait time · guaranteed compensated trip (₹180/trip example)."),
    ("INTERNAL / OPS TEAMS", WHITE, GREEN, CHARCOAL, SLATE,
     "Toggle Checkout Window, monitor 60→61 trip cliff, approve vendors, track Waitlist & export CSV.",
     "Replaces hostel WhatsApp · clean order vs refund ledger · repeatable multi-campus launch kit."),
]
for i, (role, bgc, acc, txc, body_c, interact, benefit) in enumerate(actors):
    kx = 1.25 + i * 7.92
    add_rect(s3, f"#s3-k-{i}", kx, 11.82, 7.56, 5.58, fill=bgc, border=(CHARCOAL if i == 0 else BORDER), rounded=True)
    add_rect(s3, f"#s3-kt-{i}", kx + 0.35, 11.82, 2.4, 0.12, fill=acc)
    add_text(s3, f"#s3-kh-{i}", kx + 0.35, 12.16, 6.86, 0.5, role, size=9.2, color=acc, bold=True)
    add_text(s3, f"#s3-kiL-{i}", kx + 0.35, 12.82, 6.86, 0.38, "INTERACT", size=7.4, color=(MUTED_DK if i == 0 else MUTED), bold=True)
    add_text(s3, f"#s3-ki-{i}", kx + 0.35, 13.18, 6.86, 1.55, interact, size=9.3, color=txc, line_spacing=1.22)
    add_rect(s3, f"#s3-kdiv-{i}", kx + 0.35, 14.88, 6.86, 0.03, fill=(RGBColor(0x3E, 0x45, 0x5C) if i == 0 else BORDER))
    add_text(s3, f"#s3-kbL-{i}", kx + 0.35, 15.05, 6.86, 0.38, "BENEFIT", size=7.4, color=acc, bold=True)
    add_text(s3, f"#s3-kb-{i}", kx + 0.35, 15.42, 6.86, 1.72, benefit, size=9.2, color=body_c, line_spacing=1.22)

add_footer(s3, 3, "*Pilot tests 4:00 PM cutoff vs. 3:00 PM baseline. Illustrative 60-portion dinner. Optional Swiggy MCP (menu lookup); bidding, batching & QR scanner are team-built.")
add_notes(s3,
    "SLIDE 3 — USER JOURNEY & EXPERIENCE: Walk left-to-right across the 5 timed stages and note the LIVE / SIMULATED / MANUAL badges. "
    "Explain the Min Met vs Min Missed split — crucially, 'Cancelled' never falsely implies 'Refund received'; payment status is separate. "
    "Call out all 4 stakeholder cards on the bottom row: Students, Restaurant Partners, Delivery Partners, and Internal/Ops Teams — "
    "each with concrete interactions and benefits."
)

# ==========================================================================
# SLIDE 4 — 04 · BUSINESS IMPACT
# Rubric: adoption, transactions, frequency, retention, revenue, cost savings, efficiency, productivity, CX
# ==========================================================================
s4 = prs.slides.add_slide(BLANK)
set_bg(s4, WHITE); add_morph(s4)
add_actors(s4, (-5.5, -4.0), 13.5, 9, 0.0, 33.87, (32.0, 17.1), (36.0, 10.2, 9.2))

add_pill(s4, "#s4-k", 1.25, 0.95, 7.8, 0.65, "04  ·  BUSINESS IMPACT   |   SWIGGY & ECOSYSTEM", SOFT_OR, ORANGE, size=8.8)
add_text(s4, "#s4-t", 1.25, 1.64, 31.0, 1.18, "Can a ₹59 side pay for its own delivery?", size=30.5, color=CHARCOAL, bold=True)
add_text(s4, "#s4-sub", 1.25, 2.96, 31.0, 0.56,
         "Single-dinner unit economics (₹59 scenario) paired with bottom-up monthly scale for IIT Gandhinagar (3,200 students).",
         size=11.0, color=SLATE)

# Top Row: Waterfall Chart | Trip-Cliff Chart | Native IITGN Monthly Profit Panel
add_rect(s4, "#s4-wfb", 1.25, 3.62, 14.55, 7.75, fill=WARM_BG, border=BORDER, rounded=True)
add_text(s4, "#s4-wfh", 1.6, 3.85, 13.85, 0.48, "60-Portion Paneer Dinner Waterfall (@ ₹59 · Scenario)", size=9.8, color=CHARCOAL, bold=True)
add_pic(s4, "#s4-wfi", CHART_S4_WF, 1.55, 4.4, w=13.95)

add_rect(s4, "#s4-clb", 16.12, 3.62, 8.78, 7.75, fill=WHITE, border=BORDER, rounded=True)
add_text(s4, "#s4-clh", 16.45, 3.85, 8.1, 0.48, "60 → 61 Trip-Cliff Sensitivity", size=9.8, color=CHARCOAL, bold=True)
add_pic(s4, "#s4-cli", CHART_S4_CL, 16.35, 4.42, w=8.32)
add_rect(s4, "#s4-cln", 16.45, 9.72, 8.12, 1.32, fill=AMBER_BG, rounded=True)
add_rich_text(s4, "#s4-clnt", 16.65, 9.84, 7.72, 1.08, [
    [("60 portions → ₹240   |   61 → ₹69!", 9.8, AMBER_TXT, True)],
    [("Portion 61 triggers 2nd ₹180 trip. Break-even = 34 (₹6).", 7.9, CHARCOAL, False)],
], line_spacing=1.2, valign=MSO_ANCHOR.MIDDLE)

# Right Dark Panel: Native Vector Monthly Guesstimate (exact match to Excel!)
add_rect(s4, "#s4-gm", 25.22, 3.62, 7.4, 7.75, fill=CHARCOAL, rounded=True)
add_text(s4, "#s4-gmk", 25.55, 3.85, 6.75, 0.4, "IITGN 3,200-STUDENT GUESSTIMATE", size=7.8, color=AMBER, bold=True)
add_text(s4, "#s4-gmt", 25.55, 4.25, 6.75, 0.62, "Monthly Profit Pool (24 Nights)", size=11.0, color=WHITE, bold=True)
add_text(s4, "#s4-gmf", 25.55, 4.86, 6.75, 0.45, "3,200 × 84.9% × 34.0% = 923 pool", size=8.0, color=MUTED_DK)

# Visual Bars inside Dark Panel (Base Case 185/nt = 4,440/mo)
bars = [
    ("Restaurant Net Profit", "₹53.3K", 53.3 / 82.0, RGBColor(0x60, 0xA5, 0xFA), "est. ₹12/ea"),
    ("Swiggy @ ₹59 (pre-disp)", "₹19.8K", 19.8 / 82.0, AMBER, "post +₹1.6K"),
    ("Swiggy @ ₹69★ (pre-disp)", "₹64.2K", 64.2 / 82.0, ORANGE, "post +₹46.0K"),
    ("Swiggy @ ₹69 + ₹43 bulk", "₹82.0K", 82.0 / 82.0, GREEN_LT, "if quote drops"),
]
for idx, (lbl, val, frac, clr, sub) in enumerate(bars):
    by = 5.42 + idx * 0.94
    add_text(s4, f"#s4-bl-{idx}", 25.55, by, 4.8, 0.34, lbl, size=7.8, color=LIGHT_TXT, bold=(idx == 2))
    add_text(s4, f"#s4-bv-{idx}", 30.2, by, 2.08, 0.34, f"{val}", size=8.1, color=clr, bold=True, align=PP_ALIGN.RIGHT)
    add_rect(s4, f"#s4-bt-{idx}", 25.55, by + 0.37, 4.75, 0.24, fill=DARK_2, rounded=True, radius=0.4)
    add_rect(s4, f"#s4-bf-{idx}", 25.55, by + 0.37, max(0.35, 4.75 * frac), 0.24, fill=clr, rounded=True, radius=0.4)
    add_text(s4, f"#s4-bs-{idx}", 30.38, by + 0.32, 1.92, 0.34, sub, size=6.8, color=MUTED_DK, align=PP_ALIGN.RIGHT)

add_rect(s4, "#s4-gdiv", 25.55, 9.25, 6.72, 0.03, fill=RGBColor(0x3F, 0x46, 0x5E))
add_text(s4, "#s4-ghd", 25.55, 9.38, 6.72, 0.36, "POST-DISP. SCENARIOS   (@ ₹59  |  @ ₹69)", size=6.9, color=AMBER, bold=True)
scens = [
    ("Cons. (92/nt · 2t)", "−₹768  |  +₹21.3K"),
    ("Base (185/nt · 4t)", "+₹1.6K  |  +₹46.0K"),
    ("Bull (277/nt · 5t)", "+₹8.0K  |  +₹74.5K"),
]
for idx, (slbl, sval) in enumerate(scens):
    sy = 9.82 + idx * 0.46
    add_text(s4, f"#s4-scl-{idx}", 25.55, sy, 3.05, 0.38, slbl, size=7.1, color=(WHITE if idx == 1 else MUTED_DK), bold=(idx == 1))
    add_text(s4, f"#s4-scv-{idx}", 28.62, sy, 3.68, 0.38, sval, size=7.1, color=(GREEN_LT if idx == 1 else LIGHT_TXT), bold=(idx == 1), align=PP_ALIGN.RIGHT)

# Middle Stress Test & Survey Pricing Validation Strip
add_rect(s4, "#s4-st1", 1.25, 11.72, 15.35, 1.62, fill=RED_BG, border=RED, border_pt=1.1, rounded=True)
add_rich_text(s4, "#s4-st1t", 1.6, 11.86, 14.65, 1.34, [
    [("⚠  DISPLACEMENT STRESS TEST  (11 / 53 = 20.8% Swiggy/Zomato)", 9.2, RED, True)],
    [("At 60 portions, ~12.5 displaced orders × ₹20 contrib. = ₹250 → wipes ₹240 profit at ₹59! ", 8.8, CHARCOAL, False),
     ("Pricing at ₹69 flips IITGN Base post-disp. from +₹1.6K to +₹46.0K/mo.", 8.8, CHARCOAL, True)],
], line_spacing=1.22, valign=MSO_ANCHOR.MIDDLE)

add_rect(s4, "#s4-st2", 16.92, 11.72, 15.7, 1.62, fill=GREEN_BG, border=GREEN, border_pt=1.1, rounded=True)
add_rich_text(s4, "#s4-st2t", 17.27, 11.86, 15.0, 1.34, [
    [("✓  SURVEY PRICING CHECK:  ₹69 STAYS BELOW EVERY BENCHMARK", 9.2, GREEN, True)],
    [("₹72 likely-buyer WTP median  ·  ₹80.4 likely WTP mean  ·  ₹82.5 actual spend median  ·  ₹92.1 spend mean. ", 8.8, CHARCOAL, False),
     ("72.2% of likely buyers accept ₹69+.", 8.8, CHARCOAL, True)],
], line_spacing=1.22, valign=MSO_ANCHOR.MIDDLE)

# Bottom 4 Ecosystem Impact Pillars (hits ALL rubric dimensions!)
impacts = [
    ("ADOPTION & FREQUENCY", "4,440 txns/mo", "Base: 185/night × 24 nights at IITGN. 79.2% non-Swiggy occasions drive net-new weekly frequency.", ORANGE, WHITE, BORDER),
    ("REVENUE & RETENTION", "+₹46.0K / mo", "Swiggy post-disp. contrib. @ ₹69 (₹4.6L / 10-mo yr). Target ≥30% 14-day repeat locks habit.", CHARCOAL, WHITE, CHARCOAL),
    ("COST & EFFICIENCY", "~₹3 / side trip", "Batched ≤60-portion drop replaces 60 solo trips. Zero speculative cooking waste; 1 desk staff.", WHITE, CHARCOAL, BORDER),
    ("PARTNER & CX VALUE", "₹53.3K/mo · 15s", "Restaurant net profit (₹5.3L/yr, est. ₹12/ea) + 15-sec QR pickup & clear refund policy.", WHITE, CHARCOAL, BORDER),
]
for i, (lbl, big, sub, bg_or_acc, txt_color, bdc) in enumerate(impacts):
    ex = 1.25 + i * 7.92
    is_dark = (i == 1)
    card_bg = CHARCOAL if is_dark else (SOFT_OR if i == 0 else WHITE)
    add_rect(s4, f"#s4-ev-{i}", ex, 13.72, 7.56, 3.7, fill=card_bg, border=(CHARCOAL if is_dark else (ORANGE if i == 0 else bdc)), rounded=True)
    add_text(s4, f"#s4-evl-{i}", ex + 0.35, 14.02, 6.86, 0.45, lbl, size=8.0, color=(AMBER if is_dark else ORANGE), bold=True)
    add_text(s4, f"#s4-evb-{i}", ex + 0.35, 14.55, 6.86, 0.92, big, size=20.0, color=(WHITE if is_dark else CHARCOAL), bold=True)
    add_text(s4, f"#s4-evs-{i}", ex + 0.35, 15.58, 6.86, 1.55, sub, size=9.0, color=(LIGHT_TXT if is_dark else SLATE), line_spacing=1.24)

add_footer(s4, 4, "Scenario & bottom-up guesstimate — NOT Swiggy financials. ₹47 payout (incl. pack), ₹3 variable, ₹180/trip (≤60), ₹120 desk. Disp. rounded per night. Excl. taxes & dev.")
add_notes(s4,
    "SLIDE 4 — BUSINESS IMPACT: Be strictly honest — label every number as an illustrative scenario or bottom-up guesstimate, "
    "never Swiggy financials. Walk through: (1) ₹240 contribution on 60 × ₹59 portions (not ₹3,540 food sales!), "
    "(2) 60→61 trip cliff (₹240→₹69) because portion 61 triggers a 2nd ₹180 trip, (3) 20.8% displacement risk wiping ₹240 at ₹59, "
    "and (4) IITGN 3,200-student monthly scale: moving to ₹69 (below ₹72 likely WTP median, ₹80.4 mean, ₹82.5 spend median) "
    "lifts Swiggy post-displacement contribution from +₹1.6K/mo to +₹46.0K/mo while delivering ₹53.3K/mo net profit to the partner kitchen."
)

# ==========================================================================
# SLIDE 5 — 05 · EXECUTION PLAN
# Rubric: pilot & scale, implementation approach, estimated cost, dependencies, risks, measurable success metrics
# ==========================================================================
s5 = prs.slides.add_slide(BLANK)
set_bg(s5, CHARCOAL); add_morph(s5)
add_actors(s5, (21.5, 4.0), 18.0, 14, 0.0, 16.0, (31.85, 0.72), (36.0, 10.2, 9.2), dark=True)

add_pill(s5, "#s5-k", 1.25, 0.95, 7.6, 0.65, "05  ·  EXECUTION PLAN   |   PILOT  →  SCALE", DARK_2, AMBER, size=8.8)
add_text(s5, "#s5-t", 1.25, 1.72, 30.8, 1.18, "Prove one dinner before expanding the menu.", size=32.5, color=WHITE, bold=True)

# Top Row: 4-Phase Implementation Approach
phases = [
    ("PHASE 1  ·  WEEK 1", "Prep & Quotes", "30 interviews, 3 written kitchen quotes (30/60/100 bands), FSSAI + hostel sign-off.", DARK_2, RGBColor(0x47, 0x4E, 0x66), MUTED_DK),
    ("PHASE 2  ·  WEEK 2", "2-Dinner Manual Test", "Fixed price, 1 desk; log queue times, packing errors & taste before automating.", DARK_2, ORANGE, ORANGE),
    ("PHASE 3  ·  WEEKS 3–5", "8-Dinner Pilot + 14d", "IITGN (382355), 2 sides, test 4 PM cutoff vs. control cohort & track 14-day repeat.", GREEN_DK, GREEN, GREEN_LT),
    ("PHASE 4  ·  MONTH 2+", "Replicate & Scale", "Pass all 4 gates → Campus #2 (new distance/contract) + unlock next bets.", DARK_2, AMBER, AMBER),
]
for i, (ph, ttl, desc, bgc, bdc, acc) in enumerate(phases):
    px = 1.25 + i * 7.92
    add_rect(s5, f"#s5-ph-{i}", px, 3.16, 7.52, 2.55, fill=bgc, border=bdc, border_pt=1.3, rounded=True)
    add_text(s5, f"#s5-php-{i}", px + 0.32, 3.38, 6.9, 0.4, ph, size=7.8, color=acc, bold=True)
    add_text(s5, f"#s5-pht-{i}", px + 0.32, 3.78, 6.9, 0.56, ttl, size=12.8, color=WHITE, bold=True)
    add_text(s5, f"#s5-phd-{i}", px + 0.32, 4.38, 6.9, 1.15, desc, size=8.9, color=LIGHT_TXT, line_spacing=1.22)
    if i < 3:
        add_text(s5, f"#s5-pha-{i}", px + 7.52, 4.05, 0.4, 0.7, "→", size=17, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)

# Middle 3 Columns: Cost Breakdown | Dependencies + Risks | Measurable Success Metrics
# Col 1: Estimated Cost (x=1.25, w=9.85, y=6.05..13.28)
add_rect(s5, "#s5-cost", 1.25, 6.05, 9.85, 7.22, fill=DARK_2, border=RGBColor(0x3D, 0x45, 0x5E), rounded=True)
add_text(s5, "#s5-chd", 1.62, 6.32, 9.1, 0.44, "ESTIMATED PILOT COST  (8 DINNERS · 480 PORTIONS)", size=8.0, color=AMBER, bold=True)
add_text(s5, "#s5-cbig", 1.62, 6.78, 5.2, 1.05, "₹28,400", size=31, color=ORANGE, bold=True)
add_text(s5, "#s5-cres", 6.65, 7.05, 4.15, 0.72, "+ ₹3,000 reserve\n₹31,400 gross envelope", size=9.0, color=LIGHT_TXT, align=PP_ALIGN.RIGHT, line_spacing=1.18)

cost_rows = [
    ("Food payout  (8 × 60 × ₹47)", "₹22,560", LIGHT_TXT),
    ("Delivery + desk  (8 × ₹300)", "₹2,400", LIGHT_TXT),
    ("Pay / support / issues  (480 × ₹3)", "₹1,440", LIGHT_TXT),
    ("Tasting, signage & setup  (1×)", "₹2,000", LIGHT_TXT),
]
for idx, (clbl, cval, ccol) in enumerate(cost_rows):
    ry = 8.1 + idx * 0.62
    add_text(s5, f"#s5-crl-{idx}", 1.62, ry, 6.7, 0.5, clbl, size=9.1, color=ccol)
    add_text(s5, f"#s5-crv-{idx}", 8.2, ry, 2.55, 0.5, cval, size=9.4, color=WHITE, bold=True, align=PP_ALIGN.RIGHT)
add_rect(s5, "#s5-cdiv", 1.62, 10.62, 9.1, 0.03, fill=RGBColor(0x4A, 0x52, 0x6B))
add_text(s5, "#s5-crevL", 1.62, 10.8, 5.2, 0.5, "Receipts @ ₹59 (480 sold)", size=8.9, color=AMBER, bold=True)
add_text(s5, "#s5-crevV", 6.82, 10.8, 3.92, 0.5, "₹28,320  (−₹80)", size=8.9, color=AMBER, bold=True, align=PP_ALIGN.RIGHT)
add_text(s5, "#s5-c69L", 1.62, 11.38, 5.2, 0.5, "Upside @ ₹69 test price", size=8.9, color=GREEN_LT, bold=True)
add_text(s5, "#s5-c69V", 6.82, 11.38, 3.92, 0.5, "₹33,120  (+₹4,720)", size=8.9, color=GREEN_LT, bold=True, align=PP_ALIGN.RIGHT)
add_text(s5, "#s5-cnote", 1.62, 12.15, 9.1, 0.88,
         "Excludes dev labour, taxes, institutional charges & exceptional refunds. Confirm financial authority & quotes before spend.",
         size=7.9, color=MUTED_DK, line_spacing=1.22)

# Col 2: Dependencies (top) + Risks & Mitigations (bottom) (x=11.45, w=11.2)
add_rect(s5, "#s5-dep", 11.45, 6.05, 11.2, 3.22, fill=DARK_2, border=RGBColor(0x3D, 0x45, 0x5E), rounded=True)
add_text(s5, "#s5-depk", 11.82, 6.28, 10.45, 0.44, "KEY DEPENDENCIES", size=8.2, color=AMBER, bold=True)
deps = [
    "• Campus / hostel permission & staffed pickup zone",
    "• FSSAI kitchen written quotes + allergen/holding specs",
    "• Safe rider trip cap & paid waiting-time agreement",
    "• Approved checkout + separate refund tracking",
]
add_text(s5, "#s5-depb", 11.82, 6.78, 10.45, 2.25, "\n".join(deps), size=9.4, color=LIGHT_TXT, line_spacing=1.34)

add_rect(s5, "#s5-rsk", 11.45, 9.57, 11.2, 3.7, fill=RED_DK, border=RED, border_pt=1.0, rounded=True)
add_text(s5, "#s5-rskk", 11.82, 9.8, 10.45, 0.44, "KEY RISKS   →   MITIGATIONS", size=8.2, color=RED_LT, bold=True)
risks = [
    [("• 20.8% displacement  ", 9.0, WHITE, True), ("→ Test ₹69 + matched control cohort", 9.0, LIGHT_TXT, False)],
    [("• 60→61 trip cliff  ", 9.0, WHITE, True), ("→ Hard batch cap & trip-boundary alert", 9.0, LIGHT_TXT, False)],
    [("• Taste / low repeat  ", 9.0, WHITE, True), ("→ Blind tasting; halt if <30% repeat", 9.0, LIGHT_TXT, False)],
    [("• Late prep / failure  ", 9.0, WHITE, True), ("→ Cutoff lock, backup kitchen & refund", 9.0, LIGHT_TXT, False)],
]
add_rich_text(s5, "#s5-rskb", 11.82, 10.32, 10.45, 2.7, risks, line_spacing=1.28, space_after=4)

# Col 3: Measurable Success Metrics / 4 Hard Gates (x=23.0, w=9.62)
add_rect(s5, "#s5-met", 23.0, 6.05, 9.62, 7.22, fill=GREEN_DK, border=GREEN, border_pt=1.2, rounded=True)
add_text(s5, "#s5-metk", 23.36, 6.32, 8.9, 0.44, "MEASURABLE SUCCESS METRICS", size=8.2, color=GREEN_LT, bold=True)
add_text(s5, "#s5-mets", 23.36, 6.72, 8.9, 0.45, "Expand ONLY if ALL 4 gates pass:", size=9.6, color=WHITE, bold=True)

gates = [
    "≥ 30% paid 14-day repeat",
    "≥ 95% on-time availability",
    "+ve contrib. post-displacement",
    "0 unresolved safety incidents",
]
for i, g in enumerate(gates):
    gy = 7.3 + i * 1.02
    add_rect(s5, f"#s5-gt-{i}", 23.36, gy, 8.9, 0.84, fill=RGBColor(0x16, 0x2B, 0x25), border=GREEN, border_pt=0.7, rounded=True)
    add_text(s5, f"#s5-gtt-{i}", 23.62, gy + 0.14, 8.4, 0.56, f"✓  {g}", size=10.2, color=WHITE, bold=True, valign=MSO_ANCHOR.MIDDLE)

add_rect(s5, "#s5-pkpi", 23.36, 11.52, 8.9, 1.4, fill=CHARCOAL, rounded=True)
add_rich_text(s5, "#s5-pkpit", 23.62, 11.62, 8.38, 1.2, [
    [("PRIMARY KPI: ", 8.0, AMBER, True), ("Incremental contribution per eligible student vs. control cohort.", 8.3, WHITE, False)],
    [("STOP RULE: ", 8.0, RED_LT, True), ("If demand holds only with subsidy → stop.", 8.2, LIGHT_TXT, False)],
], line_spacing=1.22, space_after=3, valign=MSO_ANCHOR.MIDDLE)

# Bottom Row: 3 Conditional Scale Paths + Closing + Live/Video Links
paths = [
    ("SCALE BET 01  ·  IF bulk quotes fall", "Group price-drop tiers (binding savings only)"),
    ("SCALE BET 02  ·  IF regional dishes requested", "Reverse Kitchen weekend specials"),
    ("SCALE BET 03  ·  IF club volume holds", "Campus OS for events & festivals"),
]
for i, (c, n) in enumerate(paths):
    px = 1.25 + i * 10.6
    add_rect(s5, f"#s5-p-{i}", px, 13.68, 10.17, 1.62, fill=WHITE, rounded=True)
    add_text(s5, f"#s5-pc-{i}", px + 0.35, 13.86, 9.5, 0.42, c, size=8.4, color=ORANGE, bold=True)
    add_text(s5, f"#s5-pn-{i}", px + 0.35, 14.34, 9.5, 0.78, n, size=10.8, color=CHARCOAL, bold=True)

add_text(s5, "#s5-cl", 1.25, 15.82, 20.5, 1.2,
         "One campus. One dinner. One question: will students pay again?",
         size=17.5, color=WHITE, bold=True, valign=MSO_ANCHOR.MIDDLE)
add_pill(s5, "#s5-lv", 22.05, 16.0, 5.2, 0.85, "Live Website  ↗", ORANGE, WHITE, size=10.0, url=LIVE_URL)
add_pill(s5, "#s5-vd", 27.52, 16.0, 5.1, 0.85, "1:05 Demo Video  ↗", DARK_2, AMBER, size=9.8, border=AMBER, url=VIDEO_URL)

add_footer(s5, 5, "Proposed thresholds & illustrative budget — not achieved results.  |  Challenge: https://www.foodforthoughtchallenge.in/  |  MCP: github.com/Swiggy/swiggy-mcp-server-manifest", dark=True)
add_notes(s5,
    "SLIDE 5 — EXECUTION PLAN: Close with discipline. Walk through the 4 implementation phases (Prep → 2-dinner manual test → "
    "8-dinner IITGN pilot + 14-day follow-up → Campus #2), the exact ₹28,400 + ₹3,000 reserve budget (₹28,320 @ ₹59 vs ₹33,120 @ ₹69), "
    "key dependencies (campus permission, FSSAI quotes, safe trip cap, refund tracking), 4 risk-mitigation pairs, "
    "and 4 hard pass gates. End with: 'If demand holds only with subsidy, we stop.' Mention clickable Live Website & 1:05 Demo Video."
)

OUT = r"d:\Swiggy\Swiggy_Campus_Kitchen_Submission_5Slides.pptx"
prs.save(OUT)
print("Saved:", OUT, "| Slides:", len(prs.slides), "| Size:", os.path.getsize(OUT))
