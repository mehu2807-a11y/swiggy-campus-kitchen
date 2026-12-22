import os, json
from pptx import Presentation
from pptx.util import Inches, Pt, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

# Load computed survey stats
with open(r"d:\Swiggy\survey_stats.json", "r", encoding="utf-8") as f:
    STATS = json.load(f)

# Swiggy Editorial Palette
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

FONT_HEAD = "Segoe UI"
FONT_BODY = "Segoe UI"

HERO_IMG = r"d:\Swiggy\assets\hero-plate.jpg"
PANEER_IMG = r"d:\Swiggy\assets\paneer.jpg"
DAL_IMG = r"d:\Swiggy\assets\dal-makhani.jpg"
CHART_S1 = r"d:\Swiggy\charts\chart_s1_abc.png"
CHART_S4_WF = r"d:\Swiggy\charts\chart_s4_waterfall.png"
CHART_S4_CL = r"d:\Swiggy\charts\chart_s4_cliff.png"
CHART_S6 = r"d:\Swiggy\charts\chart_s6_spend_cf.png"
CHART_S7 = r"d:\Swiggy\charts\chart_s7_intent_barriers.png"
CHART_GS = r"d:\Swiggy\charts\chart_guesstimate_iitgn.png"
WEB_SHOT = r"d:\Swiggy\assets\web-storefront.png"
WEB_MENU = r"d:\Swiggy\assets\web-menu-crop.png"

# Create Widescreen 16:9 presentation (33.87 × 19.05 cm)
prs = Presentation()
prs.slide_width = Cm(33.87)
prs.slide_height = Cm(19.05)
BLANK = prs.slide_layouts[6]

def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def set_opacity(shape, alpha_pct):
    """Set shape solidFill opacity (0..100)."""
    spPr = shape._element.spPr
    solidFill = spPr.find(qn("a:solidFill"))
    if solidFill is None:
        return
    srgbClr = solidFill.find(qn("a:srgbClr"))
    if srgbClr is None:
        return
    for old in srgbClr.findall(qn("a:alpha")):
        srgbClr.remove(old)
    alpha = OxmlElement("a:alpha")
    alpha.set("val", str(int(alpha_pct * 1000)))
    srgbClr.append(alpha)

def add_morph_transition(slide, speed="med"):
    """Inject genuine PowerPoint 365 Morph Transition with graceful fade fallback."""
    from lxml import etree
    sld = slide._element
    for old in sld.findall(qn("p:transition")):
        sld.remove(old)
    for old in sld.findall("{http://schemas.openxmlformats.org/markup-compatibility/2006}AlternateContent"):
        if old.find(".//{http://schemas.microsoft.com/office/powerpoint/2015/09/main}morph") is not None:
            sld.remove(old)
    xml = (
        f'<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
        f'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        f'xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main">'
        f'<mc:Choice Requires="p159">'
        f'<p:transition spd="{speed}" advClick="1"><p159:morph option="byObject"/></p:transition>'
        f'</mc:Choice>'
        f'<mc:Fallback>'
        f'<p:transition spd="{speed}" advClick="1"><p:fade/></p:transition>'
        f'</mc:Fallback>'
        f'</mc:AlternateContent>'
    )
    ac = etree.fromstring(xml)
    ext = sld.find(qn("p:extLst"))
    if ext is not None:
        sld.insert(list(sld).index(ext), ac)
    else:
        sld.append(ac)

def add_notes(slide, text):
    notes = slide.notes_slide
    notes.notes_text_frame.text = text

def add_rect(slide, name, x, y, w, h, fill_color=None, border_color=None, border_pt=1.0, rounded=False, opacity=100, rotation=0):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(st, Cm(x), Cm(y), Cm(w), Cm(h))
    sh.name = name
    if rounded:
        try:
            sh.adjustments[0] = 0.08
        except Exception:
            pass
    if fill_color is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_color
        if opacity < 100:
            set_opacity(sh, opacity)
    if border_color is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
    if rotation:
        sh.rotation = rotation
    sh.shadow.inherit = False
    return sh

def add_circle(slide, name, x, y, d, fill_color, opacity=100):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, Cm(x), Cm(y), Cm(d), Cm(d))
    sh.name = name
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if opacity < 100:
        set_opacity(sh, opacity)
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh

def add_text(slide, name, x, y, w, h, text, size=14, color=CHARCOAL, bold=False, italic=False,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18, font=FONT_BODY):
    tb = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Cm(0.05)
    tf.margin_right = Cm(0.05)
    tf.margin_top = Cm(0.02)
    tf.margin_bottom = Cm(0.02)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb

def add_pill(slide, name, x, y, w, h, text, bg_color, text_color, size=9.5, bold=True):
    sh = add_rect(slide, name, x, y, w, h, fill_color=bg_color, rounded=True)
    try:
        sh.adjustments[0] = 0.5
    except Exception:
        pass
    tf = sh.text_frame
    tf.word_wrap = False
    tf.margin_left = Cm(0.12)
    tf.margin_right = Cm(0.12)
    tf.margin_top = Cm(0.02)
    tf.margin_bottom = Cm(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_BODY
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = text_color
    return sh

def add_pic(slide, name, path, x, y, w=None, h=None, alt=""):
    kw = {"width": Cm(w)} if w is not None else {}
    if h is not None:
        kw["height"] = Cm(h)
    pic = slide.shapes.add_picture(path, Cm(x), Cm(y), **kw)
    pic.name = name
    # Set alt text for accessibility
    cNvPr = pic._element._nvXxPr.cNvPr if hasattr(pic._element, "_nvXxPr") else None
    if cNvPr is not None and alt:
        cNvPr.set("descr", alt)
    return pic

def add_footer(slide, slide_num, total_slides, text, dark=False):
    fg = RGBColor(0xA6, 0xAC, 0xBC) if dark else MUTED
    add_text(slide, f"#s{slide_num}-footer", 1.3, 18.05, 28.0, 0.7, text, size=8.5, color=fg)
    add_text(slide, f"#s{slide_num}-pnum", 29.8, 18.05, 2.8, 0.7, f"{slide_num} / {total_slides}", size=9, color=(ORANGE if not dark else AMBER), bold=True, align=PP_ALIGN.RIGHT)

def add_scene_actors(slide, orb_pos, orb_d, orb_op, stripe_x, stripe_w, dot_pos, plate_spec=None, dark=False):
    """Persistent Morph actors shared across slides for silky Keynote-style motion."""
    add_circle(slide, "!!scene-orb", orb_pos[0], orb_pos[1], orb_d, ORANGE, opacity=orb_op)
    add_rect(slide, "!!scene-stripe", stripe_x, 0.0, stripe_w, 0.28, fill_color=ORANGE)
    add_circle(slide, "!!scene-dot", dot_pos[0], dot_pos[1], 1.1, AMBER, opacity=(40 if dark else 28))
    if plate_spec:
        x, y, w = plate_spec
        add_pic(slide, "!!actor-plate", HERO_IMG, x, y, w=w, alt="Upgraded hostel mess thali with Paneer Butter Masala")

TOTAL = 12

# ==========================================================================
# SLIDE 1 — Campus Insight (Hero + Title + 45/53 + A+B+C Chart)
# ==========================================================================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, CHARCOAL)
add_scene_actors(s1, orb_pos=(21.5, -2.5), orb_d=17.5, orb_op=16, stripe_x=0.0, stripe_w=12.0, dot_pos=(1.3, 16.75),
                 plate_spec=(19.8, 2.5, 12.6), dark=True)

add_pill(s1, "#s1-eyebrow", 1.35, 1.3, 8.6, 0.8, "FOOD FOR THOUGHT 2.0  ·  SWIGGY CAMPUS KITCHEN", DARK_2, AMBER, size=9.2)
add_text(s1, "#s1-brand", 1.35, 2.35, 17.0, 2.8, "Swiggy Campus\nKitchen", size=38, color=WHITE, bold=True, line_spacing=1.05)
add_text(s1, "#s1-hook", 1.35, 5.45, 16.8, 1.5, "What if dinner is fine —\nexcept for the sabzi?", size=19, color=AMBER, bold=True, line_spacing=1.18)
add_text(s1, "#s1-sub", 1.35, 7.2, 16.4, 1.4, "Students already paid for rice, roti & dal. Buying a second ₹150–₹200 dinner to replace one dish is expensive.", size=13, color=RGBColor(0xD3, 0xD7, 0xE2), line_spacing=1.28)

# Big KPI Stat Card (45 of 53 = 84.9%)
kpi_card = add_rect(s1, "#s1-kpi-card", 1.35, 8.95, 16.5, 3.35, fill_color=DARK_2, rounded=True)
add_text(s1, "#s1-kpi-num", 1.8, 9.3, 5.6, 1.65, f"{STATS['X_yes']} / {STATS['N']}", size=40, color=ORANGE, bold=True)
add_text(s1, "#s1-kpi-pct", 1.8, 10.95, 5.2, 0.7, f"{STATS['X_pct']}% of respondents", size=11.5, color=WHITE, bold=True)
add_text(s1, "#s1-kpi-copy", 7.35, 9.25, 10.1, 2.75,
         "kept part of their mess dinner but wanted to replace JUST ONE item in the last 7 days.\n\nProduct Decision: Top barrier was cutoff time (32%) — extend 3 PM → 4 PM.",
         size=10.5, color=RGBColor(0xE2, 0xE6, 0xF0), line_spacing=1.26)

# White card housing A+B+C Chart right below plate
add_rect(s1, "#s1-chart-bg", 19.6, 12.15, 12.95, 5.45, fill_color=WHITE, rounded=True)
add_pic(s1, "#s1-chart", CHART_S1, 20.15, 12.45, w=11.4, alt="Bar chart showing alternatives chosen by 45 affected students")

# Bottom takeaway strip
add_pill(s1, "#s1-tag1", 1.35, 12.75, 5.2, 0.85, "Keep the mess.", WHITE, CHARCOAL, size=12)
add_pill(s1, "#s1-tag2", 6.85, 12.75, 5.8, 0.85, "Upgrade the meal.", ORANGE, WHITE, size=12)
add_text(s1, "#s1-meta", 1.35, 13.85, 16.4, 0.72,
         "IIT Gandhinagar · Palaj (382355)  |  22 Dec 2026  |  Google Form survey (N = 53; 1 Yes+N/A on Q4)",
         size=9.2, color=RGBColor(0x9C, 0xA3, 0xB5), line_spacing=1.15)
gh_pill = add_pill(s1, "#s1-gh-pill", 1.35, 14.68, 16.8, 0.78, "Repo: https://github.com/mehu2807-a11y/swiggy-campus-kitchen  ↗", DARK_2, AMBER, size=8.4)
gh_pill.click_action.hyperlink.address = "https://github.com/mehu2807-a11y/swiggy-campus-kitchen"
xl_pill = add_pill(s1, "#s1-xl-pill", 1.35, 15.6, 16.8, 0.78, "Survey: .../swiggy-campus-kitchen/blob/main/IITGN_Survey_Results.xlsx  ↗", RGBColor(0x1E, 0x3A, 0x30), GREEN, size=8.0)
xl_pill.click_action.hyperlink.address = "https://github.com/mehu2807-a11y/swiggy-campus-kitchen/blob/main/IITGN_Survey_Results.xlsx"

add_footer(s1, 1, TOTAL, "Slide 1 of 5 (Core Pitch)  ·  Evidence: IIT Gandhinagar 7-day meal survey, N=53, 22 Dec 2026", dark=True)
add_notes(s1, "Lead with the thali story: students have already paid for rice, roti and dal. In our N=53 IIT Gandhinagar survey (22 Dec 2026), 45 of 53 (84.9%) wanted to keep part of their mess dinner and replace just ONE item in the past 7 days. Among them, 17 bought a side only, 15 bought a full outside meal, and 12 made do/skipped (1 N/A). Top barrier was the 3 PM cutoff (17/53, 32%), leading directly to our decision to test extending the cutoff to 4 PM.")

# ==========================================================================
# SLIDE 2 — Proposed Solution: Mess++ (Phone Mockup + Plate Morph!)
# ==========================================================================
s2 = prs.slides.add_slide(BLANK)
set_bg(s2, WARM_BG)
add_morph_transition(s2, "med")
add_scene_actors(s2, orb_pos=(-5.5, 9.5), orb_d=14.0, orb_op=11, stripe_x=11.0, stripe_w=12.0, dot_pos=(31.2, 2.2),
                 plate_spec=(22.2, 10.2, 9.8))

add_pill(s2, "#s2-kicker", 1.35, 1.15, 5.8, 0.72, "02  ·  PROPOSED SOLUTION", SOFT_OR, ORANGE, size=9.2)
add_text(s2, "#s2-title", 1.35, 2.05, 20.5, 1.3, "Keep the mess. Upgrade the meal.", size=29, color=CHARCOAL, bold=True)
add_text(s2, "#s2-lead", 1.35, 3.35, 19.6, 1.4,
         "Students reserve one hot 150 g side individually inside a fixed Checkout Window. One approved kitchen cooks a confirmed batch for shared campus pickup.",
         size=13, color=SLATE, line_spacing=1.28)

# 3 Structured Solution Cards (Already on Plate / Choose Add-on / Collect)
cols = [
    ("ALREADY ON PLATE", "Rice, roti, dal\n& lauki sabzi", "Paid mess base stays — zero wasted food or double meals.", WHITE, BORDER, CHARCOAL),
    ("CHOOSE AN ADD-ON", "Paneer ₹59 or\nDal Makhani ₹39", "150 g sealed side cooked fresh by 1 approved kitchen.", ORANGE, ORANGE, WHITE),
    ("CHECKOUT & PICKUP", "11 AM – 3 PM\n→ 8:00 PM Drop", "No group to organise. Single-use QR pass at hostel desk.", WHITE, BORDER, CHARCOAL),
]
for i, (k, head, body, bgc, bdc, txc) in enumerate(cols):
    cx = 1.35 + i * 6.3
    add_rect(s2, f"#s2-col-{i}", cx, 5.2, 5.85, 4.85, fill_color=bgc, border_color=bdc, rounded=True)
    add_text(s2, f"#s2-colk-{i}", cx + 0.4, 5.55, 5.05, 0.5, k, size=8.8, color=(SOFT_OR if i == 1 else ORANGE), bold=True)
    add_text(s2, f"#s2-colh-{i}", cx + 0.4, 6.18, 5.05, 1.5, head, size=14.8, color=txc, bold=True, line_spacing=1.2)
    add_text(s2, f"#s2-colb-{i}", cx + 0.4, 7.95, 5.05, 1.8, body, size=10.4, color=(WHITE if i == 1 else SLATE), line_spacing=1.26)

# Live Food Card Previews below
add_rect(s2, "#s2-food1-bg", 1.35, 10.6, 9.1, 4.8, fill_color=WHITE, border_color=BORDER, rounded=True)
add_pic(s2, "#s2-food1-img", PANEER_IMG, 1.65, 11.0, w=3.85, alt="150g Paneer Butter Masala bowl")
add_text(s2, "#s2-food1-t", 5.8, 10.95, 4.35, 1.15, "Paneer Butter Masala\n150 g · 14 g protein", size=11.8, color=CHARCOAL, bold=True, line_spacing=1.18)
add_text(s2, "#s2-food1-p", 5.8, 12.2, 4.2, 1.0, "₹59", size=25, color=ORANGE, bold=True)
add_text(s2, "#s2-food1-s", 5.8, 13.45, 4.35, 1.5, "vs ₹189 full outside meal\nAuto-reversed if min missed", size=9.2, color=MUTED, line_spacing=1.25)

add_rect(s2, "#s2-food2-bg", 10.85, 10.6, 9.1, 4.8, fill_color=WHITE, border_color=BORDER, rounded=True)
add_pic(s2, "#s2-food2-img", DAL_IMG, 11.15, 11.0, w=3.85, alt="150g Slow-cooked Dal Makhani bowl")
add_text(s2, "#s2-food2-t", 15.3, 10.95, 4.35, 1.15, "Dal Makhani\n150 g · Value Pick", size=11.8, color=CHARCOAL, bold=True, line_spacing=1.18)
add_text(s2, "#s2-food2-p", 15.3, 12.2, 4.2, 1.0, "₹39", size=25, color=ORANGE, bold=True)
add_text(s2, "#s2-food2-s", 15.3, 13.45, 4.35, 1.5, "One store per college\nMapped by pincode 382355", size=9.2, color=MUTED, line_spacing=1.25)

# Phone Mockup on Right Top
phone = add_rect(s2, "#s2-phone", 22.8, 1.15, 9.1, 9.0, fill_color=CHARCOAL, rounded=True)
add_rect(s2, "#s2-screen", 23.15, 1.5, 8.4, 8.3, fill_color=WHITE, rounded=True)
add_pill(s2, "#s2-ph-pin", 23.5, 1.85, 7.7, 0.72, "PIN 382355 · IIT GANDHINAGAR", SOFT_OR, ORANGE, size=8.5)
add_text(s2, "#s2-ph-h", 23.5, 2.75, 7.7, 1.0, "Mess++ Tonight", size=15.5, color=CHARCOAL, bold=True)
add_text(s2, "#s2-ph-m", 23.5, 3.55, 7.7, 0.9, "✓ Rice  ✓ Roti  ✓ Dal  ✕ Lauki", size=10.2, color=GREEN, bold=True)
add_rect(s2, "#s2-ph-item", 23.5, 4.35, 7.7, 1.8, fill_color=WARM_BG, border_color=ORANGE, rounded=True)
add_text(s2, "#s2-ph-itxt", 23.85, 4.55, 7.0, 1.4, "Paneer Butter Masala (150 g)\n₹59  ·  Batch 48 / 60  ✓ Min met", size=11, color=CHARCOAL, bold=True)
add_pill(s2, "#s2-ph-stat", 23.5, 6.45, 7.7, 0.78, "Reserved · Awaiting batch lock", AMBER_BG, AMBER_TXT, size=9)
add_pill(s2, "#s2-ph-cta", 23.5, 7.55, 7.7, 1.0, "Reserve My Side · ₹59", ORANGE, WHITE, size=11.5)
add_text(s2, "#s2-ph-note", 23.5, 8.75, 7.7, 0.8, "Checkout window: 11 AM – 3 PM (test 4 PM)", size=8.5, color=MUTED, align=PP_ALIGN.CENTER)

add_pill(s2, "#s2-bottom-rule", 1.35, 16.0, 18.6, 0.9, "No group to organise.  No second meal to buy.  1 college = 1 mapped store.", WHITE, CHARCOAL, size=11.2)
add_footer(s2, 2, TOTAL, "Slide 2 of 5 (Core Pitch)  ·  Illustrative menu & prices — replace with dated written kitchen quotes before submission.")
add_notes(s2, "Show the Mess++ student flow: one pincode (382355) maps to one Campus Kitchen store for IIT Gandhinagar. Students never form a WhatsApp group; they see 'Reserved, awaiting batch confirmation' rather than 'On its way'. Two items, one kitchen and one pickup zone keep handoffs minimal.")

# ==========================================================================
# SLIDE 3 — User Journey & Operating Model (4 Stages + Branch)
# ==========================================================================
s3 = prs.slides.add_slide(BLANK)
set_bg(s3, WHITE)
add_morph_transition(s3, "med")
# Ghost !!actor-plate cleanly off right canvas (x=36cm) for smooth morph exit!
add_scene_actors(s3, orb_pos=(25.0, 11.2), orb_d=15.0, orb_op=9, stripe_x=21.87, stripe_w=12.0, dot_pos=(1.5, 2.2),
                 plate_spec=(36.0, 10.6, 10.6))

add_pill(s3, "#s3-kicker", 1.35, 1.15, 6.2, 0.72, "03  ·  OPERATING MODEL", SOFT_OR, ORANGE, size=9.2)
add_text(s3, "#s3-title", 1.35, 2.05, 30.5, 1.45, "60 individual choices become one kitchen batch.", size=36, color=CHARCOAL, bold=True)

# 4 Connected Stages
stages = [
    ("STAGE 01", "Before Booking", "Verify mess menu, forecast demand & compare kitchen quotes.", "LIVE / MANUAL", BLUE_BG, BLUE),
    ("STAGE 02", "11 AM – 3 PM", "Students reserve individually at a fixed posted price inside Checkout Window.", "DEMO WEB APP", SOFT_OR, ORANGE),
    ("STAGE 03", "3:00 PM Cutoff", "Check minimum, trip capacity & payment status; release confirmed count.", "SIMULATED RULE", AMBER_BG, AMBER_TXT),
    ("STAGE 04", "8:00 PM Pickup", "Scan single-use CK-XXXX QR pass; reject duplicate scans automatically.", "TEAM-BUILT", GREEN_BG, GREEN),
]
for i, (st_lbl, tm, desc, bdg, bbg, bfg) in enumerate(stages):
    sx = 1.35 + i * 8.05
    add_rect(s3, f"#s3-st-{i}", sx, 4.3, 7.15, 5.1, fill_color=WARM_BG, border_color=BORDER, rounded=True)
    add_text(s3, f"#s3-stn-{i}", sx + 0.4, 4.65, 3.2, 0.5, st_lbl, size=9, color=ORANGE, bold=True)
    add_text(s3, f"#s3-stt-{i}", sx + 0.4, 5.25, 6.3, 0.8, tm, size=17.5, color=CHARCOAL, bold=True)
    add_text(s3, f"#s3-std-{i}", sx + 0.4, 6.18, 6.3, 1.9, desc, size=11.5, color=SLATE, line_spacing=1.28)
    add_pill(s3, f"#s3-stb-{i}", sx + 0.4, 8.25, 3.7, 0.68, bdg, bbg, bfg, size=8.2)
    if i < 3:
        add_text(s3, f"#s3-arr-{i}", sx + 7.22, 6.2, 0.78, 0.9, "→", size=24, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)

# Branching Outcome below Cutoff
add_rect(s3, "#s3-br-yes", 1.35, 10.35, 15.1, 2.35, fill_color=GREEN_BG, border_color=GREEN, border_pt=1.5, rounded=True)
add_text(s3, "#s3-br-yt", 1.85, 10.68, 14.0, 0.75, "✓  MINIMUM MET (≥ 34 Portions)  →  CONFIRM & COOK", size=14, color=GREEN, bold=True)
add_text(s3, "#s3-br-yb", 1.85, 11.42, 14.0, 0.95, "Kitchen gets exact aggregate production sheet (e.g. 60 × 150 g = 9.0 kg). Sealed batch dispatched at 7:15 PM.", size=11.2, color=CHARCOAL)

add_rect(s3, "#s3-br-no", 17.4, 10.35, 15.1, 2.35, fill_color=RED_BG, border_color=RED, border_pt=1.5, rounded=True)
add_text(s3, "#s3-br-nt", 17.9, 10.68, 14.2, 0.72, "✕  MIN MISSED (< 34)  →  CANCEL & REVERSE", size=13, color=RED, bold=True)
add_text(s3, "#s3-br-nb", 17.9, 11.45, 14.0, 0.95, "Order status = Cancelled; payment status stored separately ('Refund Initiated'). Zero automatic substitutions.", size=11.0, color=CHARCOAL)

# 3 Stakeholder Outcome Row
stk = [
    ("KITCHEN PARTNER", "Competes on delivered cost, portion consistency & reliability — cooks zero speculative waste."),
    ("DELIVERY PARTNER", "Compensated trip with agreed load (≤60 portions), scheduled pickup & bounded wait."),
    ("STUDENT", "Gets a hot confirmed side with a 15-sec QR pickup — or a transparent cancellation."),
]
for i, (h, t) in enumerate(stk):
    kx = 1.35 + i * 10.6
    add_rect(s3, f"#s3-stk-{i}", kx, 13.5, 9.95, 3.6, fill_color=CHARCOAL if i == 2 else WHITE, border_color=BORDER, rounded=True)
    add_text(s3, f"#s3-stkh-{i}", kx + 0.45, 13.9, 9.0, 0.65, h, size=10, color=AMBER if i == 2 else ORANGE, bold=True)
    add_text(s3, f"#s3-stkb-{i}", kx + 0.45, 14.65, 9.0, 2.0, t, size=12, color=WHITE if i == 2 else SLATE, line_spacing=1.28)

add_footer(s3, 3, TOTAL, "Slide 3 of 5 (Core Pitch)  ·  Illustrative 60-portion dinner. Live Swiggy MCP discovery optional; bidding/batch/pickup are team-built.")
add_notes(s3, "Forecasting helps a kitchen reserve capacity; only confirmed orders authorise cooking. Note that one hostel pickup desk may require more than one safe trip beyond 60 portions. Payment status is stored separately from order status so 'cancelled' never falsely implies 'refund received'.")

# ==========================================================================
# SLIDE 4 — Business Impact (Waterfall + 60→61 Trip Cliff + Displacement)
# ==========================================================================
s4 = prs.slides.add_slide(BLANK)
set_bg(s4, WHITE)
add_morph_transition(s4, "med")
add_scene_actors(s4, orb_pos=(-4.5, -3.5), orb_d=13.5, orb_op=10, stripe_x=0.0, stripe_w=33.87, dot_pos=(31.0, 15.8),
                 plate_spec=(36.0, 10.6, 10.6))

add_pill(s4, "#s4-kicker", 1.35, 1.15, 6.2, 0.72, "04  ·  UNIT ECONOMICS", SOFT_OR, ORANGE, size=9.2)
add_text(s4, "#s4-title", 1.35, 2.0, 30.5, 1.4, "Can a ₹59 side pay for its own delivery?", size=36, color=CHARCOAL, bold=True)

# Waterfall Chart Card (Left 60%)
add_rect(s4, "#s4-wf-bg", 1.35, 3.7, 19.6, 10.3, fill_color=WARM_BG, border_color=BORDER, rounded=True)
add_text(s4, "#s4-wf-h", 1.8, 3.98, 18.6, 0.65, "One Illustrative 60-Portion Paneer Dinner (Scenario — Not Swiggy Financials)", size=11, color=CHARCOAL, bold=True)
add_pic(s4, "#s4-wf-img", CHART_S4_WF, 1.65, 4.7, w=18.9, alt="Waterfall chart from 3540 collections to 240 batch contribution")

# Trip-Cliff Chart Card (Right 38%)
add_rect(s4, "#s4-cl-bg", 21.6, 3.7, 10.95, 7.6, fill_color=WHITE, border_color=BORDER, rounded=True)
add_pic(s4, "#s4-cl-img", CHART_S4_CL, 21.85, 4.05, w=10.45, alt="Trip cliff chart showing drop from 240 at 60 portions to 69 at 61 portions")

# Stress Test Box (Right Bottom)
add_rect(s4, "#s4-disp-bg", 21.6, 11.75, 10.95, 2.25, fill_color=RED_BG, border_color=RED, border_pt=1.5, rounded=True)
add_text(s4, "#s4-disp-t", 22.0, 11.98, 10.1, 0.65, "⚠  DISPLACEMENT STRESS TEST", size=10, color=RED, bold=True)
add_text(s4, "#s4-disp-b", 22.0, 12.6, 10.1, 1.25, "Survey: 11/53 (20.8%) would have ordered Swiggy/Zomato.\nAt 60 portions ≈ 12.5 orders × ₹20 = ₹250 → wipes out ₹240!", size=9.8, color=CHARCOAL, line_spacing=1.24)

# Bottom 3 Evidence Cards
ev = [
    ("60 → 61 PORTIONS", "₹240  →  ₹69", "One extra portion triggers a 2nd ₹180 trip!", AMBER_BG, AMBER_TXT),
    ("ACTUAL MEDIAN SPEND", "₹82.5  (n = 50)", "₹59 side saves ~₹24 vs median spend & ~₹34 vs full meal", GREEN_BG, GREEN),
    ("PILOT METRICS STATUS", "Not Yet Measured", "Track 14-day repeat buyers & actual batch profit in pilot", CHARCOAL, WHITE),
]
for i, (lbl, big, sub, bgc, accent) in enumerate(ev):
    ex = 1.35 + i * 10.55
    add_rect(s4, f"#s4-ev-{i}", ex, 14.55, 10.05, 3.05, fill_color=bgc, rounded=True)
    add_text(s4, f"#s4-evl-{i}", ex + 0.4, 14.85, 9.2, 0.5, lbl, size=8.8, color=(AMBER if i == 2 else accent), bold=True)
    add_text(s4, f"#s4-evb-{i}", ex + 0.4, 15.35, 9.2, 1.0, big, size=22, color=(WHITE if i == 2 else CHARCOAL), bold=True)
    add_text(s4, f"#s4-evs-{i}", ex + 0.4, 16.4, 9.2, 0.95, sub, size=10, color=(RGBColor(0xD0, 0xD4, 0xDF) if i == 2 else SLATE))

add_footer(s4, 4, TOTAL, "Slide 4 of 5 (Core Pitch)  ·  Assumes ₹47 kitchen payout (incl. pack), ₹3 variable, ₹180/trip (≤60), ₹120 pickup staff. Excludes taxes & dev.")
add_notes(s4, "Do NOT call ₹3,540 platform revenue — ₹240 (₹4/portion) remains before fixed costs and displaced orders. First mathematical break-even is 34 portions (₹6 margin). Critically, our survey shows 11/53 (20.8%) would otherwise have ordered a full meal on Swiggy/Zomato — about 12.5 displaced orders per 60-portion batch, right on our 12-order break-even! So the pilot MUST test actual displacement against a comparison cohort.")

# ==========================================================================
# SLIDE 5 — Execution Ask & Future Growth (Closing Thali Returns!)
# ==========================================================================
s5 = prs.slides.add_slide(BLANK)
set_bg(s5, CHARCOAL)
add_morph_transition(s5, "med")
# !!actor-plate smoothly glides BACK onto the right bottom canvas!
add_scene_actors(s5, orb_pos=(20.5, 4.0), orb_d=19.0, orb_op=16, stripe_x=0.0, stripe_w=16.0, dot_pos=(1.6, 15.5),
                 plate_spec=(22.2, 10.1, 9.9), dark=True)

add_pill(s5, "#s5-kicker", 1.35, 1.15, 6.2, 0.72, "05  ·  PILOT ASK & ROADMAP", DARK_2, AMBER, size=9.2)
add_text(s5, "#s5-title", 1.35, 2.05, 29.0, 1.45, "Prove one dinner before expanding the menu.", size=36, color=WHITE, bold=True)

# Left Card: The 8-Dinner Pilot Ask & Pass Gates
add_rect(s5, "#s5-left", 1.35, 3.85, 18.2, 10.5, fill_color=DARK_2, rounded=True)
add_text(s5, "#s5-ask-h", 1.85, 4.25, 17.2, 0.6, "THE ASK  ·  8-DINNER TEST AT IIT GANDHINAGAR (382355)", size=9.5, color=AMBER, bold=True)
add_text(s5, "#s5-ask-b", 1.85, 4.9, 17.2, 1.5, "1 kitchen per dinner · 2 sides (Paneer ₹59, Dal ₹39) · 1 staffed pickup zone\nTest extended 4:00 PM cutoff directly informed by our survey!", size=13.5, color=WHITE, line_spacing=1.28)

add_rect(s5, "#s5-budget", 1.85, 6.65, 17.2, 2.6, fill_color=CHARCOAL, rounded=True)
add_text(s5, "#s5-bud-n", 2.25, 7.1, 6.5, 1.15, "₹28,400", size=34, color=ORANGE, bold=True)
add_text(s5, "#s5-bud-c", 8.95, 7.0, 9.7, 1.9, "+ ₹3,000 contingency reserve (₹31,400 gross before receipts).\nAt 480 paid portions = ₹28,320 collected\n(₹80 short after ₹2,000 setup).", size=10.2, color=RGBColor(0xD3, 0xD7, 0xE2), line_spacing=1.24)

add_text(s5, "#s5-gate-h", 1.85, 9.6, 17.2, 0.55, "EXPAND ONLY IF ALL 4 GATES PASS", size=9.5, color=GREEN, bold=True)
gates = [
    "≥ 30% paid 14-day repeat",
    "≥ 95% on-time availability",
    "Positive contrib. after displacement",
    "Zero unresolved safety issues",
]
for i, g in enumerate(gates):
    gx = 1.85 + (i % 2) * 8.75
    gy = 10.25 + (i // 2) * 1.45
    add_rect(s5, f"#s5-gt-{i}", gx, gy, 8.35, 1.12, fill_color=RGBColor(0x23, 0x3A, 0x33), rounded=True)
    add_text(s5, f"#s5-gtt-{i}", gx + 0.3, gy + 0.25, 7.75, 0.65, f"✓  {g}", size=11.5, color=WHITE, bold=True)

# Right Top: 3 Conditional Expansion Paths
paths = [
    ("IF kitchen costs drop at volume", "→ Group price-drop tiers (binding savings only)"),
    ("IF regional dishes requested", "→ Reverse Kitchen weekend specials"),
    ("IF club demand & volume hold", "→ Campus OS for events & fests"),
]
for i, (cond, nxt) in enumerate(paths):
    py = 3.85 + i * 2.15
    add_rect(s5, f"#s5-path-{i}", 20.4, py, 12.15, 1.82, fill_color=WHITE, rounded=True)
    add_text(s5, f"#s5-pc-{i}", 20.8, py + 0.22, 11.4, 0.55, cond, size=10, color=ORANGE, bold=True)
    add_text(s5, f"#s5-pn-{i}", 20.8, py + 0.82, 11.4, 0.78, nxt, size=12, color=CHARCOAL, bold=True)

add_text(s5, "#s5-close", 1.35, 15.05, 19.0, 2.0, "One campus. One dinner.\nOne question: will students pay again?", size=25, color=WHITE, bold=True, line_spacing=1.18)
add_footer(s5, 5, TOTAL, "Slide 5 of 5 (Core Pitch — Export Slides 1–5 for PDF)  ·  Proposed thresholds & illustrative budget; not achieved traction.", dark=True)
add_notes(s5, "Be crystal clear: this is an ask to run an 8-dinner test, not claiming the trial pays for software development. If students do not return without discounts or contribution depends on subsidies, we stop. End on the same plate from Slide 1, now upgraded.")

# ==========================================================================
# SLIDE 6 — IIT Gandhinagar Profit Guesstimate (3,200 Students)
# ==========================================================================
sg = prs.slides.add_slide(BLANK)
set_bg(sg, WARM_BG)
add_morph_transition(sg, "med")
add_scene_actors(sg, orb_pos=(26.0, -2.5), orb_d=14.0, orb_op=11, stripe_x=0.0, stripe_w=33.87, dot_pos=(1.5, 16.0),
                 plate_spec=(36.0, 10.7, 10.8))

add_pill(sg, "#s6g-kicker", 1.35, 1.15, 8.8, 0.72, "GUESSTIMATE  ·  3,200 IIT GANDHINAGAR STUDENTS", SOFT_OR, ORANGE, size=8.8)
add_text(sg, "#s6g-title", 1.35, 2.0, 31.2, 1.25, "Profit pool for Swiggy & partner restaurants.", size=29, color=CHARCOAL, bold=True)

# Top Bottom-Up Funnel (4 cards)
funnel = [
    ("CAMPUS BASE", "3,200", "Residential students", WHITE, CHARCOAL),
    ("SURVEY Q3 (OCCASION)", "84.9%", "~2,717 students / wk", WHITE, ORANGE),
    ("SURVEY Q6 (LIKELY 4–5)", "34.0%", "~923 interested", WHITE, GREEN),
    ("BASE CASE (20% / NIGHT)", "185 / night", "4 trips · ₹3.06L GMV/mo", CHARCOAL, AMBER),
]
for i, (fl, fv, fs, bgc, col) in enumerate(funnel):
    fx = 1.35 + i * 7.98
    add_rect(sg, f"#s6g-f-{i}", fx, 3.55, 7.25, 2.35, fill_color=bgc, border_color=(CHARCOAL if i == 3 else BORDER), rounded=True)
    add_text(sg, f"#s6g-fl-{i}", fx + 0.35, 3.82, 6.55, 0.48, fl, size=8.2, color=(AMBER if i == 3 else MUTED), bold=True)
    add_text(sg, f"#s6g-fv-{i}", fx + 0.35, 4.3, 6.55, 0.9, fv, size=22, color=(WHITE if i == 3 else col), bold=True)
    add_text(sg, f"#s6g-fs-{i}", fx + 0.35, 5.22, 6.55, 0.48, fs, size=9.2, color=(RGBColor(0xCB, 0xD0, 0xDE) if i == 3 else MUTED))
    if i < 3:
        add_text(sg, f"#s6g-fa-{i}", fx + 7.28, 4.3, 0.65, 0.7, "×" if i < 2 else "→", size=19, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)

# Left profit cards
add_rect(sg, "#s6g-rest", 1.35, 6.45, 13.0, 4.0, fill_color=CHARCOAL, rounded=True)
add_text(sg, "#s6g-rh", 1.8, 6.75, 12.1, 0.55, "RESTAURANT NET PROFIT (BASE · 185/NIGHT)", size=9, color=AMBER, bold=True)
add_text(sg, "#s6g-rv", 1.8, 7.35, 12.1, 1.3, "₹53,280 / mo", size=34, color=WHITE, bold=True)
add_text(sg, "#s6g-rs", 1.8, 8.75, 12.1, 1.2, "₹5.33 L / academic year (10 mos × 24 nights)\nAssumes est. ₹12/portion profit (₹47 payout − ₹35 cost).", size=10.2, color=RGBColor(0xD3, 0xD7, 0xE2), line_spacing=1.28)

add_rect(sg, "#s6g-sw", 1.35, 10.95, 13.0, 4.0, fill_color=ORANGE, rounded=True)
add_text(sg, "#s6g-sh", 1.8, 11.25, 12.1, 0.55, "SWIGGY CONTRIB. @ ₹69 (BELOW ALL SURVEY AVGS)", size=8.6, color=SOFT_OR, bold=True)
add_text(sg, "#s6g-sv", 1.8, 11.85, 12.1, 1.3, "₹64,200 / mo", size=34, color=WHITE, bold=True)
add_text(sg, "#s6g-ss", 1.8, 13.25, 12.1, 1.2, "Post 20.8% disp.: +₹45,960 / mo (₹4.60L/yr!)\nvs ₹59: ₹19.8K pre · ₹1.6K post  |  Bulk ₹43: ₹82.0K pre", size=9.6, color=WHITE, line_spacing=1.28)

add_rect(sg, "#s6g-note", 1.35, 15.35, 13.0, 1.9, fill_color=WHITE, border_color=BORDER, rounded=True)
add_text(sg, "#s6g-nt", 1.75, 15.62, 12.2, 1.35, "₹69 < ₹72 likely WTP median < ₹82.5 median spend < ₹92.1 mean spend.\n72% of likely buyers accept ₹69+ · Cons. post-disp: +₹21.3K/mo!", size=9.0, color=SLATE, line_spacing=1.35)

# Right Chart
add_rect(sg, "#s6g-ch-bg", 14.95, 6.45, 17.6, 10.8, fill_color=WHITE, border_color=BORDER, rounded=True)
add_pic(sg, "#s6g-ch", CHART_GS, 15.3, 6.9, w=16.9, alt="IIT Gandhinagar monthly profit pool comparison chart")

add_footer(sg, 6, TOTAL, "Guesstimate (1 Campus = IITGN 382355) · 24 active mess nights/mo, 10-month academic year. Illustrative assumptions — not Swiggy actuals.")
add_notes(sg, "Anchored to 3,200 IIT Gandhinagar students x 84.9% occasion (Q3) x 34.0% likely (Q6) = ~923 interested students. Base case (20% active/night = 185 orders): Restaurant earns ~₹53.3K/mo (₹5.33L/acad yr) at est. ₹12/portion profit; Swiggy earns ₹19.8K/mo pre-disp (+₹1.6K post-disp), jumping to ₹37.6K/mo pre-disp with ₹43 bulk payout (QT-101).")

# ==========================================================================
# SLIDE 7 — Live Product Showcase (Actual Website Built!)
# ==========================================================================
sw = prs.slides.add_slide(BLANK)
set_bg(sw, CHARCOAL)
add_morph_transition(sw, "med")
add_scene_actors(sw, orb_pos=(-4.5, -2.5), orb_d=14.5, orb_op=16, stripe_x=0.0, stripe_w=33.87, dot_pos=(31.2, 16.0),
                 plate_spec=(36.0, 10.7, 10.8), dark=True)

add_pill(sw, "#s7w-kicker", 1.35, 1.0, 7.6, 0.72, "LIVE WORKING PRODUCT  ·  NOT JUST MOCKUPS", DARK_2, GREEN, size=8.8)
add_text(sw, "#s7w-title", 1.35, 1.85, 23.0, 1.2, "Built, deployed & ready to sell today.", size=30, color=WHITE, bold=True)
add_pill(sw, "#s7w-btn", 25.0, 1.9, 7.55, 0.9, "mehu2807-a11y.github.io/swiggy-campus-kitchen", ORANGE, WHITE, size=8.0)

# macOS Browser Frame on Left (width 21.8 cm)
add_rect(sw, "#s7w-brw", 1.35, 3.35, 21.8, 14.3, fill_color=DARK_2, border_color=RGBColor(0x3B, 0x43, 0x5A), rounded=True)
add_circle(sw, "#s7w-dot1", 1.75, 3.68, 0.34, RGBColor(0xFF, 0x5F, 0x56))
add_circle(sw, "#s7w-dot2", 2.25, 3.68, 0.34, RGBColor(0xFF, 0xBD, 0x2E))
add_circle(sw, "#s7w-dot3", 2.75, 3.68, 0.34, RGBColor(0x27, 0xC9, 0x3F))
add_rect(sw, "#s7w-urlbar", 4.6, 3.55, 15.2, 0.58, fill_color=CHARCOAL, rounded=True)
add_text(sw, "#s7w-urltxt", 4.8, 3.63, 14.8, 0.45, "https://mehu2807-a11y.github.io/swiggy-campus-kitchen/", size=8.8, color=RGBColor(0xCB, 0xD0, 0xDE), align=PP_ALIGN.CENTER)
add_pic(sw, "#s7w-shot", WEB_SHOT, 1.55, 4.3, w=21.4, alt="Screenshot of live Swiggy Campus Kitchen IIT Gandhinagar website")

# 4 Product Selling Highlights on Right
w_feats = [
    ("01 · PINCODE STORE ROUTING", "1 College = 1 Store (382355)", "Auto-filters dishes & pickup desks to IIT Gandhinagar; waitlist for other pincodes."),
    ("02 · CHECKOUT TIME WINDOW", "Live 11 AM – 3 PM Auto-Lock", "Countdown timer + Admin open/close switch that locks ADD + buttons cleanly."),
    ("03 · STUDENT CHECKOUT", "Coupons + QR Pickup Pass", "2-column checkout (CAMPUS10, UPI/Wallet) → instant CK-XXXX QR pass."),
    ("04 · 3 WORKING PORTALS", "Student · Kitchen · Admin", "Production sheet, duplicate-scan rejection, quote matrix & 60→61 simulator."),
]
for i, (wk, wh, wb) in enumerate(w_feats):
    wy = 3.35 + i * 3.1
    add_rect(sw, f"#s7w-f-{i}", 23.75, wy, 8.8, 2.78, fill_color=DARK_2, rounded=True)
    add_text(sw, f"#s7w-fk-{i}", 24.15, wy + 0.25, 8.0, 0.45, wk, size=8.0, color=AMBER if i != 1 else GREEN, bold=True)
    add_text(sw, f"#s7w-fh-{i}", 24.15, wy + 0.72, 8.0, 0.65, wh, size=12.5, color=WHITE, bold=True)
    add_text(sw, f"#s7w-fb-{i}", 24.15, wy + 1.4, 8.0, 1.2, wb, size=9.4, color=RGBColor(0xCB, 0xD0, 0xDE), line_spacing=1.25)

add_rect(sw, "#s7w-cta-box", 23.75, 15.85, 8.8, 1.8, fill_color=ORANGE, rounded=True)
add_text(sw, "#s7w-ctat", 24.15, 16.15, 8.0, 1.2, "Interactive Demo Live!\nOpen deck.html Slide 7 → ⚡ Try Live", size=11, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

add_footer(sw, 7, TOTAL, "Live Website Showcase  ·  Built in HTML, CSS & JS  ·  Demo localStorage mode (no real money charged).", dark=True)
add_notes(sw, "Showcase the real deployed website for IIT Gandhinagar (382355). Demo the live pincode bar, Checkout Window (11 AM - 3 PM) with Admin lock toggle, dedicated 2-column Student Checkout with CAMPUS10 coupon, and QR pickup pass with duplicate-scan rejection.")

# ==========================================================================
# SLIDE 8 — Live Website: Menu Grid & 3 Role Portals
# ==========================================================================
sm = prs.slides.add_slide(BLANK)
set_bg(sm, WARM_BG)
add_morph_transition(sm, "med")
add_scene_actors(sm, orb_pos=(26.0, 11.0), orb_d=14.0, orb_op=10, stripe_x=0.0, stripe_w=33.87, dot_pos=(1.5, 2.0),
                 plate_spec=(36.0, 10.7, 10.8))

add_pill(sm, "#s8m-kicker", 1.35, 1.0, 7.2, 0.7, "LIVE WEBSITE  ·  MENU & 3-PORTAL SYSTEM", SOFT_OR, ORANGE, size=8.6)
add_text(sm, "#s8m-title", 1.35, 1.82, 22.0, 1.15, "Built for students, kitchens & campus ops.", size=28, color=CHARCOAL, bold=True)
add_pill(sm, "#s8m-url", 23.6, 1.85, 8.95, 0.85, "mehu2807-a11y.github.io/swiggy-campus-kitchen", CHARCOAL, WHITE, size=8.0)

add_rect(sm, "#s8m-fr", 1.35, 3.25, 31.2, 9.65, fill_color=WHITE, border_color=BORDER, rounded=True)
add_pic(sm, "#s8m-img", WEB_MENU, 1.65, 3.45, w=30.6, h=9.25, alt="Live Swiggy Campus Kitchen menu grid and filter chips")

p_cards = [
    ("01 · STUDENT PORTAL", "Checkout & QR Pass", "2-column checkout (CAMPUS10, UPI/Wallet) → instant CK-XXXX QR pass & 5-step tracker.", WHITE, ORANGE, CHARCOAL),
    ("02 · RESTAURANT PORTAL", "Production & QR Scan", "Exact kg batch sheets, 30/60/100 quotes & live pickup duplicate-scan rejection.", WHITE, GREEN, CHARCOAL),
    ("03 · ADMIN CONSOLE", "Pincode & Ops Control", "Stores matrix, open/close Checkout Window toggle, CSV export & 60→61 simulator.", CHARCOAL, AMBER, WHITE),
]
for i, (pk, ph, pb, bgc, kc, tc) in enumerate(p_cards):
    px = 1.35 + i * 10.6
    add_rect(sm, f"#s8m-p-{i}", px, 13.35, 10.0, 3.9, fill_color=bgc, border_color=(CHARCOAL if i == 2 else BORDER), rounded=True)
    add_text(sm, f"#s8m-pk-{i}", px + 0.4, 13.68, 9.2, 0.5, pk, size=8.6, color=kc, bold=True)
    add_text(sm, f"#s8m-ph-{i}", px + 0.4, 14.25, 9.2, 0.72, ph, size=14.5, color=tc, bold=True)
    add_text(sm, f"#s8m-pb-{i}", px + 0.4, 15.05, 9.2, 1.85, pb, size=10.2, color=(RGBColor(0xCB, 0xD0, 0xDE) if i == 2 else SLATE), line_spacing=1.28)

add_footer(sm, 8, TOTAL, "Live Website Showcase (2 of 2)  ·  https://mehu2807-a11y.github.io/swiggy-campus-kitchen/")
add_notes(sm, "Walk judges through the actual working storefront menu, Quick Reorder bar, and all 3 role portals built on the same live URL.")

# ==========================================================================
# SLIDE 9 — Data Appendix: Actual Spend & Counterfactual Displacement (N=53)
# ==========================================================================
s6 = prs.slides.add_slide(BLANK)
set_bg(s6, WHITE)
add_morph_transition(s6, "med")
add_scene_actors(s6, orb_pos=(30.0, -2.5), orb_d=12.0, orb_op=11, stripe_x=0.0, stripe_w=33.87, dot_pos=(1.5, 16.0),
                 plate_spec=(36.0, 10.7, 10.8))

add_pill(s6, "#s6-kicker", 1.35, 1.15, 7.6, 0.72, "APPENDIX A  ·  CLEANED SURVEY DATA (N = 53)", SOFT_OR, ORANGE, size=9.0)
add_text(s6, "#s6-title", 1.35, 2.0, 31.2, 1.25, "What students actually spend — and what gets displaced.", size=27.5, color=CHARCOAL, bold=True)

kpis6 = [
    ("MEAN LAST SPEND", f"₹{STATS['spend']['mean']}", "n = 50 valid responses"),
    ("MEDIAN SPEND", f"₹{STATS['spend']['median']}", "IQR: ₹70 – ₹100"),
    ("FULL MEAL MEDIAN", f"₹{STATS['spend']['full_meal_median']}", "vs ₹59 paneer side"),
    ("DISPLACEMENT RISK", "20.8%", "11 / 53 used Swiggy/Zomato"),
]
for i, (kl, kv, ks) in enumerate(kpis6):
    kx = 1.35 + i * 7.95
    add_rect(s6, f"#s6-k-{i}", kx, 3.65, 7.4, 2.4, fill_color=(RED_BG if i == 3 else WARM_BG), border_color=(RED if i == 3 else BORDER), rounded=True)
    add_text(s6, f"#s6-kl-{i}", kx + 0.35, 3.9, 6.7, 0.5, kl, size=8.5, color=(RED if i == 3 else ORANGE), bold=True)
    add_text(s6, f"#s6-kv-{i}", kx + 0.35, 4.4, 6.7, 0.95, kv, size=24, color=CHARCOAL, bold=True)
    add_text(s6, f"#s6-ks-{i}", kx + 0.35, 5.4, 6.7, 0.5, ks, size=9.5, color=MUTED)

add_rect(s6, "#s6-ch-bg", 1.35, 6.55, 31.2, 10.65, fill_color=WHITE, border_color=BORDER, rounded=True)
add_pic(s6, "#s6-ch", CHART_S6, 1.75, 6.85, w=30.4, alt="Spend distribution histogram and counterfactual displacement chart")

add_footer(s6, 9, TOTAL, "Appendix Slide 9  ·  Raw strings cleaned in survey_clean.csv (e.g. '150-200' → ₹175 midpoint; '200-250' → ₹225; 'Not applicable' → blank).")
add_notes(s6, "All messy Google Form strings were parsed honestly into survey_clean.csv. Range answers like '150-200' use midpoint ₹175. Median spend is ₹82.5 across 50 valid buyers. 79.2% of counterfactual answers are incremental to Swiggy (mess food, canteen, skipped/snacks), while 20.8% (11/53) represent potential Swiggy/Zomato displacement.")

# ==========================================================================
# SLIDE 7 — Data Appendix: Pre-Book Intent & Top Barriers
# ==========================================================================
s7 = prs.slides.add_slide(BLANK)
set_bg(s7, WARM_BG)
add_morph_transition(s7, "med")
add_scene_actors(s7, orb_pos=(-4.0, 12.0), orb_d=13.0, orb_op=11, stripe_x=8.0, stripe_w=18.0, dot_pos=(31.2, 2.0),
                 plate_spec=(36.0, 10.7, 10.8))

add_pill(s7, "#s7-kicker", 1.35, 1.15, 7.6, 0.72, "APPENDIX B  ·  INTENT & FIXABLE FRICTION", SOFT_OR, ORANGE, size=9.0)
add_text(s7, "#s7-title", 1.35, 2.0, 31.2, 1.25, "60% of barriers are operational — not lack of demand.", size=28, color=CHARCOAL, bold=True)

add_rect(s7, "#s7-ch-bg", 1.35, 3.6, 31.2, 10.15, fill_color=WHITE, border_color=BORDER, rounded=True)
add_pic(s7, "#s7-ch", CHART_S7, 2.35, 3.85, w=29.1, alt="Likelihood 1-5 bar chart and top barriers horizontal bar chart")

acts = [
    ("1. EXTEND CUTOFF (32%)", "17 / 53 cited '3 PM too early'", "Test 4:00 PM lock + live Checkout Window timer in our web app."),
    ("2. HOSTEL-GATE PICKUP (28%)", "15 / 53 cited walk / evening class", "3 close hostel desks + test a late-evening pickup slot (8:30–9 PM)."),
    ("3. VALUE ANCHORING (17%)", "9 / 53 cited price too high", "Lead with ₹39 Dal Makhani alongside ₹59 Paneer; no surge fees."),
]
for i, (ah, am, ad) in enumerate(acts):
    ax = 1.35 + i * 10.6
    add_rect(s7, f"#s7-a-{i}", ax, 14.2, 9.95, 3.3, fill_color=CHARCOAL if i == 0 else WHITE, border_color=BORDER, rounded=True)
    add_text(s7, f"#s7-ah-{i}", ax + 0.4, 14.5, 9.1, 0.55, ah, size=9.5, color=(AMBER if i == 0 else ORANGE), bold=True)
    add_text(s7, f"#s7-am-{i}", ax + 0.4, 15.05, 9.1, 0.65, am, size=12.5, color=(WHITE if i == 0 else CHARCOAL), bold=True)
    add_text(s7, f"#s7-ad-{i}", ax + 0.4, 15.75, 9.1, 1.4, ad, size=10.5, color=(RGBColor(0xD3, 0xD7, 0xE2) if i == 0 else SLATE), line_spacing=1.24)

add_footer(s7, 10, TOTAL, "Appendix Slide 10  ·  17 (cutoff) + 15 (pickup walk/timing) = 32 of 53 responses (60.4%) — both directly solvable before scaling.")
add_notes(s7, "Top-2 box pre-book intent (score 4-5) is 34.0% (18/53; mean 2.64/5). Crucially, the top two objections — 3 PM cutoff (32%) and walking to pickup at 8 PM (28%) — represent 60% of all barriers and are operational fixes we can test directly in the pilot.")

# ==========================================================================
# SLIDE 8 — Data Quality Audit & Live Interactive Prototype
# ==========================================================================
s8 = prs.slides.add_slide(BLANK)
set_bg(s8, CHARCOAL)
add_morph_transition(s8, "med")
add_scene_actors(s8, orb_pos=(22.0, 2.0), orb_d=16.0, orb_op=14, stripe_x=0.0, stripe_w=33.87, dot_pos=(2.0, 15.5),
                 plate_spec=(36.0, 10.7, 10.8), dark=True)

add_pill(s8, "#s8-kicker", 1.35, 1.15, 7.6, 0.72, "APPENDIX C  ·  DATA HYGIENE & LIVE DEMO", DARK_2, AMBER, size=9.0)
add_text(s8, "#s8-title", 1.35, 2.0, 30.5, 1.35, "Honest data audit & live IIT Gandhinagar prototype.", size=34, color=WHITE, bold=True)

# Left Panel: Data Cleaning & Anomaly Audit
add_rect(s8, "#s8-dq", 1.35, 3.85, 15.8, 12.8, fill_color=DARK_2, rounded=True)
add_text(s8, "#s8-dqh", 1.85, 4.25, 14.8, 0.65, "DATA CLEANING & HONEST ANOMALY CHECK", size=10, color=AMBER, bold=True)
audit_rows = [
    ("Messy Spend Text Cleaned", "'150-200' → ₹175  |  'Swiggy 200-250' → ₹225\n'₹120' → ₹120  |  'Not applicable' → blank (n=50 valid)"),
    ("7 Skip-Logic Mismatches Flagged", "Single-section form allowed 1 'Yes' + N/A and 6 'No' + action.\nAll preserved transparently in survey_clean.csv (consistent_flag)."),
    ("WTP Anomaly Caught (Critical!)", "Likely buyers (4–5): median WTP = ₹72 (realistic!)\nUnlikely buyers (1–2): median WTP = ₹170 (suspect scale confusion /\ninconsistent with 'Price is too high' barrier)."),
    ("How to Update Later", "All text boxes & charts are editable. Replace survey_raw.csv\nand re-run generate_charts.py + build_pptx.py anytime."),
]
for i, (at, ab) in enumerate(audit_rows):
    ry = 5.15 + i * 2.7
    add_rect(s8, f"#s8-dqr-{i}", 1.85, ry, 14.8, 2.35, fill_color=CHARCOAL, rounded=True)
    add_text(s8, f"#s8-dqrt-{i}", 2.2, ry + 0.25, 14.0, 0.55, at, size=12, color=ORANGE, bold=True)
    add_text(s8, f"#s8-dqrb-{i}", 2.2, ry + 0.85, 14.0, 1.35, ab, size=9.6, color=RGBColor(0xDC, 0xE0, 0xEC), line_spacing=1.22)

# Right Panel: Live Prototype Card
add_rect(s8, "#s8-proto", 18.0, 3.85, 14.55, 12.8, fill_color=WHITE, rounded=True)
add_text(s8, "#s8-prh", 18.5, 4.25, 13.5, 0.6, "LIVE WORKING PROTOTYPE (IITGN · 382355)", size=10, color=ORANGE, bold=True)
add_text(s8, "#s8-pru", 18.5, 4.9, 13.5, 1.35, "mehu2807-a11y.github.io/\nswiggy-campus-kitchen/", size=15.5, color=CHARCOAL, bold=True, line_spacing=1.2)

feats = [
    "Pincode-mapped 1-store-per-college routing (382355 active)",
    "Live Checkout Time Window (11 AM – 3 PM) with auto-lock",
    "Dedicated 2-column Student Checkout + Coupons (CAMPUS10)",
    "Single-use CK-XXXX QR pass + duplicate scan rejection",
    "3 Role Portals: Customer · Restaurant Partner · Admin",
    "Interactive 60 → 61 Unit Economics Trip-Cliff Simulator",
]
for i, ftxt in enumerate(feats):
    add_text(s8, f"#s8-ft-{i}", 18.5, 6.8 + i * 1.08, 13.5, 0.85, f"✓  {ftxt}", size=11.0, color=SLATE, bold=True)

add_pill(s8, "#s8-note-pill", 18.5, 13.7, 13.55, 1.0, "Open in PowerPoint 365 / Keynote for Morph motion!", SOFT_OR, ORANGE, size=10.2)
add_text(s8, "#s8-dl", 18.5, 14.95, 13.5, 1.1, "Companion files in d:\\Swiggy:\nsurvey_clean.csv  ·  survey_stats.json  ·  charts/*.png", size=9.8, color=MUTED, align=PP_ALIGN.CENTER)

add_footer(s8, 11, TOTAL, "Appendix Slide 11  ·  Food for Thought 2.0 working deck · Slides 1–5 core + IITGN Guesstimate + Live Website.", dark=True)
add_notes(s8, "Explain data cleaning honesty and point judges to the live IIT Gandhinagar (382355) Campus Kitchen prototype. Highlight the WTP anomaly split (₹72 among likely buyers vs ₹170 among unlikely buyers) — judges respect critical analysis over inflated numbers. Note: open in PowerPoint 365 / PowerPoint Online / Keynote / WPS to enjoy the Morph transitions.")

# ==========================================================================
# SLIDE 12 — Closing: Try Swiggy Campus Kitchen Live (Clickable Links!)
# ==========================================================================
sc = prs.slides.add_slide(BLANK)
set_bg(sc, CHARCOAL)
add_morph_transition(sc, "med")
add_scene_actors(sc, orb_pos=(20.0, -2.0), orb_d=19.0, orb_op=18, stripe_x=0.0, stripe_w=33.87, dot_pos=(2.0, 15.8),
                 plate_spec=(36.0, 10.7, 10.8), dark=True)

add_pill(sc, "#s12-kick", 11.4, 2.0, 11.0, 0.8, "FOOD FOR THOUGHT 2.0  ·  IIT GANDHINAGAR (382355)", DARK_2, AMBER, size=9.2)
add_text(sc, "#s12-title", 2.0, 3.3, 29.87, 3.5, "Keep the mess.\nUpgrade the meal.", size=44, color=WHITE, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.12)
add_text(sc, "#s12-sub", 3.5, 7.65, 26.87, 1.0, "Try the live ordering, Checkout Window & pickup platform right now.", size=17, color=RGBColor(0xD3, 0xD7, 0xE2), align=PP_ALIGN.CENTER)

links_data = [
    ("LIVE STOREFRONT & PORTALS", "Open Campus Kitchen ↗", "https://mehu2807-a11y.github.io/swiggy-campus-kitchen/", ORANGE, WHITE),
    ("ANIMATED HTML PITCH DECK", "Open Interactive Deck ↗", "https://mehu2807-a11y.github.io/swiggy-campus-kitchen/deck.html", DARK_2, AMBER),
    ("SOURCE CODE & SURVEY CSV", "GitHub Repository ↗", "https://github.com/mehu2807-a11y/swiggy-campus-kitchen", DARK_2, GREEN),
]
for i, (lk, lh, lurl, bgc, kc) in enumerate(links_data):
    lx = 1.6 + i * 10.35
    card = add_rect(sc, f"#s12-l-{i}", lx, 9.3, 9.85, 4.15, fill_color=bgc, border_color=(ORANGE if i == 0 else RGBColor(0x3B, 0x43, 0x5A)), rounded=True)
    card.click_action.hyperlink.address = lurl
    add_text(sc, f"#s12-lk-{i}", lx + 0.45, 9.75, 8.95, 0.55, lk, size=8.6, color=(SOFT_OR if i == 0 else kc), bold=True)
    htb = add_text(sc, f"#s12-lh-{i}", lx + 0.45, 10.4, 8.95, 0.85, lh, size=16.5, color=WHITE, bold=True)
    htb.click_action.hyperlink.address = lurl
    tb = add_text(sc, f"#s12-lu-{i}", lx + 0.45, 11.45, 8.95, 1.55, lurl, size=9.6, color=(WHITE if i == 0 else RGBColor(0xE2, 0xE6, 0xF2)), bold=True)
    tb.click_action.hyperlink.address = lurl

add_pill(sc, "#s12-info", 3.4, 14.55, 27.0, 1.15, "Demo PIN: 382355  ·  Coupons: CAMPUS10 / FIRSTBITE  ·  Kitchen: kitchen@spicecraft.in / kitchen123  ·  Admin: authorised access", DARK_2, WHITE, size=9.8)
add_footer(sc, 12, TOTAL, "Thank you  ·  Swiggy Campus Kitchen  ·  https://mehu2807-a11y.github.io/swiggy-campus-kitchen/", dark=True)
add_notes(sc, "Leave this slide up during Q&A with all 3 clickable links ready for judges. Mention PIN 382355 for IIT Gandhinagar and coupon CAMPUS10 in the Student Checkout Window.")

OUT_PPTX = r"d:\Swiggy\Swiggy_Campus_Kitchen_Pitch.pptx"
prs.save(OUT_PPTX)
print("Saved:", OUT_PPTX, "Slides:", len(prs.slides), "Size bytes:", os.path.getsize(OUT_PPTX))
