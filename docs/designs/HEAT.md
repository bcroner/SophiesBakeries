# Heating designs

Concept designs, version 0.1. **Do not build or plug in yet**; see [status](README.md). Figures come from `tools/design.py`. "Case" temperatures assume a 25°C room.

Every design here uses the shared control core, two temperature sensors, a separate thermal cutoff, a mains relay as well as the power switch, a red stop button, a grounded metal case and a 120 V grounded plug.

## SB-CIR circulator

![SB-CIR: outside, and with the shell and skirt made clear](../img/circulator.png)

| | |
|---|---|
| Heater | 1,100 W, 9.2 A, 316 stainless tube element |
| 12 qt from 20 to 60°C | 31 min |
| Element surface load | 4.9 W/cm², gentle enough to limit scale |
| Flow | 8 L/min target |
| Size | 84 × 154 × 318 mm with clamp |

**How it works:** a long shaft drives an impeller at the bottom, so the motor stays above the water. Water enters through the slots and passes over the coil.

**Parts:** stainless skirt; coil element; 24 V brushless motor with shaft seal; two sensors; 100°C one-shot cutoff clamped to the element; water-level probe; heat-resistant plastic head; silicone seals.

**Measure first:** flow, heat lost from a covered bath (120 W is a guess), splash and drip resistance, and what happens when it is lifted out while running.

## SB-OVN steam oven

![SB-OVN: outside, and cutaway](../img/oven.png)

| | |
|---|---|
| Inside | 420 × 320 × 260 mm, 35 L |
| Outside | 500 × 451 × 422 mm with handle |
| Power | 1,750 W limit, shared among 1,400 W ring, 1,200 W broiler and 900 W boiler |
| Heat-up to 250°C | 12 min |
| Power to hold 250°C | 301 W |
| Case at 250°C | 52°C |
| Full steam | 19 g/min; a 2.4 L tank lasts about 2 hours |

**How it works:** a fan pushes air over the ring element. A small boiler adds steam. A wet and a dry temperature sensor together measure humidity. The firmware never lets the elements exceed 1,750 W combined.

**Parts:** 304 stainless liner and case; 40 mm mineral wool; triple-glass door; three elements; high-temperature fan; removable tank; food-safe pump; pressure-free boiler with an open vent.

**Measure first:** door-glass temperature, evenness with two loaf pans, steam leaks and scale. The boiler vent must never be blockable.

## SB-PIZ pizza oven

![SB-PIZ: outside, and cutaway](../img/pizza.png)

| | |
|---|---|
| Stone | 340 × 340 × 12 mm cordierite, 2.8 kg |
| Outside | 450 × 478 × 244 mm with handle |
| Power | 1,600 W: 950 W above, 650 W below |
| Heat-up to 450°C | 33 min |
| Power to hold 450°C | 238 W |
| Case at 450°C | 53°C |
| One 12 in pizza | about 100 s baking, 35 s recovery, 3¼ min cycle with loading |

**The insulation is the design.** The case only stays near 53°C because it uses 45 mm of microporous silica board. Ordinary ceramic fiber of the same thickness leaves it far too hot.

**A pizza takes heat faster than 1,600 W supplies it** (about 1,830 W while baking). The stone makes up the difference and cools by about 17°C each time.

**Heat-up is 13 minutes slower** than the 20 minutes assumed on [pizza night](../TIER-10K.md#4-power). Start at 5:15 rather than 5:30.

**Parts:** two element sets with separate control; two high-temperature thermocouples; double ceramic-glass window; door switch; wooden handle on steel stand-offs.

**Measure first:** glass, handle and countertop temperatures. Window and door leaks are estimated.

## SB-IND induction top

![SB-IND: outside, and with the case and glass made clear](../img/induction.png)

| | |
|---|---|
| Size | 600 × 360 × 84 mm over the knobs |
| Zones | 200 mm, up to 1,800 W; 160 mm, up to 1,400 W |
| Limit | 1,750 W for both together, so the large zone also tops out there |
| Drive | One full bridge per zone, tuned at 24 kHz, run above that |
| Coil current / capacitor voltage | 17 A / about 470 V peak |
| Heat to remove from the case | 175 W, two fans |

**It replaces both portable burners** in the kitchen plan, with a single plug that can never overload the circuit by itself. Two pans can simmer together, but one at full power leaves nothing for the other. It has no oven; SB-OVN does that job.

**Parts:** 4 mm glass-ceramic; Litz-wire coils on ferrite; two inverters; film capacitors; line filter; a sensor pressed to the glass under each pan; pan detection.

**Measure first:** coil inductance and loaded resistance with SB-PAN, SB-DUT and SB-SKL. The 90 µH and 5.5 Ω used here are assumptions that set everything else. **This is the hardest design here to make safe**, because rectified mains and high currents sit just under the glass. People with pacemakers should follow their device maker's advice on induction.
