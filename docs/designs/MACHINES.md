# Refrigerator, mixer and robot

Concept designs, version 0.1. **Do not build or plug in yet**; see [status](README.md). Figures come from `tools/design.py`.

## SB-REF refrigerator/freezer

![SB-REF: outside, and cutaway](../img/fridge.png)

| | |
|---|---|
| Size | 600 mm wide, 650 mm deep, 1,805 mm tall, plus handles |
| Usable space | 235 L fresh, 97 L frozen: 11.7 cu ft |
| Heat gain in a 90°F room | 35 W fresh, 20 W freezer |
| Compressor | Variable-speed, isobutane (R-600a), 110 W of cooling at −23°C |
| Running time in a 90°F room | 55% |
| Electricity | 356 kWh a year |
| U.S. limit, now / from 2030 | [435 / 374 kWh a year](https://www.law.cornell.edu/cfr/text/10/430.32) |

**What the numbers changed:** the first version used plain foam and one cooling coil. It came out at 547 kWh, over the legal limit. This one has a separate coil for each compartment, 55 mm of foam around the fresh food, and vacuum panels in the 70 mm freezer walls. It passes the 2030 limit by only 5%, which is less than the likely error of the calculation.

**Refrigerant:** 50 g of isobutane. EPA allows it in household refrigerators only when they [meet UL 60335-2-24](https://www.law.cornell.edu/cfr/text/40/appendix-R_to_subpart_G_of_part_82), which [limits each circuit to 150 g](https://www.federalregister.gov/documents/2017/12/11/2017-26084/protection-of-stratospheric-ozone-revision-to-references-for-refrigeration-and-air-conditioning). It is flammable, so charging and brazing are jobs for a trained technician, and nothing inside may spark.

**Parts:** steel cabinet; foamed walls; vacuum panels; two evaporators with a switching valve; condenser and fan at the bottom rear; magnetic gaskets; glass shelves; a crisper; three freezer drawers; defrost heater with its own cutoff.

**Measure first:** heat gain of an empty foamed cabinet with a known heater inside. That one test checks most of the model.

**Child safety:** the doors must push open from inside with light force. Magnetic gaskets only; no latches.

## SB-MIX mixer

![SB-MIX: outside, and cutaway](../img/mixer.png)

| | |
|---|---|
| Bowl | 5.7 L (6 qt), 225 mm across |
| Size | 300 × 360 × 490 mm, about 15 kg |
| Hook | 110 rpm, 14 N·m running, 25 N·m peak |
| Motor | 350 W brushless, 3,000 rpm, geared 27:1 |
| Whisk | 280 rpm, motor at 7,560 rpm |
| Motor load, running / peak | 197 / 351 W |

**How it works:** two steel posts hold the bridge. A two-stage column raises the bowl from below and drops it 165 mm, clear of the 150 mm hook. The load runs straight through the frame, so it should not nod under stiff dough.

**Parts:** cast or welded aluminum bridge and base; brushless motor and driver; helical and planetary gears with food-grade grease; stainless hook, beater and whisk; bowl switch; clear guard ring.

**Safety:** the hook turns only with the bowl fully up and the guard closed. After any stop or power cut it stays off until restarted. A torque limit stops it at 25 N·m, still **enough to break fingers**.

**Dough heat:** with no cooling, 2 kg of dough gains about 1.7°C a minute. Use cold water and knead for 8 minutes at most.

**Measure first:** hook torque with 2 kg of 60% hydration dough. The 14 and 25 N·m figures are estimates, and the gears and motor depend on them.

## SB-BOT Private Chef Bot

![SB-BOT: arm, rail, guard and stop button](../img/bot.png)

This is level 2 from the [bot plan](../TIER-10K.md#6-private-chef-bot): one arm that stirs, portions and moves cold ingredients.

| | |
|---|---|
| Reach | 700 mm on a 900 mm rail |
| Payload | 1.0 kg, plus the gripper |
| Joints | Rail, turn, shoulder, elbow, wrist, tool turn, gripper |
| Shoulder needs / has | 24 / 50 N·m |
| Elbow needs / has | 8 / 20 N·m |
| Top speed | 0.25 m/s; under 0.2 J of moving energy |

**Safety rules built into the design:**

- Brakes hold every raised joint when power is lost, so the arm never drops.
- The stop button cuts motor power by wire, not by software.
- It works behind a clear guard, and stops if the guard opens.
- No knives, no hot oil, no lifting full pots. A full Dutch oven is over 10 kg.
- Low energy does not prevent pinching. Force limits must be measured before anyone shares its space.

**Software still needed in [GrabABot](https://github.com/bcroner/GrabABot):** real drivers behind `IActuator` and `ISensor`, a separate target for each joint, and a stop state. It can ask SB-LINK for power like any appliance. GrabABot has its own license, so check it when combining code.

**In the 3D model** the arm's joints and links overlap on purpose: they show outside shape only. Motors, gears, brakes, bearings and cables are not designed.
