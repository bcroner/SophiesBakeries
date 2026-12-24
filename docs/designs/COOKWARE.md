# Knives, cookware and tools

Concept designs, version 0.1. These have no electronics and are the best place to start building. Figures come from `tools/design.py` and the 3D models.

**All food-contact parts:** use food-grade material with a certificate from the supplier. For enamel, ask for lead and cadmium test results.

## SB-KNF knives

![SB-KNF: eight knives, honing rod, shears and locking block](../img/knives.png)

| Piece | Blade | Height | Blade and tang weight |
|---|---|---|---|
| Chef's knife | 8 in | 48 mm | 147 g |
| Santoku | 7 in | 46 mm | 140 g |
| Slicer | 10 in | 32 mm | 145 g |
| Bread knife | 8 in | 34 mm | 130 g |
| Boning knife | 6 in | 24 mm | 78 g |
| Utility knife | 5 in | 26 mm | 80 g |
| Paring knife | 3.5 in | 21 mm | 51 g |
| Bird's beak | 2.5 in | 18 mm | 38 g |

Plus shears, a honing rod and the block: 11 pieces.

**The chef's knife is ready to prototype:** see its [drawings and making instructions](../../builds/chef-knife/BUILD.md), which replace the concept shape shown here.

- **Steel:** X50CrMoV15 (1.4116), 2.5 mm sheet, hardened to 55 to 57 HRC.
- **Make it:** cut the outline from the [DXF](../../cad/out/), drill the tang, heat treat, grind both faces from the spine down to 0.35 mm, pin the handles, then sharpen at 15° a side. The bread knife's scallops and all pin holes are in the STEP file, not the DXF.
- **Handles:** black glass-epoxy or acetal scales, three 5 mm stainless pins, ordinary full tang.
- **Block:** the clear cover locks over every handle. This is the child-safety lock the kitchen plan calls for.
- **Safety:** grinding glass-epoxy makes harmful dust. Use a respirator and work wet.

## SB-PAN frying pans

![SB-PAN: 8, 10 and 12 inch pans with glass lids](../img/pans.png)

| | 8 in | 10 in | 12 in |
|---|---|---|---|
| Flat base | 150 mm | 188 mm | 226 mm |
| Body weight, no handle | 0.55 kg | 0.82 kg | 1.13 kg |
| 1,500 W to reach 200°C, empty | 42 s | 62 s | 87 s |

- **Layers:** 0.4 mm 304 stainless inside, 1.9 mm aluminum core, 0.5 mm magnetic 430 stainless outside. The aluminum spreads heat to the rim; the 430 makes it work on induction.
- **Not nonstick.** The surface is plain polished steel: preheat, then oil. A ceramic coating could be added to the 8 in pan for eggs, and would wear out.
- **Make it:** the bonded three-layer sheet is bought ready-made, then spun or pressed. Handles are riveted.
- **Lids:** tempered glass. Buy these rather than make them; badly tempered glass shatters.
- **Never leave an empty pan on full power.** It passes 200°C in under a minute and a half.

## SB-DUT Dutch oven

![SB-DUT: 6 quart Dutch oven](../img/dutch.png)

| | |
|---|---|
| Capacity | 5.7 L, 6.0 qt to the brim |
| Inside | 240 mm across, 127 mm deep |
| Walls / base | 4 / 5 mm |
| Weight | 4.9 kg pot, 1.9 kg lid |

- **Material:** gray cast iron, enameled inside and out.
- **Details:** the handles fit an oven glove. Studs under the lid drip moisture back over the food. A steel loop replaces the usual round knob and is safe at any oven temperature.
- **Full, it weighs about 12.5 kg (27 lb).** Two hands, and an adult.
- **Fit:** 330 mm wide over the handles and 182 mm tall, so it goes into SB-OVN with the rack at its lowest position.
- **Make it:** sand casting at a foundry. Add draft and shrinkage allowance to the model first; neither is included. Thin walls and enamel make this a job for specialists.

## SB-SKL skillet

![SB-SKL: 10 inch cast-iron skillet](../img/skillet.png)

254 mm across the rim, 45 mm deep, 3.1 kg with handles. Bare cast iron with two pour spouts, a hanging hole and a second grip opposite the handle. Season it with oil before use. A good first casting: one piece, thick sections, no enamel. It is too long for SB-OVN and SB-PIZ, at 431 mm with the handle.

## Small tools

![24 small tools](../img/tools.png)

| Group | Tools |
|---|---|
| Pots and baking | 8 qt stockpot, 3 qt saucepan, sheet pan, cooling rack, loaf pan, three mixing bowls |
| Pizza and dough | 13 in peel, 8 in turning peel, bench scraper, rolling pin |
| Hand tools | Spatula, ladle, whisk, tongs, grater |
| Prep and measuring | Cutting board, four measuring cups, colander, scale, probe thermometer |
| Sous vide | Lid for a 12 qt container, vacuum sealer |
| Kitchen | Drying rack, SB-LINK meter |

These are starting shapes, one body each. The scale, thermometer, vacuum sealer and meter are outer shells only: no electronics are designed. The grater has no cutting teeth yet.

The **work table** (`cad/out/table.step`) is 1,219 × 610 × 900 mm: 1.2 mm stainless top, lower shelf, adjustable feet.

## Buy these, do not make them

Fire extinguisher, fire blanket, smoke/CO alarm, first-aid kit, oven gloves, ground-fault outlet and tempered glass. Lives depend on them, and tested ones are cheap.
