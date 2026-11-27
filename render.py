#!/usr/bin/env python3
"""Render 'The World in One Day' — a classic broadsheet front page summing up
Friday 27 November 2026 in a single 1024x1024 PNG (entry.png).

Style: ivory paper, black ink, serif display type, hairline rules, no photos.
Layout is cursor-driven; every block reports where it ended so nothing can
silently overflow its region.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 241, 227)
INK = (22, 19, 16)
FADED = (92, 84, 70)

FD = "/usr/share/fonts/truetype/noto/"
DISPLAY_BLACK = FD + "NotoSerifDisplay-Black.ttf"
DISPLAY_BOLD = FD + "NotoSerifDisplay-Bold.ttf"
SERIF = FD + "NotoSerif-Regular.ttf"
SERIF_BOLD = FD + "NotoSerif-Bold.ttf"
SERIF_SEMI = FD + "NotoSerif-SemiBold.ttf"
SERIF_IT = FD + "NotoSerif-Italic.ttf"

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def F(path, size):
    return ImageFont.truetype(path, size)


def tw(s, f):
    return d.textlength(s, font=f)


def wrap(text, f, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if tw(trial, f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def tracked_width(s, f, tracking):
    return sum(tw(ch, f) for ch in s) + tracking * max(0, len(s) - 1)


def draw_tracked(x, y, s, f, tracking, fill=INK):
    """Draw letterspaced text starting at x; returns the end x."""
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += tw(ch, f) + tracking
    return x


def draw_tracked_center(cx, y, s, f, tracking, fill=INK):
    x = cx - tracked_width(s, f, tracking) / 2
    return draw_tracked(x, y, s, f, tracking, fill)


def draw_centered(cx, y, s, f, fill=INK):
    d.text((cx - tw(s, f) / 2, y), s, font=f, fill=fill)


def rule(x0, x1, y, wdt=1, fill=INK):
    d.rectangle([x0, y, x1, y + wdt - 1], fill=fill)


def body(x, y, w, text, f, lh, justify=True, fill=INK):
    """Draw wrapped body text, optionally justified; returns end y."""
    lines = wrap(text, f, w)
    for i, line in enumerate(lines):
        words = line.split()
        if justify and i < len(lines) - 1 and len(words) > 1:
            gap = (w - sum(tw(wd, f) for wd in words)) / (len(words) - 1)
            cx = x
            for wd in words:
                d.text((cx, y), wd, font=f, fill=fill)
                cx += tw(wd, f) + gap
        else:
            d.text((x, y), line, font=f, fill=fill)
        y += lh
    return y


def panel(x, y, w, dateline, headline, text, head_size=21, body_size=12):
    """One news panel: dateline, headline, body. Returns end y."""
    f_date = F(SERIF_BOLD, 12)
    draw_tracked(x, y, dateline, f_date, 2.2)
    y += 19
    f_head = F(DISPLAY_BOLD, head_size)
    for line in wrap(headline, f_head, w):
        d.text((x, y), line, font=f_head, fill=INK)
        y += int(head_size * 1.16)
    y += 3
    y = body(x, y, w, text, F(SERIF, body_size), int(body_size * 1.30))
    return y


def separator(x, y, w):
    """A small centred '* * *' ornament between stacked panels."""
    f = F(SERIF, 11)
    draw_centered(x + w / 2, y, "*  *  *", f, fill=FADED)
    return y + 17


# ---------------------------------------------------------------- frame
d.rectangle([15, 15, W - 16, H - 16], outline=INK, width=2)
d.rectangle([20, 20, W - 21, H - 21], outline=INK, width=1)

MX = 40                # content margin
CW = W - 2 * MX        # content width (944)

# ---------------------------------------------------------------- top strip
f_strip = F(SERIF_BOLD, 12)
d.text((MX, 34), "Vol. I — No. 27", font=f_strip, fill=INK)
draw_tracked_center(W / 2, 34, "COMPILED FROM WIRE REPORTS", f_strip, 2.0)
s = "FRIDAY EDITION"
draw_tracked(W - MX - tracked_width(s, f_strip, 2.0), 34, s, f_strip, 2.0)
rule(MX, W - MX, 56, 1)

# ---------------------------------------------------------------- masthead
name = "THE WORLD IN ONE DAY"
size = 88
while tw(name, F(DISPLAY_BLACK, size)) > CW - 8 and size > 10:
    size -= 2
draw_centered(W / 2, 62, name, F(DISPLAY_BLACK, size))
y = 62 + int(size * 1.12)

f_date2 = F(SERIF_BOLD, 16)
draw_tracked_center(W / 2, y, "FRIDAY, 27 NOVEMBER 2026", f_date2, 3.4)
y += 30
rule(MX, W - MX, y, 3)
rule(MX, W - MX, y + 5, 1)
y += 18

# ---------------------------------------------------------------- lead story
f_kick = F(SERIF_BOLD, 13)
draw_tracked_center(W / 2, y, "EUROPEAN UNION  ·  BRUSSELS", f_kick, 2.4)
y += 22

lead_head = "EU SUMMIT ENDS WITHOUT A UKRAINE DEAL"
f_lead = F(DISPLAY_BLACK, 46)
for line in wrap(lead_head, f_lead, CW):
    draw_centered(W / 2, y, line, f_lead)
    y += 52
y += 2

f_deck = F(SERIF_IT, 16.5)
deck = ("Twelve hours of talks end without the 2028–34 budget "
        "or the €45 billion loan for Kyiv")
for line in wrap(deck, f_deck, CW - 90):
    draw_centered(W / 2, y, line, f_deck)
    y += 23
y += 8

lead_text = (
    "After more than twelve hours of talks, European Union leaders broke up "
    "without agreeing the bloc's 2028–2034 budget or a proposed €45 billion "
    "loan for Ukraine's 2027 needs. Twenty-four of the 27 member states "
    "backed the loan; Czechia, Hungary and Slovakia stayed outside the "
    "consensus. Negotiations resume in December."
)
# Lead body in two columns on the left; Wellington panel on the right.
lead_w = 606
col_gap = 26
col_w = (lead_w - col_gap) / 2
words = lead_text.split()
half = len(words) // 2
# split at a sentence boundary near the middle
split = half
for i in range(half, len(words)):
    if words[i].endswith("."):
        split = i + 1
        break
f_leadbody = F(SERIF, 13)
end1 = body(MX, y, col_w, " ".join(words[:split]), f_leadbody, 18)
end2 = body(MX + col_w + col_gap, y, col_w, " ".join(words[split:]),
            f_leadbody, 18)

wx = MX + lead_w + 30
d.line([wx - 15, y, wx - 15, y + 150], fill=INK, width=1)
endw = panel(wx, y, W - MX - wx, "WELLINGTON",
             "NZ COUNT ENDS IN DEADLOCK",
             "The final election count left New Zealand's ruling coalition "
             "with 65 of 130 seats, one short of a majority. The centrist "
             "Opportunity Party, new to Parliament with seven seats, now "
             "holds the casting voice on the next government.",
             head_size=20, body_size=12)
y = max(end1, end2, endw) + 10
print("lead block ends at y =", y)

# ---------------------------------------------------------------- panels
rule(MX, W - MX, y, 1)
y += 12

colw = (CW - 2 * 26) / 3
xs = [MX, MX + colw + 26, MX + 2 * (colw + 26)]
panels_top = y

col_a = [
    ("KUWAIT CITY", "DRONE KILLS TWO ITALIAN TECHNICIANS",
     "A drone struck an air-defence surveillance facility in Kuwait, "
     "killing two Italian technicians servicing Skyguard radars for "
     "Rheinmetall Italia and wounding two others. Kuwait and Italy blamed "
     "Iran; Tehran denied any role, spoke of a possible 'false flag' and "
     "offered a joint investigation."),
    ("GAZA", "ISRAEL KILLS SENIOR HAMAS FIGURE",
     "Israeli strikes across Gaza on Thursday killed at least ten "
     "Palestinians by hospital officials' count, among them senior Hamas "
     "official Khaled Abu Nada, hit in an apartment strike in Deir "
     "al-Balah — the third senior Hamas figure killed since Tuesday."),
]
col_b = [
    ("KYIV", "RUSSIA SENDS ANOTHER DRONE WAVE",
     "Russia launched a mass overnight drone assault, including "
     "jet-powered Shaheds. Kyiv said air defences downed 110 drones, but "
     "strikes hit power infrastructure in Zaporizhzhia, including a "
     "substation and bridges over the Dnipro. President Zelenskyy warned "
     "a larger winter offensive against the electricity grid is nearing "
     "readiness."),
    ("KINSHASA", "EBOLA PASSES 12,000 CASES IN CONGO",
     "Congo's Ebola outbreak reached 12,021 confirmed infections and "
     "5,904 deaths in health-ministry figures released on Thursday, as "
     "fighting in Ituri forced response teams to pull back from affected "
     "areas."),
]
col_c = [
    ("STRAIT OF HORMUZ", "HORMUZ STAYS SHUT; OIL NEARS $100",
     "Transits through the strait held at about 3 per cent of pre-war "
     "levels, with seventeen tankers struck since 1 November by the JMIC "
     "count. Brent crude rose to about $97.71 a barrel on Friday, heading "
     "for its first weekly gain in four weeks; gold steadied near $3,565."),
    ("JAZAN", "HOUTHI MISSILE HITS JAZAN REFINERY",
     "Houthi forces struck Saudi Aramco's Jazan refinery on Thursday, "
     "killing one Nepali worker and halting some operations; the "
     "coalition said it destroyed the launch platform and fifty Houthi "
     "targets. Around midnight, two ballistic missiles aimed at Riyadh "
     "were intercepted."),
]

ends = []
for x, col in zip(xs, (col_a, col_b, col_c)):
    cy = panels_top
    for j, (dl, hd, tx) in enumerate(col):
        if j:
            cy = separator(x, cy + 4, colw)
        cy = panel(x, cy, colw, dl, hd, tx)
    ends.append(cy)
y = max(ends) + 6
print("panels end at y =", y, "(columns:", ends, ")")

# vertical hairlines between panel columns
for gx in (xs[1] - 13, xs[2] - 13):
    d.line([gx, panels_top + 2, gx, y - 16], fill=FADED, width=1)

# ---------------------------------------------------------------- briefs
rule(MX, W - MX, y, 1)
y += 10
f_brief_head = F(SERIF_BOLD, 15)
draw_tracked_center(W / 2, y, "THE WORLD IN BRIEF", f_brief_head, 3.2)
y += 22

briefs = [
    ("ESTONIA",
     "NATO jets scrambled over possible drone activity near the "
     "country's airspace."),
    ("KYIV",
     "A Ukraine–Russia prisoner exchange is expected before Christmas."),
    ("ANKARA",
     "President Erdogan completed Turkey's ratification of the Mecca "
     "Joint Defence Agreement with Pakistan and Saudi Arabia."),
]
f_brief = F(SERIF, 12.5)
f_place = F(SERIF_BOLD, 12.5)
bend = y
for x, (place, text) in zip(xs, briefs):
    lead_in = place + " — "
    full = lead_in + text
    lines = wrap(full, f_brief, colw)
    cy = y
    # draw first line with the place name in bold
    first = lines[0]
    rest = first[len(place):]
    d.text((x, cy), place, font=f_place, fill=INK)
    d.text((x + tw(place, f_place), cy), rest, font=f_brief, fill=INK)
    cy += 16
    for line in lines[1:]:
        d.text((x, cy), line, font=f_brief, fill=INK)
        cy += 16
    bend = max(bend, cy)
y = bend + 10
print("briefs end at y =", y)

# ---------------------------------------------------------------- folio
rule(MX, W - MX, 966, 1)
f_folio = F(SERIF_BOLD, 11.5)
draw_tracked_center(
    W / 2, 976,
    "THE WORLD IN ONE DAY · FRIDAY, 27 NOVEMBER 2026 · PAGE ONE",
    f_folio, 2.0)

img.save("entry.png", optimize=True)
print("saved entry.png")
