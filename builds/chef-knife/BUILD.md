# Build the 8 in chef's knife (SB-KNF-01, revision 1.0-rc1)

![Finished knife, drawn from the 3D model](out/knife.png)

Everything needed to make one: drawings with tolerances, cutting files and steps. **No knife has been made from these files yet.** Weight, balance and strength are calculated. Make one, check it against section 5, and only then call it 1.0.

| Use this | For |
|---|---|
| [Drawings, 3 sheets, A3](out/SB-KNF-01_drawings_A3.pdf) | Every dimension and tolerance. Print at 100% on A3 or tabloid |
| [blank.dxf](out/blank.dxf) | Laser or waterjet cutting, with pin holes |
| [scale.dxf](out/scale.dxf) | Handle halves |
| [blade_ground.step](out/blade_ground.step), [assembly.step](out/assembly.step) | CNC grinding, checking |
| [params.json](params.json) | Change a size, then run `build_knife.py` and `draw_knife.py` |

321 mm long, 203 mm blade, 48 mm at the heel, about 214 g, balancing 17 mm behind the heel.

## 1. Buy

| Qty | Item | Notes |
|---|---|---|
| 1 | X50CrMoV15 (1.4116) sheet, 2.5 mm, **annealed**, 60 × 330 mm | Ask for the mill certificate. Order a 30 × 30 mm test piece from the same sheet |
| 2 | G10 glass-epoxy, 8 × 35 × 120 mm | |
| 1 | 304 stainless rod, 5 mm × 70 mm | Makes three 22 mm pins |
| 1 | Toughened two-part epoxy, slow-setting | Read its data sheet for food contact and maximum temperature |

**Send out:** cutting the blank, and heat treatment. **Do at home:** grinding, handle and sharpening, with a belt grinder, drill press, clamps, caliper or micrometer, and stones.

## 2. Work safely

- **G10 dust is glass fiber, and grinding dust harms lungs.** Wear a P100 respirator, keep G10 wet, and use extraction. Keep children out of the room until it is cleaned up.
- Wear eye protection. Do not wear loose gloves near a belt or drill.
- Clamp the blank when drilling. A spinning blank is a blade.
- Once the edge goes below 0.8 mm it cuts. Tape it whenever you are not grinding or sharpening.

## 3. Make it

**A. Blank** (sheet 1)
1. Cut the outline from `blank.dxf`, and cut the test piece.
2. Remove the burnt or rough cut edge. Keep the R6 corner behind the heel smooth, because a notch there is where a blade would crack.
3. Finish the three holes to 5.1 mm, +0.1/−0. **They cannot be drilled after hardening.**
4. Mark a center line along the whole edge.

**B. Rough grind** (sheet 2)

5. Grind both faces flat from spine to edge, taking turns every few passes. Fade the grind out 8 mm behind the heel.
6. Stop at **0.80 mm** along the edge and the "rough" spine sizes. Thinner than this and it is likely to warp.
7. Finish to 120 grit with no deep scratches across the blade.

**C. Heat treatment** (give this to the shop, with the test piece)

| Step | Setting |
|---|---|
| Protect | Sealed stainless foil, vacuum or inert gas |
| Harden | 1,030 ±10°C, held 9 minutes at temperature |
| Quench | Oil, or clamped between aluminum plates, to below 50°C |
| Deep cold (recommended) | −75°C or colder, straight after the quench |
| Temper | Twice, 2 hours at 175 ±10°C, cooling to room temperature between |
| Straighten | Clamped during the first temper |
| **Accept** | **55 to 57 HRC on the test piece** |

**The test piece decides, not the recipe.** Published figures disagree. One mill table gives only [54 HRC after 990°C and a 200°C temper](https://www.lucefin.com/wp-content/files_mf/1.411691.pdf), while other suppliers quote [55 to 57 HRC](https://virgamet.com/offer/1-4116-x50crmov15-z50cd15-50h14mf-stainless-steel). This recipe therefore uses the hot end of the usual 980 to 1,030°C range and a cooler temper. The hold is the published [3.5 minutes per mm](https://www.pipingmaterial.sa/en-1-4116-stainless-steel-sheet).

- **Above 57:** temper again, 15°C hotter.
- **Below 55:** another temper will not raise it. Ask the shop about deep cold or re-hardening.

**D. Final grind** (sheet 2)

8. Check it is straight within 0.5 mm.
9. Grind to the "final" sizes with fresh belts, bare hands and a dip in water after every pass. **If it is too hot to hold, stop.** Blue or brown color means the hardness there is lost.
10. Finish to 400 grit or finer. Round the spine edges to R0.3.

**E. Handle** (sheet 3)

11. Clamp one scale to the tang and drill through the tang holes. Repeat for the other.
12. Shape and polish the two **front** ends now. After gluing you cannot reach them without scratching the blade.
13. Roughen the tang and the inside faces with 80 grit. Clean with acetone, away from flames, and let dry.
14. Glue with pins in place. Clamp firmly but do not squeeze out all the glue. Wipe the front clean. Leave for the glue's full curing time.
15. Trim the pins flush, shape the scales to the tang, and round the outer edges to R4. Wet-sand to 400 grit.

**F. Sharpen**

16. Sharpen at 15° a side: 400 grit until a burr forms along the whole edge, then 1,000, then 3,000 or finer. Remove the burr.
17. Round the heel corner to R0.5 so it cannot stab the hand.
18. Wash with hot soapy water, rinse and dry.

## 4. Which sizes matter most

| Size | Why |
|---|---|
| 0.35 ±0.05 mm at the edge before sharpening | Thicker wedges in food; thinner chips |
| Hole positions ±0.1 mm | Or the pins will not go in |
| R6 corner, smooth | Highest risk of cracking |
| 55 to 57 HRC | Softer dulls fast; harder is brittle |
| Edge curve, no hollow | A dip leaves food half cut |

Everything else can move by ±0.3 mm without harm.

## 5. Check the finished knife

| Check | How | Accept | Result |
|---|---|---|---|
| Hardness | Shop's Rockwell test on the test piece | 55 to 57 HRC | |
| Length, height | Caliper | 203 ±0.5, 48 ±0.3 mm | |
| Thickness | Micrometer at the sheet 2 stations | Within ±0.1 mm | |
| Straight | Sight along the spine on a flat plate | Within 0.5 mm | |
| Edge curve | Rock on glass against a light | No gap that opens and closes | |
| Handle joint | 0.05 mm feeler gauge | Will not enter | |
| Weight, balance | Kitchen scale; on a pencil | 214 ±25 g; 17 ±10 mm behind the heel | |
| Handle strength | Edge taped, handle in a padded vise, wear eye protection. Hang 5 kg from the blade 100 mm past the heel for 1 minute | No click, gap or bend | |
| Cutting | Paper, a tomato, then 2 kg of carrots | No chips, clean cuts | |
| Washing | Wash and dry 10 times | No rust, no gap | |

Calculated stresses stay under a third of the assumed 1,400 MPa yield strength. A 20 N (2 kg) sideways push at the tip bends it about 24 mm, so **do not pry or twist with it.**

## 6. Use and care

Hand-wash only: a dishwasher attacks the glue and the edge. Store it in the locking block. Hone weekly. Sharpen when it slips on a tomato.

**Before selling any:** get food-contact documents for the steel, G10 and glue, and check local rules. The [license and patent notes](../../docs/designs/README.md#license-patents-and-names) apply here too.

## Changed from the concept

- The edge is now two smooth arcs. The concept's edge dipped below the heel, so it could not have sat flat on a board.
- The blade gets thinner toward the tip, and the handle has a gentle belly.
- The hardening recipe is new. This file replaces the chef's knife shown in the [11-piece set](../../docs/designs/COOKWARE.md#sb-knf-knives).
