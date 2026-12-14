#!/usr/bin/env python3
"""Generate the duct parts list from the model: an index page plus sub-pages.

Run membership comes from the object names — stem plus ordinal — never from
geometry, so this needs no junction resolution. Round vs rectangular comes from
the catalogue id rather than from guessing at near-square sections.

Usage: partslist.py [Home.xml] [index.md]   (defaults are relative to this file)
The sub-pages land in `parts/` beside the index.

Requires `defusedxml` (the only third-party dependency):
    python3 -m pip install defusedxml
or use the Eldr virtualenv, which already has it:
    components/eldr/.venv/bin/python hoards/refrhus/tools/partslist.py
"""
import math
import os
import re
import sys
from collections import defaultdict

try:
    import defusedxml.ElementTree as DET
except ImportError:
    sys.exit("partslist.py needs defusedxml: python3 -m pip install defusedxml")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "sh3d-internals", "Home.xml")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "ducting-parts-list.md")
SUB = "parts"  # sub-page directory, beside the index

PAGES = {}


def page(name):
    """Start an output page; `w` writes to it from here on."""
    global w
    PAGES[name] = []
    w = PAGES[name].append


INDEX = os.path.basename(OUT)  # what the sub-pages link back to


def IN(cm):
    """Sweet Home 3D stores every length in centimetres; this house thinks in inches."""
    return cm / 2.54

DEFAULT_MATERIAL = {"round": "dwspiral", "rect": "rect"}

root = DET.parse(HOME).getroot()
levels = {l.get("id"): l.get("name") for l in root.findall("level")}


def axis_of(f):
    """Which world axis the piece's longest in-plan dimension runs along."""
    w = IN(float(f.get("widthInPlan") or f.get("width")))
    dp = IN(float(f.get("depthInPlan") or f.get("depth")))
    h = IN(float(f.get("heightInPlan") or f.get("height")))
    ang = float(f.get("angle") or 0)
    cs, sn = abs(math.cos(ang)), abs(math.sin(ang))
    ex, ey = w * cs + dp * sn, w * sn + dp * cs
    return max((("x", ex), ("y", ey), ("z", h)), key=lambda t: t[1])[0]


def centre_line(f):
    """The two ends of a cylinder's centre-line, in inches, as (x, y, z)."""
    def g(k):
        return IN(float(f.get(k) or 0))
    length = g("height")
    a, p, r = (float(f.get(k) or 0) for k in ("angle", "pitch", "roll"))
    # An upright cylinder's axis is +z; pitch tips it along the piece's own y and
    # roll along its x. The minus sign is empirical: it is the convention under
    # which the one sloped leg in this model meets its neighbour (4in apart
    # rather than 23in).
    ux, uy, uz = -math.sin(r), -math.sin(p), math.cos(p) * math.cos(r)
    d = (ux * math.cos(a) - uy * math.sin(a), ux * math.sin(a) + uy * math.cos(a), uz)
    c = (g("x"), g("y"), g("elevation") + (g("heightInPlan") or length) / 2)
    return [tuple(c[i] + s * d[i] * length / 2 for i in range(3)) for s in (-1, 1)]


ducts, regs = [], []
for f in root.iter("pieceOfFurniture"):
    nm = f.get("name") or ""
    low = nm.lower()
    is_reg = low.startswith("register:")
    if not is_reg and "duct" not in low:
        continue
    full = nm.split(":", 1)[-1].strip()
    m = re.search(r"\[(\w+)\]", full)
    tag = m.group(1) if m else None
    bare = re.sub(r"\s*\[\w+\]\s*", " ", full).strip()
    # RAW dimensions, not the in-plan box. The in-plan values are an axis-aligned
    # envelope — correct for adjacency, but for anything tilted off a right angle
    # they overstate the section (a 12in cylinder rolled 15deg reports 15in wide).
    # width/depth/height are the true part sizes whatever the rotation.
    dims = sorted((IN(float(f.get("width"))),
                   IN(float(f.get("depth"))),
                   IN(float(f.get("height")))))
    shape = "round" if "Cylinder" in (f.get("catalogId") or "") else "rect"
    lvl = levels.get(f.get("level"), "?")
    # Only an explicit FUTURE prefix counts. The `description` field carries
    # "Future possibility" on plenums and trunks that are plainly core scope,
    # and a lowercase "future" appears mid-name in runs that serve a future
    # space alongside a live one.
    future = bare.startswith("FUTURE")
    if is_reg:
        regs.append(dict(name=bare, level=lvl, face=(dims[1], dims[2]),
                         style="circular" if tag == "circular" else "louvred",
                         side="return" if "return" in bare.lower() else "supply",
                         future=future))
    else:
        # Longest dimension is the run direction; the other two are the section.
        ducts.append(dict(name=bare, stem=re.sub(r"\s+\d+$", "", bare), level=lvl,
                          shape=shape, length=dims[2], section=(dims[0], dims[1]),
                          material=tag or DEFAULT_MATERIAL[shape],
                          axis=axis_of(f), future=future, tagged=bool(tag),
                          ends=centre_line(f) if shape == "round" else None,
                          # A cylinder stands upright until pitched or rolled over.
                          tilt=math.degrees(abs(float(f.get("pitch") or f.get("roll") or 0))) % 180,
                          ordinal=int(re.search(r"(\d+)$", bare).group(1))
                          if re.search(r"(\d+)$", bare) else 1))

# Names carry run membership AND segment order, so a collision is not cosmetic:
# two segments sharing an ordinal sort arbitrarily against each other, and the
# bend count silently loses a direction change. Fail rather than emit a
# plausible wrong number.
dupes = defaultdict(list)
for d in ducts + regs:
    dupes[d["name"]].append(d["level"])
dupes = {n: lv for n, lv in dupes.items() if len(lv) > 1}
if dupes:
    for name, lv in sorted(dupes.items()):
        print(f"  duplicate name: {name!r} on {', '.join(lv)}", file=sys.stderr)
    sys.exit(f"{len(dupes)} duplicate object name(s) — renumber before generating.")

runs = defaultdict(list)
for d in ducts:
    runs[d["stem"]].append(d)

rows = []
for stem, members in runs.items():
    members.sort(key=lambda d: d["ordinal"])
    total = sum(m["length"] for m in members)
    bends = sum(1 for a, b in zip(members, members[1:]) if a["axis"] != b["axis"])
    secs, mats, lvls = [], [], []
    for m in members:
        s = (f'{m["section"][1]:.0f}″ round' if m["shape"] == "round"
             else f'{m["section"][0]:.0f}x{m["section"][1]:.0f}')
        if s not in secs:
            secs.append(s)
        if m["material"] not in mats:
            mats.append(m["material"])
        if m["level"] not in lvls:
            lvls.append(m["level"])
    rows.append(dict(stem=stem, n=len(members), total=total, bends=bends,
                     secs=secs, mats=mats, lvls=lvls,
                     side="return" if "return" in stem.lower() else "supply",
                     future=all(m["future"] for m in members)))

# Linear feet by section + material, future excluded from the buy.
tally = defaultdict(float)
for d in ducts:
    if d["future"]:
        continue
    s = (f'{d["section"][1]:.0f}″ round' if d["shape"] == "round"
         else f'{d["section"][0]:.0f}x{d["section"][1]:.0f}')
    tally[(s, d["material"])] += d["length"]

page(f"{SUB}/duct-runs.md")
w("# Duct runs")
w("")
w("One row per run, then the straight duct those runs add up to. Part of "
  f"[the parts list](../{INDEX}); generated from the model.")
w("")
w("Lengths are centre-line and **do not deduct for fittings**, so they run long at every "
  "junction. Bend counts are inferred from segment-to-segment direction changes rather "
  "than drawn. Runs marked *future* are drawn but out of scope, and are excluded from "
  "the material totals.")
w("")

for side in ("supply", "return"):
    w(f"## {side.title()} runs")
    w("")
    w("| Run | Levels | Segs | Section | Material | Length | Bends |")
    w("|---|---|:-:|:-:|:-:|---:|:-:|")
    for r in sorted(rows, key=lambda r: (r["future"], r["stem"])):
        if r["side"] != side:
            continue
        fut = " *(future)*" if r["future"] else ""
        w(f'| {r["stem"]}{fut} | {", ".join(r["lvls"])} | {r["n"]} | '
          f'{" / ".join(r["secs"])} | {" / ".join(r["mats"])} | '
          f'{r["total"] / 12:.1f} ft | {r["bends"]} |')
    w("")

w("## Materials summary")
w("")
w("Future runs excluded. Round sizes are **airway** — confirm whether a supplier quotes "
  "inner or outer diameter on double-wall before ordering, because getting it backwards "
  "costs two inches of diameter on every round run at once.")
w("")
w("**An `oval` section is the box it must fit inside, not its airway.** A flat oval "
  "turns each corner into a semicircular end, so a run listed 14x18 carries about "
  "210 in² against the 252 the two numbers multiply to — roughly 20% less on every "
  "oval run here. The box is what is printed because the box is what has to clear the "
  "framing; size the airflow off the airway.")
w("")
w("| Section | Material | Linear feet |")
w("|---|---|---:|")
for (s, mat), ln in sorted(tally.items(), key=lambda kv: -kv[1]):
    w(f"| {s} | {mat} | {ln / 12:.1f} |")
w(f'| **Total** | | **{sum(tally.values()) / 12:.1f}** |')
w("")

page(f"{SUB}/registers.md")
w("# Registers and grilles")
w("")
w("Every register and grille face drawn in the model. Part of "
  f"[the parts list](../{INDEX}); sizes are argued in "
  "[the register schedule](../ducting-register-schedule.md).")
w("")
w("| Register | Level | Face | Style |")
w("|---|---|:-:|:-:|")
for r in sorted(regs, key=lambda r: (r["future"], r["side"], r["name"])):
    fut = " *(future)*" if r["future"] else ""
    w(f'| {r["name"]}{fut} | {r["level"]} | {r["face"][0]:.0f}x{r["face"][1]:.0f} | {r["style"]} |')
w("")

page(f"{SUB}/round-duct-suppliers.md")
w("# Where the round duct comes from")
w("")
w("**Only the supply legs need it.** [The materials summary](duct-runs.md#materials-summary) "
  "prints every round run as "
  "`dwspiral` because that is the model's default for a cylinder, but the round return "
  "run carries room-temperature air and can be plain single-wall spiral — a separate, "
  "earlier purchase. [The leg-by-leg table](round-duct-legs.md) marks which is which.")
w("")
w("Double-wall spiral is fabricator-made rather than a stocked wholesale item, and "
  "two shops within reach of the house make it. Both confirmed from their own "
  "published pages; neither has been quoted.")
w("")
w("| | Location | Round capability |")
w("|---|---|---|")
w("| **[Universal Fabricating & Supply](https://www.ductfabricating.com/)** | "
  "[25 Just Rd, Fairfield NJ](https://www.google.com/maps/search/?api=1&query="
  "25+Just+Rd%2C+Fairfield%2C+NJ+07004) — roughly 8 miles | "
  "Single and double-wall spiral **3″–54″**, custom lengths to 20 ft |")
w("| **[Airside Sheet Metal](https://www.airsidesheetmetal.com/)** | "
  "[246 Brighton Rd, Andover NJ](https://www.google.com/maps/search/?api=1&query="
  "246+Brighton+Rd%2C+Andover%2C+NJ+07821) — roughly 30 miles | "
  "**4″–60″**, stocked 4″–26″, 60,000 ft² shop |")
w("")
w("Fairfield is the near one and covers every size on this job. Andover is the "
  "larger shop and the one more likely to have odd sizes on the floor.")
w("")
w("**The question to settle on the first call is inner versus outer diameter.** "
  "Every round size in this package is *airway*, and on double-wall the insulation sits "
  "inside the shell — so a supplier quoting outer diameter delivers roughly two "
  "inches less airway than the schedule assumes, on every round run at once.")
w("")
n_dia = len({s for (s, mat) in tally if "round" in s})
w("Two smaller things worth raising at the same time: this job totals under 100 ft "
  f"of round across {n_dia} diameters, which is a small order for a commercial shop and "
  "may run into a minimum" + ("." if not any(s == "9″ round" for (s, mat) in tally) else
  "; and **9″ is the least common size** here, so "
  "it is the one most likely to be a special run rather than something on the rack."))
w("")
# --- Double-wall spiral, one row per drawn leg ------------------------------
# The shop makes each piece to order, so the unit it needs is the leg — not the
# run, and not the linear-foot total above.
def up(d):
    """Order length in whole inches, rounded up — a long piece trims, a short one does not."""
    return math.ceil(d["length"] - 1e-6)


def ft_in(inches):
    return f"{inches // 12}′ {inches % 12}″"


def lie(d):
    if d["tilt"] < 1 or d["tilt"] > 179:
        return "vertical"
    return "horizontal" if abs(d["tilt"] - 90) < 1 else "sloped"


spiral = sorted((d for d in ducts if d["material"] == "dwspiral"),
                key=lambda d: (-round(d["section"][1]), d["future"], d["stem"], d["ordinal"]))
future_spiral = [d for d in spiral if d["future"]]
odd =[d for d in spiral if abs(d["section"][1] - round(d["section"][1])) > 0.05]

page(f"{SUB}/round-duct-legs.md")
w("# Round duct, leg by leg")
w("")
w("**Working plan as of December 2026: every round leg is being ordered as plain "
  "single-wall spiral**, because the double-wall order would run to multiple weeks. "
  "The `dwspiral` labels in this parts list are the design intent and are deliberately left "
  "as they are while sizes are still moving. One consequence comes with that plan: a "
  "plain supply run through the basement carries roughly 55°F air in cooling and "
  "[will sweat unless it is wrapped](../ducting-handover-plan.md#when-insulation-is-required), "
  "so external wrap on the supply legs is part of the same decision. The return legs "
  "need nothing.")
w("")
w("One row per drawn piece, because the shop makes each one to order. **Diameter is "
  "airway** — the inside of the inner wall — and every length is the drawn centre-line "
  "length **rounded up to the whole inch**, which still runs through the elbows at "
  "each end. Have whoever supplies the fittings take off their allowance before these "
  "become cut lengths; ordered as printed, each piece arrives long and is trimmed on site.")
w("")
w("**This is two orders, not one.** Supply legs need double-wall against condensation "
  "and are the custom order. Return legs carry room-temperature air and never sweat, so "
  "those marked *(can be uninsulated)* can be plain single-wall spiral, bought "
  "separately and sooner. Legs marked *(could defer install)* belong to a *FUTURE* run "
  "for a space not yet built; they are listed so they can be made in the same custom "
  "order and hung later. *Leg* is the segment's number within its run, as in the "
  "object's name in the model.")
w("")
w("| Dia. | Run | Leg | Side | Lie | Length |")
w("|:-:|---|:-:|:-:|:-:|---:|")


def is_return(d):
    return "return" in d["stem"].lower()


def pieces(n):
    return f'{n} piece{"s" if n != 1 else ""}'


for dia in sorted({round(d["section"][1]) for d in spiral}, reverse=True):
    group = [d for d in spiral if round(d["section"][1]) == dia]
    for d in group:
        mark = " \\*" if d in odd else ""
        notes = (["(can be uninsulated)"] if is_return(d) else []) + \
                (["(could defer install)"] if d["future"] else [])
        w(f'| {dia}″{mark} | {" ".join([d["stem"]] + notes)} | {d["ordinal"]} | '
          f'{"return" if is_return(d) else "supply"} | {lie(d)} | {ft_in(up(d))} |')
    w(f'| **{dia}″** | **{pieces(len(group))}** | | | | '
      f'**{ft_in(sum(up(d) for d in group))}** |')
w("")


def feet(legs):
    return ft_in(sum(up(d) for d in legs))


plain = [d for d in spiral if is_return(d)]
dwall = [d for d in spiral if not is_return(d)]
longest = max(spiral, key=up)
summary = f'{pieces(len(spiral))}, {feet(spiral)} in all.'
if plain:
    summary += (f' {pieces(len(plain)).capitalize()} ({feet(plain)}) are return legs that '
                f'can be plain spiral, leaving {pieces(len(dwall))} ({feet(dwall)}) of '
                "double-wall.")
if future_spiral:
    summary += (f' {pieces(len(future_spiral)).capitalize()} ({feet(future_spiral)}) are '
                "future legs, which [the materials summary](duct-runs.md#materials-summary) "
                "and [the cost figures](cost.md) leave out. Rounding up and those future "
                "legs are why the subtotals here run a little higher than the summary's.")
w(summary + f' The longest piece is {ft_in(up(longest))}, so nothing approaches a '
  "20 ft fabrication limit or needs a field joint mid-leg.")
w("")
for d in odd:
    w(f'\\* **{d["stem"]} {d["ordinal"]} is drawn at {d["section"][1]:.2f}″, not a '
      f'nominal size.** Confirm what it is before it goes on an order — a diameter '
      "like that usually means the object traces a duct already in the house rather "
      "than one to be made.")
    w("")

# --- Round-to-round joints ---------------------------------------------------
# Elbows are made to an angle, so the angle is part of the order. Only joints
# between consecutive round legs of one run are derivable from names alone.
def joint(a, b):
    """Turn in degrees at the nearest pair of ends: 0 is straight on."""
    _, i, j = min((math.dist(a["ends"][i], b["ends"][j]), i, j)
                  for i in (0, 1) for j in (0, 1))
    u = [a["ends"][i][k] - a["ends"][1 - i][k] for k in range(3)]
    v = [b["ends"][1 - j][k] - b["ends"][j][k] for k in range(3)]
    cos = sum(x * y for x, y in zip(u, v)) / (math.hypot(*u) * math.hypot(*v))
    return math.degrees(math.acos(max(-1.0, min(1.0, cos))))


joints = []
for stem in sorted({d["stem"] for d in spiral}, key=lambda s: (s.startswith("FUTURE"), s)):
    legs = sorted((d for d in spiral if d["stem"] == stem), key=lambda d: d["ordinal"])
    joints += [(a, b, joint(a, b)) for a, b in zip(legs, legs[1:])
               if b["ordinal"] == a["ordinal"] + 1]

page(f"{SUB}/round-duct-joints.md")
w("# Round duct, joint by joint")
w("")
w("Goes with [the leg-by-leg table](round-duct-legs.md), whose pieces these joints connect.")
w("")
w("Where two round legs of the same run meet, and the angle the duct turns through "
  "there as drawn — **0° is straight on, 90° a square elbow**. These are the model's "
  "angles, not the house's: an elbow made to a fixed angle has to match what is "
  "actually between the two legs on site, so **measure each one before it is "
  "ordered**, the ones that are not square first.")
w("")
w("| Run | Joint | Dia. | From | To | Turn |")
w("|---|:-:|:-:|:-:|:-:|---:|")
for a, b, turn in joints:
    da, db = round(a["section"][1]), round(b["section"][1])
    dia = f"{da}″" if da == db else f"{da}″ → {db}″"
    w(f'| {a["stem"]} | {a["ordinal"]} → {b["ordinal"]} | {dia} | {lie(a)} | {lie(b)} | '
      f'{turn:.0f}° |')
w("")
square = sum(1 for *_, t in joints if abs(t - 90) < 1)
w(f"{len(joints)} joints: {square} square, {len(joints) - square} not. **This is not "
  "the whole elbow count.** It leaves out every place a round leg meets a rectangular "
  "one, a register boot, a trunk or the plenum, and every take-off where one run "
  "leaves another — none of which the model draws.")
w("")

live_regs = [r for r in regs if not r["future"]]
branches = [r for r in rows if "branch" in r["stem"].lower() and not r["future"]]

# --- Cost, planning grade -------------------------------------------------
# Installed $/ft bands. Broad on purpose: fabrication, access and region move
# these more than size does, and a single figure would imply precision we do
# not have. Round is double-wall insulated spiral at 5-9in; rect is shop-
# fabricated galvanised, with the large trunk sections sitting at the top.
BANDS = {"round": (12, 30), "rect": (10, 25)}
round_ft = sum(d["length"] for d in ducts if d["shape"] == "round" and not d["future"]) / 12
rect_ft = sum(d["length"] for d in ducts if d["shape"] != "round" and not d["future"]) / 12
n_sup = sum(1 for r in live_regs if r["side"] == "supply")
n_ret = sum(1 for r in live_regs if r["side"] == "return")

duct_rows = [
    ("Round duct, double-wall spiral", f"{round_ft:.0f} ft",
     round_ft * BANDS["round"][0], round_ft * BANDS["round"][1]),
    ("Rectangular and oval, fabricated", f"{rect_ft:.0f} ft",
     rect_ft * BANDS["rect"][0], rect_ft * BANDS["rect"][1]),
]
trim_rows = [
    ("Supply registers", f"{n_sup}", n_sup * 15, n_sup * 60),
    ("Return grilles", f"{n_ret}", n_ret * 25, n_ret * 100),
    ("Balancing dampers", f"{len(branches)}", len(branches) * 25, len(branches) * 60),
]
cost = duct_rows + trim_rows
# Fittings scale with the DUCT line only. Registers, grilles and dampers are
# counted items with no fittings of their own, so folding them into the base
# would inflate the allowance by whatever the trim happens to cost.
duct_lo = sum(c[2] for c in duct_rows)
duct_hi = sum(c[3] for c in duct_rows)
lo = sum(c[2] for c in cost)
hi = sum(c[3] for c in cost)

page(f"{SUB}/cost.md")
w("# Cost — planning grade only")
w("")
w("**Every figure here is a band, and the bands are wide on purpose.** Fabrication, "
  "access and region move installed duct pricing more than size does, so a single "
  "number would imply a precision this does not have. Use it to compare options "
  "against each other, not to budget.")
w("")
w("| Item | Quantity | Low | High |")
w("|---|---:|---:|---:|")
for label, qty, a, b in cost:
    w(f"| {label} | {qty} | ${a:,.0f} | ${b:,.0f} |")
w(f"| Duct only | | ${duct_lo:,.0f} | ${duct_hi:,.0f} |")
w(f"| **Subtotal — duct, trim and dampers** | | **${lo:,.0f}** | **${hi:,.0f}** |")
w("")
w("**All figures are pre-incentive.** No rebate, tax credit or utility programme is "
  "netted off anywhere in this document. Incentives change by year, by model and by "
  "jurisdiction, and a quote that quietly assumes one is a quote that cannot be "
  "compared against another.")
w("")
w("**Fittings are missing from that subtotal and they are not a rounding error.** "
  "Elbows, tees, takeoffs, boots and transitions commonly run **30–50% of a duct "
  "job's material cost**, and none of them are modelled here — so treat the straight-"
  "duct figure as roughly two thirds of the real material story.")
w("")
w("## Labour is already inside those bands")
w("")
w("The $/ft figures above are *installed*, not material-only, so labour is not a line "
  "to add — it is most of what the band's width represents. For sanity-checking a "
  "quote that separates them: duct labour alone runs roughly **$5–15 per linear foot**, "
  "and HVAC labour is **$75–150 per hour per technician**.")
w("")
w("Published estimates of labour's *share* of a duct job disagree sharply — one puts it "
  "near 22% of a whole-house replacement, another at 60%. **That spread is a signal, "
  "not noise:** it is the difference between duct run through open basement joists and "
  "duct fished through finished walls. This house is both, which is why the "
  "bands here are wide and why a walkthrough quote will beat any figure on this page.")
w("")
w("## Ducted extras, priced separately")
w("")
w("| Option | Installed | Note |")
w("|---|---|---|")
w("| Media air cleaner | **$400–1,000** | A deep pleated filter in the return. The "
  "default choice, and the one with no downside beyond filter changes |")
w("| UV treatment | **$400–800**, up to $3,500 | Coil-sterilising lamps at the low end; "
  "in-duct air treatment at the high end. Effectiveness claims vary far more than price does |")
w("| Whole-house humidifier | **$400–1,200**, up to $2,500 | Bypass or steam. Steam "
  "costs more and holds a setpoint |")
w("")
w("**A media cleaner has a real interaction with this design and the others do not.** "
  "A deep filter adds static pressure to the return side, and the return side is "
  "already this system's constraint — see [the scheme](../ducting-scheme.md). Size the "
  "filter cabinet generously and account for its pressure drop in the same breath as "
  "the return trunk, rather than adding it afterwards. **The others are additions to "
  "the system; filtration is a change to it.**")
w("")
w("## Equipment, and why the number to quote is 4 tons")
w("")
w("Manual S on the current model recommends **3.5 tons** — 40,331 BTU/hr is 3.4 "
  "tons of load. The figure worth quoting against is **4.0**, and the reason is "
  "the state of the model rather than a preference for headroom.")
w("")
w("The load calculation runs against geometry that is knowingly incomplete, and **every "
  "gap in it points the same way**:")
w("")
w("- **No grade line.** Basement walls are classed below-grade over their whole height. "
  "Taking the professionals' measured U-value alone moves the load to roughly "
  "45,600 BTU/hr — 3.8 tons.")
w("- **The second-floor roof is not drawn.** Ceiling area is modelled at 984 ft² against "
  "a professional report's 1,547 — a third of that surface is missing, and it is the "
  "hot side of the house.")
w("- **Corrections to the model have tended to raise the load, not lower it**, and "
  "every gap still open points the same way. Today's figure reads as a floor rather "
  "than a midpoint.")
w("")
w("**The sizing verdict is one to hold loosely.** 3.5 tons "
  "is what today's model says; 3.8 is what one known-missing input alone would make it; "
  "and the remaining gaps have not been priced at all. Rounding to the next tier is the "
  "cheap direction to be wrong in — an oversized heat pump with inverter turndown "
  "short-cycles far less than a single-stage unit would, while an undersized one has no "
  "remedy short of replacement.")
w("")
w("**That is a load figure, not an equipment selection.** Manual S finishes only "
  "once a specific matched indoor/outdoor pair is picked and its published "
  "capacities — minimum and maximum, at this climate's design temperatures — are "
  "checked against the loads above. Nominal tonnage is shorthand for a capacity "
  "curve, and two units of the same nominal size need not deliver the same thing "
  "at 14°F. The candidate on file below is a candidate.")
w("")
w("| | Installed, pre-incentive |")
w("|---|---:|")
w("| 3.5-ton cold-climate heat pump, this class | $5,000–9,000 |")
w("| **4.0-ton — the tier to quote** | **$5,500–10,500** |")
w("")
w("The Bosch IDS Ultra is the candidate on file. Treat both rows as placeholders until "
  "a dealer quotes the specific model: published pricing for this equipment comes "
  "largely from aggregator sites rather than distributors.")
w("")

# Fittings add both parts and the labour to hang them; 25-40% on the installed
# duct line is the working allowance, not the 30-50%-of-material figure.
fit_lo, fit_hi = duct_lo * 0.25, duct_hi * 0.40
eq_lo, eq_hi = 5500, 10500
ex_lo, ex_hi = 1200, 3000
tot_lo = lo + fit_lo + eq_lo + ex_lo
tot_hi = hi + fit_hi + eq_hi + ex_hi

w("## Whole-job estimate")
w("")
w("| | Low | High |")
w("|---|---:|---:|")
w(f"| Ductwork, straight runs | ${duct_lo:,.0f} | ${duct_hi:,.0f} |")
w(f"| Fittings allowance (25–40% of duct) | ${fit_lo:,.0f} | ${fit_hi:,.0f} |")
w(f"| Registers, grilles, dampers | ${lo - duct_lo:,.0f} | ${hi - duct_hi:,.0f} |")
w(f"| Equipment, 4-ton | ${eq_lo:,.0f} | ${eq_hi:,.0f} |")
w(f"| Filtration, UV, humidity | ${ex_lo:,.0f} | ${ex_hi:,.0f} |")
w(f"| **Total, pre-incentive** | **${tot_lo:,.0f}** | **${tot_hi:,.0f}** |")
w("")
w(f"**Centre of mass is around ${(tot_lo + tot_hi) / 2:,.0f}**, and the upper band is "
  "what you get if every constrained thing turns out to be the hard version — duct "
  "fished through finished walls rather than run through open joists, the kitchen "
  "cabinetry modified rather than worked around, the high-end UV rather than coil "
  "lamps. A realistic landing spot sits below the top of the range rather than at it.")
w("")
w("**Pre-incentive throughout.** Nothing here is netted against a rebate, credit or "
  "utility programme, so it can be compared against a quote line for line — and "
  "whatever incentives apply come off afterwards rather than being baked into a number "
  "nobody can reconcile.")
w("")
w("One caveat on the whole table: **the fittings allowance is the weakest number "
  "in it.** It is a percentage standing in for a count not yet made, on the one "
  "quantity this model explicitly cannot derive. It is also, not coincidentally, the "
  "same count that settles the one-unit-versus-two question — so asking for it buys an "
  "answer twice.")
w("")
w("### What this is for: one air handler or two")
w("")
w("The number that matters is not the total, it is **the delta between one unit and "
  "two**. The proposal is a second ducted handler in the **north knee-wall attic**, "
  "reached through the wall at the top of the stairs — so it is attic equipment, in a "
  "space our own model puts near 133°F on a summer design day. It is argued with on its "
  "merits in [`ducting-scheme.md`](../ducting-scheme.md).")
w("")
w("On cost alone, the delta is a second indoor unit, a second filter, a second "
  "condensate path — over a finished ceiling — a second service point reached through a "
  "knee-wall hatch, and a second maintenance schedule for as long as the house stands. "
  "Against a riser that **has to be built anyway** for the main floor.")
w("")
w("**But cost is not what decides it, and neither is static pressure alone.** A north "
  "knee-wall unit does not reach the south side of those rooms, and the suggested "
  "remedy — a duct channel along the office wall — is itself a chase. Ask which "
  "registers the second unit can reach *before* asking whether one unit runs "
  "out of static pressure. The fitting counts settle the second question; only a site "
  "visit settles the first.")
w("")
page("index")
w("# Duct parts list")
w("")
w("**Generated from the model.** Every figure in these pages is read from the drawn objects — "
  "run membership from the object names, lengths and sections from the geometry, "
  "register faces from the frame objects. Regenerate it rather than editing it.")
w("")
w("**Fittings are not in this list.** No elbows, tees, takeoffs, boots, transitions or "
  "hangers are modelled, and the bend counts are inferred from segment-to-segment "
  "direction changes rather than drawn. A parts list that silently omitted fittings would "
  "read as complete when it is not — **treat this as the straight-duct schedule and the "
  "fitting count as the contractor's to supply.** That is work they are better placed to "
  "do anyway, and asking for it is how the effective-length question gets answered.")
w("")

w("## The pages")
w("")
w("| Page | What it holds | Headline |")
w("|---|---|---|")
w(f"| [Duct runs]({SUB}/duct-runs.md) | Every supply and return run, and the straight duct "
  f"they add up to by section | {len(rows)} runs, {sum(tally.values()) / 12:.0f} ft |")
w(f"| [Round duct, leg by leg]({SUB}/round-duct-legs.md) | One row per round piece, for "
  f"ordering | {pieces(len(spiral))}, {feet(spiral)} |")
w(f"| [Round duct, joint by joint]({SUB}/round-duct-joints.md) | The angle at each "
  f"round-to-round elbow | {len(joints)} joints, {len(joints) - square} not square |")
w(f"| [Where the round duct comes from]({SUB}/round-duct-suppliers.md) | The two local "
  "spiral fabricators, and what to ask them | 2 shops |")
w(f"| [Registers and grilles]({SUB}/registers.md) | Every face drawn, by level "
  f"| {len(live_regs)} in scope |")
w(f"| [Cost]({SUB}/cost.md) | Planning-grade bands, equipment tier, whole-job estimate "
  f"| ${tot_lo:,.0f}–${tot_hi:,.0f} |")
w("")
w("## Counts")
w("")
w("| Item | Count |")
w("|---|---:|")
w(f'| Supply registers | {sum(1 for r in live_regs if r["side"] == "supply")} |')
w(f'| Return grilles | {sum(1 for r in live_regs if r["side"] == "return")} |')
w(f'| — of which circular | {sum(1 for r in live_regs if r["style"] == "circular")} |')
w(f"| Branch runs (one balancing damper each) | {len(branches)} |")
w(f'| Inferred direction changes | {sum(r["bends"] for r in rows if not r["future"])} |')
w("")
w("**Every takeoff wants a balancing damper, whatever the balance calculation says.** A branch "
  "without one cannot be adjusted after the fact, and the first season in a house is when "
  "the balance is discovered.")
w("")

for name, lines in PAGES.items():
    path = OUT if name == "index" else os.path.join(os.path.dirname(OUT), name)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"wrote {OUT} and {len(PAGES) - 1} sub-pages  ({len(rows)} runs, {len(regs)} registers, "
      f"{sum(tally.values()) / 12:.0f} ft of duct)")
