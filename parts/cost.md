# Cost — planning grade only

**Every figure here is a band, and the bands are wide on purpose.** Fabrication, access and region move installed duct pricing more than size does, so a single number would imply a precision this does not have. Use it to compare options against each other, not to budget.

| Item | Quantity | Low | High |
|---|---:|---:|---:|
| Round duct, double-wall spiral | 100 ft | $1,199 | $2,997 |
| Rectangular and oval, fabricated | 265 ft | $2,648 | $6,620 |
| Supply registers | 14 | $210 | $840 |
| Return grilles | 9 | $225 | $900 |
| Balancing dampers | 19 | $475 | $1,140 |
| Duct only | | $3,847 | $9,617 |
| **Subtotal — duct, trim and dampers** | | **$4,757** | **$12,497** |

**All figures are pre-incentive.** No rebate, tax credit or utility programme is netted off anywhere in this document. Incentives change by year, by model and by jurisdiction, and a quote that quietly assumes one is a quote that cannot be compared against another.

**Fittings are missing from that subtotal and they are not a rounding error.** Elbows, tees, takeoffs, boots and transitions commonly run **30–50% of a duct job's material cost**, and none of them are modelled here — so treat the straight-duct figure as roughly two thirds of the real material story.

## Labour is already inside those bands

The $/ft figures above are *installed*, not material-only, so labour is not a line to add — it is most of what the band's width represents. For sanity-checking a quote that separates them: duct labour alone runs roughly **$5–15 per linear foot**, and HVAC labour is **$75–150 per hour per technician**.

Published estimates of labour's *share* of a duct job disagree sharply — one puts it near 22% of a whole-house replacement, another at 60%. **That spread is a signal, not noise:** it is the difference between duct run through open basement joists and duct fished through finished walls. This house is both, which is why the bands here are wide and why a walkthrough quote will beat any figure on this page.

## Ducted extras, priced separately

| Option | Installed | Note |
|---|---|---|
| Media air cleaner | **$400–1,000** | A deep pleated filter in the return. The default choice, and the one with no downside beyond filter changes |
| UV treatment | **$400–800**, up to $3,500 | Coil-sterilising lamps at the low end; in-duct air treatment at the high end. Effectiveness claims vary far more than price does |
| Whole-house humidifier | **$400–1,200**, up to $2,500 | Bypass or steam. Steam costs more and holds a setpoint |

**A media cleaner has a real interaction with this design and the others do not.** A deep filter adds static pressure to the return side, and the return side is already this system's constraint — see [the scheme](../ducting-scheme.md). Size the filter cabinet generously and account for its pressure drop in the same breath as the return trunk, rather than adding it afterwards. **The others are additions to the system; filtration is a change to it.**

## Equipment, and why the number to quote is 4 tons

Manual S on the current model recommends **3.5 tons** — 40,331 BTU/hr is 3.4 tons of load. The figure worth quoting against is **4.0**, and the reason is the state of the model rather than a preference for headroom.

The load calculation runs against geometry that is knowingly incomplete, and **every gap in it points the same way**:

- **No grade line.** Basement walls are classed below-grade over their whole height. Taking the professionals' measured U-value alone moves the load to roughly 45,600 BTU/hr — 3.8 tons.
- **The second-floor roof is not drawn.** Ceiling area is modelled at 984 ft² against a professional report's 1,547 — a third of that surface is missing, and it is the hot side of the house.
- **Corrections to the model have tended to raise the load, not lower it**, and every gap still open points the same way. Today's figure reads as a floor rather than a midpoint.

**The sizing verdict is one to hold loosely.** 3.5 tons is what today's model says; 3.8 is what one known-missing input alone would make it; and the remaining gaps have not been priced at all. Rounding to the next tier is the cheap direction to be wrong in — an oversized heat pump with inverter turndown short-cycles far less than a single-stage unit would, while an undersized one has no remedy short of replacement.

**That is a load figure, not an equipment selection.** Manual S finishes only once a specific matched indoor/outdoor pair is picked and its published capacities — minimum and maximum, at this climate's design temperatures — are checked against the loads above. Nominal tonnage is shorthand for a capacity curve, and two units of the same nominal size need not deliver the same thing at 14°F. The candidate on file below is a candidate.

| | Installed, pre-incentive |
|---|---:|
| 3.5-ton cold-climate heat pump, this class | $5,000–9,000 |
| **4.0-ton — the tier to quote** | **$5,500–10,500** |

The Bosch IDS Ultra is the candidate on file. Treat both rows as placeholders until a dealer quotes the specific model: published pricing for this equipment comes largely from aggregator sites rather than distributors.

## Whole-job estimate

| | Low | High |
|---|---:|---:|
| Ductwork, straight runs | $3,847 | $9,617 |
| Fittings allowance (25–40% of duct) | $962 | $3,847 |
| Registers, grilles, dampers | $910 | $2,880 |
| Equipment, 4-ton | $5,500 | $10,500 |
| Filtration, UV, humidity | $1,200 | $3,000 |
| **Total, pre-incentive** | **$12,418** | **$29,844** |

**Centre of mass is around $21,131**, and the upper band is what you get if every constrained thing turns out to be the hard version — duct fished through finished walls rather than run through open joists, the kitchen cabinetry modified rather than worked around, the high-end UV rather than coil lamps. A realistic landing spot sits below the top of the range rather than at it.

**Pre-incentive throughout.** Nothing here is netted against a rebate, credit or utility programme, so it can be compared against a quote line for line — and whatever incentives apply come off afterwards rather than being baked into a number nobody can reconcile.

One caveat on the whole table: **the fittings allowance is the weakest number in it.** It is a percentage standing in for a count not yet made, on the one quantity this model explicitly cannot derive. It is also, not coincidentally, the same count that settles the one-unit-versus-two question — so asking for it buys an answer twice.

### What this is for: one air handler or two

The number that matters is not the total, it is **the delta between one unit and two**. The proposal is a second ducted handler in the **north knee-wall attic**, reached through the wall at the top of the stairs — so it is attic equipment, in a space our own model puts near 133°F on a summer design day. It is argued with on its merits in [`ducting-scheme.md`](../ducting-scheme.md).

On cost alone, the delta is a second indoor unit, a second filter, a second condensate path — over a finished ceiling — a second service point reached through a knee-wall hatch, and a second maintenance schedule for as long as the house stands. Against a riser that **has to be built anyway** for the main floor.

**But cost is not what decides it, and neither is static pressure alone.** A north knee-wall unit does not reach the south side of those rooms, and the suggested remedy — a duct channel along the office wall — is itself a chase. Ask which registers the second unit can reach *before* asking whether one unit runs out of static pressure. The fitting counts settle the second question; only a site visit settles the first.

