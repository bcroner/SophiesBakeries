# Open kitchen designs, version 0.1

Original, free designs for everything in the [$10.0K kitchen](../TIER-10K.md): 11 products plus 24 small tools and a work table. Anyone may make, change and sell them under the GNU Affero GPL, version 3 or later.

> **Status: concept designs. Do not build or plug in the electrical ones yet.** Sizes, power, heat and loads are calculated, and the 3D models are checked for parts that collide. Nothing has been built or tested. There are no circuit schematics, circuit boards, wiring drawings, tolerances or safety approvals yet.

![All twelve design sets, several shown as cutaways](../img/overview.png)

| Code | Design | In place of | Main figures (calculated) | Details |
|---|---|---|---|---|
| SB-CIR | Sous vide circulator | Anova Precision Cooker | 1,100 W; 12 qt from 20 to 60°C in 31 min | [Heat](HEAT.md#sb-cir-circulator) |
| SB-OVN | Steam baking oven | Anova Precision Oven | 35 L, 250°C, 1,750 W limit, 12 min heat-up | [Heat](HEAT.md#sb-ovn-steam-oven) |
| SB-PIZ | Pizza oven | Ooni Volt 2 | 450°C, 1,600 W, 33 min heat-up, a 12 in pizza every 3¼ min | [Heat](HEAT.md#sb-piz-pizza-oven) |
| SB-IND | Two-zone induction top | Induction range | 1,750 W shared between zones, 120 V | [Heat](HEAT.md#sb-ind-induction-top) |
| SB-REF | Refrigerator/freezer | Compact luxury refrigerator | 11.7 cu ft, 600 mm wide, 356 kWh a year | [Machines](MACHINES.md#sb-ref-refrigeratorfreezer) |
| SB-MIX | 6 qt mixer | KitchenAid 6 qt | 350 W motor, 25 N·m peak at the hook | [Machines](MACHINES.md#sb-mix-mixer) |
| SB-BOT | Private Chef Bot arm | Grab-a-Bot, level 2 | 700 mm reach, 1 kg payload, 0.25 m/s | [Machines](MACHINES.md#sb-bot-private-chef-bot) |
| SB-KNF | 11-piece knife set | Gunter Wilhelm 11-piece | 8 knives, shears, honing rod, locking block | [Cookware](COOKWARE.md#sb-knf-knives) |
| SB-PAN | 8, 10, 12 in pans with lids | HexClad 6pc | Three-layer, 2.8 mm, induction-ready | [Cookware](COOKWARE.md#sb-pan-frying-pans) |
| SB-DUT | 6 qt Dutch oven | Le Creuset | 6.0 qt brimful, enameled cast iron | [Cookware](COOKWARE.md#sb-dut-dutch-oven) |
| SB-SKL | 10 in skillet | Le Creuset | 3.1 kg, bare cast iron | [Cookware](COOKWARE.md#sb-skl-skillet) |
| | 24 tools and a table | Gadgets and instruments | | [Cookware](COOKWARE.md#small-tools) |

"In place of" names the kind of product each design serves. These are not copies, and none of those companies is involved.

## What the shared design gives you

**The appliances cooperate.** In the bought version of this kitchen, someone has to remember never to run two heaters on one circuit. Here every heater asks for power before using it (SB-LINK), and the total can never be promised above 1,750 W. If an appliance goes silent, its share is held back until it must have shut itself off, then released.

**One safety core for every heater** (SB-CORE), in [`control/sbcore.hpp`](../../control/sbcore.hpp). Heat stops, and stays off until a person resets it, if:

- either of two temperature sensors fails, or they disagree;
- it gets too hot;
- it heats hard but the temperature does not rise, which means a sensor fell out or an element died;
- the water, door, pan or bowl check fails;
- it runs past its walk-away limit;
- someone presses stop.

The tests run this logic against a simulated water bath, each fault, and 200,000 random power requests from four appliances. **Software is only the second line of defense.** Each heater also needs a separate thermal cutoff and a stop button that break the mains by themselves.

## Files

| Path | Contents |
|---|---|
| `data/designs.json` | Every input. Change a number here first |
| `data/designs_results.json` | Calculated results and pass/fail checks |
| `tools/design.py` | The calculations (Python standard library only) |
| `cad/build.py`, `cad/render.py` | 3D models and pictures |
| `cad/out/` | STEP and STL for each design in mm, and a DXF outline for each knife |
| `control/` | Shared C++17 control code and its tests |

```
python3 tools/design.py                  # recalculate and check
pip install -r requirements.txt
python3 cad/build.py && python3 cad/render.py
python3 -m unittest discover -s tests
```

## Before anyone builds the electrical ones

1. Schematics, insulation distances, grounding and fusing by a qualified electrical engineer.
2. A bench prototype behind a ground-fault outlet and an isolating supply, never left alone.
3. The measurements listed under each design. Several inputs are estimates, and the text says which.
4. Independent safety testing before it goes to another household or on sale. Shops, insurers and many local rules expect a listing such as UL or ETL. The induction top and robot also need radio-interference tests.

A one-off build will almost certainly cost more than buying the product, so the $10.0K budget still assumes bought appliances. No build costs are estimated here. The cookware and tools are the sensible place to start.

## License, patents and names

- **License:** `AGPL-3.0-or-later`, full text in [LICENSE](../../LICENSE). Anyone who shares changed files, or offers the software over a network, must share their source too. No warranty.
- **What it does not control:** copyright covers these files. In many countries it does not stop someone from making a useful object from them without sharing back.
- **Patents and trademarks:** the license cannot grant rights held by others. These designs avoid the ones found so far:
  - KitchenAid's [mixer shape is a registered trademark](https://trademark.justia.com/762/87/n-76287460.html): bullet-shaped head, curved neck, lifting arms. SB-MIX is a square two-post frame with the lift underneath.
  - HexClad states that its [etched hexagon surface is patented](https://hexclad.com/pages/hexclad-science). SB-PAN has a plain steel surface.
  - Gunter Wilhelm calls its [triple tang patented](https://gunterwilhelm.com/cutlery?cat=9%2C10%2C24%2C28&products_types=45&tang_type=55). SB-KNF uses an ordinary full tang.
- **This was a quick check, not a patent search.** Have a patent attorney do one before selling anything, above all for the oven, induction top and refrigerator.
