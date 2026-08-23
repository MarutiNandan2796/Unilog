"""
Render three PNG screenshots straight from real pipeline_output.json data —
no mockup values. Matches the deck's visual system (navy/teal/amber on
warm-white cards).
"""
import json
from PIL import Image, ImageDraw, ImageFont

NAVY = (18, 27, 48)
NAVY_2 = (27, 42, 74)
TEAL = (15, 110, 86)
TEAL_LT = (225, 245, 238)
AMBER = (239, 159, 39)
AMBER_LT = (250, 238, 218)
INK = (31, 35, 40)
SUB = (91, 98, 112)
CARD = (247, 246, 242)
WHITE = (255, 255, 255)
LINE = (227, 225, 218)

FDIR = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(FDIR + name, size)

F_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)
F_REG = lambda s: font("DejaVuSans.ttf", s)
F_MONO = lambda s: font("DejaVuSansMono.ttf", s)

W, H = 900, 900

def rounded(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def wrap(draw, text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def panel_input(row):
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    d.text((50, 40), "INPUT ROW", font=F_BOLD(16), fill=TEAL)
    d.text((50, 68), "Raw catalogue record", font=F_BOLD(30), fill=INK)

    y = 140
    fields = ["Mfg_Part_Num", "Part_Desc", "E1_Brand", "Unilog_Brand", "DIB_Brand", "Part_Manuf"]
    for field in fields:
        val = row[field]
        rounded(d, (50, y, W - 50, y + 92), 10, fill=CARD)
        d.text((72, y + 16), field.upper(), font=F_BOLD(12), fill=TEAL)
        color = (170, 60, 40) if val.strip().lower().startswith("--") else INK
        d.text((72, y + 40), val, font=F_MONO(18), fill=color)
        y += 108

    d.text((50, y + 20), "Fields in red are placeholder values (\"-- Unbranded --\" etc.) — the", font=F_REG(13), fill=SUB)
    d.text((50, y + 40), "pipeline treats these as empty, not as data.", font=F_REG(13), fill=SUB)
    return img.crop((0, 0, W, y + 80))


def panel_generated(rec):
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    d.text((50, 40), "GENERATED RECORD", font=F_BOLD(16), fill=TEAL)
    d.text((50, 68), "Structured output", font=F_BOLD(30), fill=INK)

    y = 140
    # classpath
    rounded(d, (50, y, W - 50, y + 80), 10, fill=NAVY_2)
    d.text((70, y + 14), "CLASSPATH", font=F_BOLD(12), fill=AMBER)
    for i, line in enumerate(wrap(d, rec["classpath"] or "Unresolved", F_REG(15), W - 140)):
        d.text((70, y + 38 + i * 20), line, font=F_REG(15), fill=WHITE)
    y += 96

    # manufacturer/brand
    mfr = rec["manufacturer"]
    rounded(d, (50, y, W - 50, y + 80), 10, fill=TEAL_LT)
    d.text((70, y + 14), "MANUFACTURER / BRAND", font=F_BOLD(12), fill=(8, 80, 65))
    d.text((70, y + 38), f'{mfr["manufacturer"]}  \u00b7  {mfr["brand"]}', font=F_BOLD(16), fill=(8, 80, 65))
    d.text((70, y + 60), f'confidence {mfr["confidence"]}  \u00b7  {mfr["source"]}', font=F_REG(12), fill=(8, 80, 65))
    y += 96

    # attributes
    rounded(d, (50, y, W - 50, y + 34 + 26 * max(1, len(rec["attributes"]))), 10, fill=CARD)
    d.text((70, y + 12), "EXTRACTED ATTRIBUTES", font=F_BOLD(12), fill=TEAL)
    ay = y + 36
    for k, v in rec["attributes"].items():
        d.text((70, ay), f"{k}:", font=F_BOLD(13), fill=INK)
        d.text((230, ay), v, font=F_REG(13), fill=INK)
        ay += 26
    y = ay + 20

    # title
    rounded(d, (50, y, W - 50, y + 90), 10, fill=AMBER_LT)
    d.text((70, y + 14), "GENERATED TITLE", font=F_BOLD(12), fill=(99, 56, 6))
    for i, line in enumerate(wrap(d, rec["generated"]["title"], F_REG(14), W - 140)):
        d.text((70, y + 38 + i * 19), line, font=F_REG(14), fill=(99, 56, 6))
    y += 106

    # confidence + review
    flag_color = (153, 60, 30) if rec["needs_review"] else TEAL
    flag_bg = (250, 236, 227) if rec["needs_review"] else TEAL_LT
    rounded(d, (50, y, W - 50, y + 70), 10, fill=flag_bg)
    status = "NEEDS REVIEW" if rec["needs_review"] else "READY TO SHIP"
    d.text((70, y + 12), f"{status}  \u00b7  overall confidence {rec['overall_confidence']}", font=F_BOLD(14), fill=flag_color)
    reason = "; ".join(rec["review_reason"]) if rec["review_reason"] else "all required attributes resolved"
    for i, line in enumerate(wrap(d, reason, F_REG(12), W - 140)):
        d.text((70, y + 38 + i * 16), line, font=F_REG(12), fill=flag_color)

    return img.crop((0, 0, W, y + 90))


def panel_review(rec, all_recs):
    img = Image.new("RGB", (W, 560), WHITE)
    d = ImageDraw.Draw(img)
    d.text((50, 40), "REVIEWER CONSOLE", font=F_BOLD(16), fill=TEAL)
    d.text((50, 68), "Human-in-the-loop queue", font=F_BOLD(30), fill=INK)

    panel_bottom = 140 + 40 + 70 * len(all_recs) + 10

    # queue list
    rounded(d, (50, 140, 300, panel_bottom), 10, outline=LINE, width=2, fill=WHITE)
    d.text((70, 156), "REVIEW QUEUE", font=F_BOLD(12), fill=TEAL)
    qy = 190
    for i, r in enumerate(all_recs):
        selected = r is rec
        if selected:
            rounded(d, (64, qy, 286, qy + 56), 8, fill=TEAL_LT)
        pn = r["input"]["Mfg_Part_Num"]
        d.text((80, qy + 10), pn, font=F_BOLD(13), fill=INK)
        conf_color = (153, 60, 30) if r["needs_review"] else TEAL
        d.text((80, qy + 32), f"confidence {r['overall_confidence']}", font=F_REG(11), fill=conf_color)
        qy += 70

    # detail panel
    dx = 330
    detail_bottom = 470
    rounded(d, (dx, 140, W - 50, detail_bottom), 10, outline=LINE, width=2, fill=WHITE)
    d.text((dx + 24, 162), f'{rec["input"]["Mfg_Part_Num"]}  \u2014  field flagged for review', font=F_BOLD(15), fill=INK)

    reason = rec["review_reason"][0] if rec["review_reason"] else "low confidence"
    for i, wl in enumerate(wrap(d, f"Reason: {reason}", F_REG(12), W - dx - 100)):
        d.text((dx + 24, 196 + i * 17), wl, font=F_REG(12), fill=SUB)

    ey = 232
    rounded(d, (dx + 24, ey, W - 74, ey + 130), 8, fill=CARD)
    d.text((dx + 44, ey + 16), "SOURCE EVIDENCE (Part_Desc)", font=F_BOLD(11), fill=TEAL)
    d.text((dx + 44, ey + 40), f'"{rec["input"]["Part_Desc"]}"', font=F_MONO(15), fill=INK)
    trace_lines = [f"{k}: {v}" for k, v in list(rec["attribute_trace"].items())[:3]] or [rec["classification_trace"]]
    ty = ey + 74
    for line in trace_lines:
        for wl in wrap(d, line, F_REG(11), W - 74 - dx - 60):
            d.text((dx + 44, ty), wl, font=F_REG(11), fill=SUB)
            ty += 16

    by = ey + 160
    rounded(d, (dx + 24, by, dx + 170, by + 50), 8, fill=TEAL)
    d.text((dx + 48, by + 15), "Approve", font=F_BOLD(14), fill=WHITE)
    rounded(d, (dx + 190, by, dx + 340, by + 50), 8, outline=LINE, width=2, fill=WHITE)
    d.text((dx + 210, by + 15), "Edit value", font=F_BOLD(14), fill=INK)

    bottom = max(panel_bottom, detail_bottom) + 30
    return img.crop((0, 0, W, bottom))


if __name__ == "__main__":
    with open("pipeline_output.json") as f:
        records = json.load(f)

    panel_input(records[0]["input"]).save("shot_input.png")
    panel_generated(records[1]).save("shot_generated.png")
    panel_review(records[0], records).save("shot_review.png")
    print("saved shot_input.png, shot_generated.png, shot_review.png")
