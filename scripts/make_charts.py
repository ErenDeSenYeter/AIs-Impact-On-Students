"""
Builds the five SVG charts used on the project page from the raw dataset.

Run from the project root:
    python3 scripts/make_charts.py

Outputs:
    assets/dataviz/viz_05.svg  number of records by weekly GenAI hours (horizontal bars)
    assets/dataviz/viz_01.svg  burnout risk by weekly GenAI hours (100% stacked columns)
    assets/dataviz/viz_02.svg  skill retention by weekly GenAI hours (line + IQR band)
    assets/dataviz/viz_03.svg  skill retention by use case x weekly hours (heatmap)
    assets/dataviz/viz_04.svg  skill retention by use case x prompt skill (dumbbell)
    data/processed/*.tsv       the aggregated tables behind each chart
"""

import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "ai_student_impact_dataset.csv")
OUT = os.path.join(ROOT, "assets", "dataviz")
PROC = os.path.join(ROOT, "data", "processed")
os.makedirs(PROC, exist_ok=True)

# ---------------------------------------------------------------- style
FONT = "Arial, sans-serif"
INK = "#191919"
INK2 = "#666666"
GRID = "#e3e3e3"
SURFACE = "#fbfbfb"  # page background (style.css)

# burnout: one-hue ordinal ramp (validated: monotone, light end >= 2:1)
BURN = {"Low": "#f09a80", "Medium": "#e2533f", "High": "#9b1c1f"}
# prompt skill: one-hue ordinal ramp (validated)
SKILL = {"Beginner": "#84b9f3", "Intermediate": "#257de0", "Advanced": "#0f4a96"}
BLUE = "#257de0"
BLUE_BAND = "#cce3fd"
# diverging poles for the heatmap (blue = above average, red = below)
DIV_POS, DIV_MID, DIV_NEG = "#1757ac", "#efefef", "#b4282a"

USE_LABEL = {
    "Debugging/Troubleshooting": "Debugging / troubleshooting",
    "Ideation": "Ideation / brainstorming",
    "Summarizing_Reading": "Summarising readings",
    "Copywriting/Drafting": "Copywriting / drafting",
    "Direct_Answer_Generation": "Getting direct answers",
}

BINS = [-0.1, 2, 5, 10, 15, 20, 30, 40]
BIN_LABELS = ["0–2", "2–5", "5–10", "10–15", "15–20", "20–30", "30–40"]


def fmt(n):
    return f"{n:,}".replace(",", "'")  # Swiss thousands separator


def svg_open(w, h, title, desc, extra_css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d" font-family="{FONT}">
<title id="t">{title}</title>
<desc id="d">{desc}</desc>
<style>
  text {{ fill: {INK}; font-size: 17px; }}
  .muted {{ fill: {INK2}; }}
  .small {{ font-size: 15px; }}
  .tiny {{ font-size: 14px; }}
  .bold {{ font-weight: 700; }}
  .grid {{ stroke: {GRID}; stroke-width: 1; }}
  .axis {{ stroke: #bdbdbd; stroke-width: 1; }}
  .mark {{ transition: opacity .15s; }}
{extra_css}
</style>
<rect width="{w}" height="{h}" fill="{SURFACE}"/>
"""


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content + "</svg>\n")


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def lum(c):
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


# ---------------------------------------------------------------- data
df = pd.read_csv(DATA)
df["hours_bin"] = pd.cut(df["Weekly_GenAI_Hours"], BINS, labels=BIN_LABELS)
overall = df["Skill_Retention_Score"].mean()

# ================================================================ VIZ 01
burn = (pd.crosstab(df["hours_bin"], df["Burnout_Risk_Level"])
        [["High", "Medium", "Low"]])
burn_n = burn.sum(axis=1)
assert (burn_n >= 200).all(), f"Group below 200 threshold: {burn_n.to_dict()}"
burn_pct = burn.div(burn_n, axis=0) * 100
burn_pct.round(1).assign(n_students=burn_n).to_csv(
    os.path.join(PROC, "viz_01_burnout_by_hours.tsv"), sep="\t")

W, H = 1000, 600
L, R, T, B = 70, 30, 120, 95
pw, ph = W - L - R, H - T - B
step = pw / len(BIN_LABELS)
bw = step * 0.62
css = """  svg:hover .col { opacity: .4; }
  svg:hover .col:hover { opacity: 1; }"""
s = svg_open(W, H, "Burnout risk by weekly hours of generative AI use",
             "100% stacked columns. Share of students at high burnout risk rises from 9% "
             "at 0-2 hours per week to 90% at 30-40 hours per week.", css)
s += f'<text x="{L}" y="34" class="bold" style="font-size:24px">The more hours with AI, the higher the burnout risk</text>\n'
s += f'<text x="{L}" y="60" class="muted">Share of students by burnout risk level, grouped by weekly hours spent using generative AI</text>\n'
# legend
lx = L
for lvl in ["High", "Medium", "Low"]:
    s += f'<rect x="{lx}" y="78" width="14" height="14" rx="3" fill="{BURN[lvl]}"/>'
    s += f'<text x="{lx + 20}" y="90" class="small">{lvl} risk</text>\n'
    lx += 110
# grid + y labels
for p in range(0, 101, 25):
    y = T + ph - ph * p / 100
    s += f'<line class="grid" x1="{L}" x2="{W - R}" y1="{y}" y2="{y}"/>'
    s += f'<text x="{L - 10}" y="{y + 5}" text-anchor="end" class="muted small">{p}%</text>\n'
# columns, High anchored at the baseline
for i, lab in enumerate(BIN_LABELS):
    x = L + i * step + (step - bw) / 2
    y0 = T + ph
    s += '<g class="col mark">'
    for lvl in ["High", "Medium", "Low"]:
        pct = burn_pct.loc[lab, lvl]
        h = ph * pct / 100
        y = y0 - h
        hh = max(h - 2, 0)  # 2px surface gap between segments
        s += (f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{hh:.1f}" rx="3" fill="{BURN[lvl]}">'
              f'<title>{lab} h/week · {lvl} risk: {pct:.1f}% ({fmt(int(burn.loc[lab, lvl]))} of {fmt(int(burn_n[lab]))} students)</title></rect>')
        y0 = y
    hp = burn_pct.loc[lab, "High"]
    hy = T + ph - ph * hp / 100
    ty = hy + 22 if hp > 8 else hy - 8
    col = "#ffffff" if hp > 8 else INK
    s += f'<text x="{x + bw / 2:.1f}" y="{ty:.1f}" text-anchor="middle" class="bold" style="fill:{col}">{hp:.0f}%</text>'
    s += f'<text x="{x + bw / 2:.1f}" y="{T + ph + 24}" text-anchor="middle">{lab} h</text>'
    s += f'<text x="{x + bw / 2:.1f}" y="{T + ph + 42}" text-anchor="middle" class="muted tiny">n = {fmt(int(burn_n[lab]))}</text>'
    s += '</g>\n'
s += f'<line class="axis" x1="{L}" x2="{W - R}" y1="{T + ph}" y2="{T + ph}"/>\n'
s += f'<text x="{L + pw / 2}" y="{H - 18}" text-anchor="middle" class="muted">Weekly hours using generative AI tools</text>\n'
write("viz_01.svg", s)

# ================================================================ VIZ 02
edges = list(range(0, 42, 2))
df["h2"] = pd.cut(df["Weekly_GenAI_Hours"], [-0.1] + edges[1:])
g = df.groupby("h2", observed=True)["Skill_Retention_Score"]
line = pd.DataFrame({"mean": g.mean(), "q25": g.quantile(.25), "q75": g.quantile(.75), "n": g.size()})
line["mid"] = [e + 1 for e in edges[:-1]]
line.round(2).to_csv(os.path.join(PROC, "viz_02_retention_by_hours.tsv"), sep="\t", index=False)

W, H = 1000, 560
L, R, T, B = 70, 40, 105, 80
pw, ph = W - L - R, H - T - B
ymin, ymax = 40, 100
X = lambda h: L + pw * h / 40
Y = lambda v: T + ph - ph * (v - ymin) / (ymax - ymin)
css = """  .pt circle { transition: r .12s; }
  .pt:hover circle { r: 7px; }
  .pt .hit { fill: transparent; }"""
s = svg_open(W, H, "Skill retention by weekly hours of generative AI use",
             "Line chart. Average skill retention is about 75–77 through the 20–22 hour group, "
             "then falls to 65.1 in the 38–40 hour group.", css)
s += f'<text x="{L}" y="34" class="bold" style="font-size:24px">Retention holds steady, then drops after ~20 hours a week</text>\n'
s += f'<text x="{L}" y="60" class="muted">Average skill retention score (0–100) by weekly hours of generative AI use, 2-hour groups</text>\n'
s += f'<line x1="{L}" x2="{L + 26}" y1="83" y2="83" stroke="{BLUE}" stroke-width="2"/><text x="{L + 34}" y="88" class="small">Average score</text>'
s += f'<rect x="{L + 150}" y="76" width="26" height="14" rx="3" fill="{BLUE_BAND}"/><text x="{L + 184}" y="88" class="small">Middle 50% of students</text>\n'
for v in range(ymin, ymax + 1, 10):
    s += f'<line class="grid" x1="{L}" x2="{W - R}" y1="{Y(v)}" y2="{Y(v)}"/><text x="{L - 10}" y="{Y(v) + 5}" text-anchor="end" class="muted small">{v}</text>\n'
for h in range(0, 41, 5):
    s += f'<text x="{X(h)}" y="{T + ph + 24}" text-anchor="middle" class="small">{h} h</text>'
s += "\n"
band_top = " ".join(f"{X(m):.1f},{Y(v):.1f}" for m, v in zip(line["mid"], line["q75"]))
band_bot = " ".join(f"{X(m):.1f},{Y(v):.1f}" for m, v in zip(line["mid"][::-1], line["q25"][::-1]))
s += f'<polygon points="{band_top} {band_bot}" fill="{BLUE_BAND}" opacity=".85"/>\n'
s += (f'<line x1="{L}" x2="{W - R}" y1="{Y(overall):.1f}" y2="{Y(overall):.1f}" stroke="{INK2}" stroke-dasharray="4 4"/>'
      f'<text x="{W - R}" y="{Y(overall) - 8:.1f}" text-anchor="end" class="muted small">all students: {overall:.1f}</text>\n')
pts = " ".join(f"{X(m):.1f},{Y(v):.1f}" for m, v in zip(line["mid"], line["mean"]))
s += f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="2.5" stroke-linejoin="round"/>\n'
for _, r in line.iterrows():
    lo, hi = int(r["mid"] - 1), int(r["mid"] + 1)
    s += (f'<g class="pt"><rect class="hit" x="{X(lo):.1f}" y="{T}" width="{X(hi) - X(lo):.1f}" height="{ph}"/>'
          f'<circle cx="{X(r["mid"]):.1f}" cy="{Y(r["mean"]):.1f}" r="4.5" fill="{BLUE}" stroke="{SURFACE}" stroke-width="2"/>'
          f'<title>{lo}–{hi} h/week · average retention {r["mean"]:.1f} (middle 50%: {r["q25"]:.0f}–{r["q75"]:.0f}) · {fmt(int(r["n"]))} students</title></g>\n')
# annotations
pk = line.loc[line["mean"].idxmax()]
s += (f'<text x="{X(pk["mid"]):.1f}" y="{Y(pk["mean"]) - 72:.1f}" text-anchor="middle" class="small bold">Highest: {pk["mean"]:.1f}</text>'
      f'<text x="{X(pk["mid"]):.1f}" y="{Y(pk["mean"]) - 56:.1f}" text-anchor="middle" class="small muted">at {int(pk["mid"] - 1)}–{int(pk["mid"] + 1)} h/week</text>'
      f'<line x1="{X(pk["mid"]):.1f}" x2="{X(pk["mid"]):.1f}" y1="{Y(pk["mean"]) - 50:.1f}" y2="{Y(pk["mean"]) - 10:.1f}" stroke="{INK2}"/>\n')
last = line.iloc[-1]
s += (f'<text x="{X(last["mid"]) - 12:.1f}" y="{Y(last["mean"]) + 66:.1f}" text-anchor="end" class="small bold">{last["mean"]:.1f} at {int(last["mid"] - 1)}–40 h</text>'
      f'<text x="{X(last["mid"]) - 12:.1f}" y="{Y(last["mean"]) + 82:.1f}" text-anchor="end" class="small muted">and the spread between students widens</text>'
      f'<line x1="{X(last["mid"]) - 6:.1f}" x2="{X(last["mid"]):.1f}" y1="{Y(last["mean"]) + 54:.1f}" y2="{Y(last["mean"]) + 10:.1f}" stroke="{INK2}"/>\n')
s += f'<line class="axis" x1="{L}" x2="{W - R}" y1="{T + ph}" y2="{T + ph}"/>\n'
s += f'<text x="{L + pw / 2}" y="{H - 16}" text-anchor="middle" class="muted">Weekly hours using generative AI tools</text>\n'
write("viz_02.svg", s)

# ================================================================ VIZ 03
heat = df.pivot_table(index="Primary_Use_Case", columns="hours_bin",
                      values="Skill_Retention_Score", aggfunc="mean", observed=True)
heat_n = df.pivot_table(index="Primary_Use_Case", columns="hours_bin",
                        values="Skill_Retention_Score", aggfunc="count", observed=True)
heat = heat.sort_values("30–40", ascending=False)
heat_n = heat_n.loc[heat.index]
out = heat.round(1).copy()
out.index = [USE_LABEL[i] for i in out.index]
out.to_csv(os.path.join(PROC, "viz_03_retention_usecase_hours.tsv"), sep="\t")

DOM = 15  # +/- points mapped to the full pole colour


def div(v):
    d = max(-DOM, min(DOM, v - overall)) / DOM
    return mix(DIV_MID, DIV_POS, d) if d >= 0 else mix(DIV_MID, DIV_NEG, -d)


W, H = 1000, 505
L, R, T, B = 250, 30, 160, 80
pw = W - L - R
cw = pw / len(BIN_LABELS)
chh = 52
css = """  svg:hover .row { opacity: .35; }
  svg:hover .row:hover { opacity: 1; }
  .cell:hover rect { stroke: #191919; stroke-width: 2; }"""
s = svg_open(W, H, "Skill retention by main AI use case and weekly hours",
             "Heatmap. Students who mainly use AI to get direct answers drop to a retention score of 46 "
             "at 30-40 hours per week; students who use it for debugging stay highest at every level.", css)
s += f'<text x="20" y="34" class="bold" style="font-size:24px">How students use AI matters once usage gets heavy</text>\n'
s += f'<text x="20" y="60" class="muted">Mean retention by use case and weekly hours. Colour shows the difference from the overall mean ({overall:.1f}).</text>\n'
# legend: gradient bar
gx, gy, gw = 20, 80, 260
s += ('<defs><linearGradient id="divg" x1="0" x2="1">'
      f'<stop offset="0" stop-color="{DIV_NEG}"/><stop offset=".5" stop-color="{DIV_MID}"/><stop offset="1" stop-color="{DIV_POS}"/>'
      '</linearGradient></defs>')
s += f'<rect x="{gx}" y="{gy}" width="{gw}" height="12" rx="3" fill="url(#divg)"/>'
s += (f'<text x="{gx}" y="{gy + 28}" class="tiny muted">−{DOM} or less</text>'
      f'<text x="{gx + gw / 2}" y="{gy + 28}" text-anchor="middle" class="tiny muted">average</text>'
      f'<text x="{gx + gw}" y="{gy + 28}" text-anchor="end" class="tiny muted">+{DOM}</text>\n')
for j, lab in enumerate(BIN_LABELS):
    s += f'<text x="{L + j * cw + cw / 2:.1f}" y="{T - 12}" text-anchor="middle" class="small">{lab} h</text>'
s += "\n"
for i, uc in enumerate(heat.index):
    y = T + i * chh
    s += f'<g class="row mark"><text x="{L - 14}" y="{y + chh / 2 + 5}" text-anchor="end">{USE_LABEL[uc]}</text>'
    for j, lab in enumerate(BIN_LABELS):
        v = heat.loc[uc, lab]
        c = div(v)
        tc = "#ffffff" if lum(c) < 0.45 else INK
        x = L + j * cw
        s += (f'<g class="cell"><rect x="{x + 1:.1f}" y="{y + 1}" width="{cw - 2:.1f}" height="{chh - 2}" rx="3" fill="{c}"/>'
              f'<text x="{x + cw / 2:.1f}" y="{y + chh / 2 + 5}" text-anchor="middle" style="fill:{tc}">{v:.0f}</text>'
              f'<title>{USE_LABEL[uc]} · {lab} h/week: average retention {v:.1f} ({v - overall:+.1f} vs average) · {fmt(int(heat_n.loc[uc, lab]))} students</title></g>')
    s += "</g>\n"
yb = T + len(heat) * chh
s += f'<text x="{L + pw / 2}" y="{yb + 34}" text-anchor="middle" class="muted">Weekly hours using generative AI tools</text>\n'
s += f'<text x="20" y="{H - 14}" class="tiny muted">Rows sorted by retention at 30–40 h/week. Each cell averages 206 to 3,060 students.</text>\n'
write("viz_03.svg", s)

# ================================================================ VIZ 04
db = df.pivot_table(index="Primary_Use_Case", columns="Prompt_Engineering_Skill",
                    values="Skill_Retention_Score", aggfunc="mean")[["Beginner", "Intermediate", "Advanced"]]
db_n = df.pivot_table(index="Primary_Use_Case", columns="Prompt_Engineering_Skill",
                      values="Skill_Retention_Score", aggfunc="count")
db["gap"] = db["Advanced"] - db["Beginner"]
db = db.sort_values("gap", ascending=False)
out = db.round(1).copy()
out.index = [USE_LABEL[i] for i in out.index]
out.to_csv(os.path.join(PROC, "viz_04_retention_usecase_skill.tsv"), sep="\t")

W, H = 1000, 475
L, R, T, B = 250, 110, 140, 70
pw = W - L - R
rh = 56
xmin, xmax = 65, 92
X = lambda v: L + pw * (v - xmin) / (xmax - xmin)
css = """  svg:hover .row { opacity: .35; }
  svg:hover .row:hover { opacity: 1; }
  .dot { transition: r .12s; }
  .dot:hover { r: 10px; }"""
s = svg_open(W, H, "Skill retention by main AI use case and prompt-engineering skill",
             "Dumbbell chart. Advanced prompt engineers retain more than beginners in every use case; "
             "the gap is largest for debugging (88 vs 71).", css)
s += f'<text x="20" y="34" class="bold" style="font-size:24px">Skilled users retain more — especially when debugging</text>\n'
s += f'<text x="20" y="60" class="muted">Average skill retention score by main AI use case and self-reported prompt-engineering skill</text>\n'
lx = 20
for lvl in ["Beginner", "Intermediate", "Advanced"]:
    s += f'<circle cx="{lx + 7}" cy="{90}" r="7" fill="{SKILL[lvl]}"/><text x="{lx + 20}" y="95" class="small">{lvl}</text>'
    lx += 130
s += "\n"
for v in range(xmin, xmax + 1, 5):
    s += f'<line class="grid" x1="{X(v)}" x2="{X(v)}" y1="{T - 10}" y2="{T + len(db) * rh}"/><text x="{X(v)}" y="{T - 18}" text-anchor="middle" class="muted small">{v}</text>'
s += f'<text x="{W - R + 50}" y="{T - 18}" text-anchor="middle" class="muted small">gap</text>\n'
for i, uc in enumerate(db.index):
    yc = T + i * rh + rh / 2
    r = db.loc[uc]
    s += f'<g class="row mark"><text x="{L - 14}" y="{yc + 5}" text-anchor="end">{USE_LABEL[uc]}</text>'
    s += f'<line x1="{X(r["Beginner"]):.1f}" x2="{X(r["Advanced"]):.1f}" y1="{yc}" y2="{yc}" stroke="#c9c9c9" stroke-width="2"/>'
    for lvl in ["Beginner", "Intermediate", "Advanced"]:
        s += (f'<circle class="dot" cx="{X(r[lvl]):.1f}" cy="{yc}" r="8" fill="{SKILL[lvl]}" stroke="{SURFACE}" stroke-width="2">'
              f'<title>{USE_LABEL[uc]} · {lvl}: average retention {r[lvl]:.1f} ({fmt(int(db_n.loc[uc, lvl]))} students)</title></circle>')
    s += f'<text x="{W - R + 50}" y="{yc + 5}" text-anchor="middle" class="bold">+{r["gap"]:.1f}</text></g>\n'
    if i == 0:  # selective direct labels on the top row only
        for lvl in ["Beginner", "Advanced"]:
            s += f'<text x="{X(r[lvl]):.1f}" y="{yc - 16}" text-anchor="middle" class="small">{r[lvl]:.0f}</text>'
s += f'<text x="{L + pw / 2}" y="{T + len(db) * rh + 34}" text-anchor="middle" class="muted">Skill retention score (axis starts at {xmin})</text>\n'
write("viz_04.svg", s)

# ================================================================ VIZ 05
W, H = 600, 486
L, R, T = 115, 433, 116
row_height = 43
axis_max = 25
axis_y = T + len(burn_n) * row_height
total = int(burn_n.sum())
share = burn_n / total * 100
css = """  svg:has(.usage-row:hover) .usage-row:not(:hover),
  svg:has(.usage-row:focus-visible) .usage-row:not(:focus-visible) { opacity: .4; }
  .usage-row:focus-visible .usage-bar { stroke: #191919; stroke-width: 2; }"""
s = svg_open(W, H, "Weekly AI use among students",
             "Horizontal bars show each band's percentage of all 50,000 records. "
             "The first three bands are highlighted and exact counts appear on the right.", css)
s += '<text x="18" y="35" class="bold" style="font-size:25px">Weekly AI use among students</text>\n'
s += f'<text x="18" y="64" class="muted" style="font-size:17px">Share by hours per week · {fmt(total)} records</text>\n'
s += '<text x="18" y="99" class="small bold">Hours/week</text>\n'
s += '<text x="577" y="99" class="small bold" text-anchor="end">Records</text>\n'
for tick in range(0, axis_max + 1, 5):
    x = L + (R - L) * tick / axis_max
    s += f'<line class="{"axis" if tick == 0 else "grid"}" x1="{x}" x2="{x}" y1="{T}" y2="{axis_y}"/>'
    s += f'<text x="{x}" y="{axis_y + 23}" text-anchor="middle" class="small muted">{tick}%</text>\n'
for i, (band, count) in enumerate(burn_n.items()):
    y = T + i * row_height + 8
    pct = share.loc[band]
    width = (R - L) * pct / axis_max
    fill = "#225c9f" if i < 3 else "#8b98a7"
    label = f"{band} hours/week · {pct:.1f}% of all records ({fmt(count)} records)"
    s += f'<g class="usage-row mark" tabindex="0" aria-label="{label}"><title>{label}</title>'
    s += f'<rect x="10" y="{y - 8}" width="580" height="{row_height}" fill="transparent"/>'
    s += f'<text x="18" y="{y + 19}" style="font-size:17px">{band}</text>'
    s += f'<rect x="{L}" y="{y}" width="{width:.1f}" height="26" rx="2" fill="{fill}" class="usage-bar"/>'
    s += f'<text x="{L + width + 8:.1f}" y="{y + 19}" class="bold">{pct:.1f}%</text>'
    s += f'<text x="577" y="{y + 19}" text-anchor="end" class="muted">{fmt(count)}</text></g>\n'
s += f'<text x="{(L + R) / 2}" y="{axis_y + 50}" text-anchor="middle" class="muted">Share of all dataset records</text>\n'
write("viz_05.svg", s)

print("charts written; overall mean retention", round(overall, 2))
print(burn_pct.round(1))
print(db.round(1))
