#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Size every product in data/designs.json and check it against its requirements. Standard library only.

    python3 tools/design.py            # print results, write data/designs_results.json
"""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CP_W, H_FG, SIGMA_H = 4186.0, 2.257e6, 10.0     # water J/kgK, J/kg; outside surface W/m2K (free air + radiation)
MM = 1e-3

def load():
    with open(f"{ROOT}/data/designs.json") as f: return json.load(f)

def box_area(w, d, h): return 2 * (w * d + w * h + d * h) * MM * MM

def wall(dT, t_mm, k):
    """Flux W/m2 and outside-surface rise for one insulated wall in still air."""
    q = dT / (t_mm * MM / k + 1 / SIGMA_H); return q, q / SIGMA_H

def circulator(d, a):
    m = d["bath_l"] * 0.998; dT = d["target_c"] - d["start_c"]
    area = math.pi * d["element_d"] * d["element_len"] / 100
    r = {"heat_up_min": m * CP_W * dT / (d["heater_w"] - d["lid_loss_w"] / 2) / 60,
         "hold_w": d["lid_loss_w"], "element_w_cm2": d["heater_w"] / area, "line_a": d["heater_w"] / 120,
         "bath_turnovers_per_min": d["flow_l_min"] / d["bath_l"]}
    return r, {"heats 12 qt from 20 to 60 C in 35 min": r["heat_up_min"] <= 35, "element at or below 8 W/cm2": r["element_w_cm2"] <= 8}

def oven(d, a):
    w, dp, h = d["cavity"]; t = d["insul"]; dT = d["max_c"] - a
    door = w * h * MM * MM; mean = (box_area(w, dp, h) * box_area(w + 2*t, dp + 2*t, h + 2*t)) ** .5 - door
    q, rise = wall(dT, t, d["k_insul"]); loss = q * mean * 1.25 + d["glass_u"] * door * dT     # +25% for heat leaks
    liner = box_area(w, dp, h) * d["liner_t"] * MM * 7900
    e = (liner * 500 + d["rack_glass_kg"] * 650) * dT + mean * t * MM * 100 * 840 * dT / 2
    r = {"volume_l": w * dp * h / 1e6, "loss_at_max_w": loss, "preheat_min": e / (d["limit_w"] - loss / 2) / 60,
         "case_c": a + rise, "steam_g_min": d["boiler_w"] * .92 / (CP_W * 80 + H_FG) * 60e3, "tank_min_full_steam": 0, "installed_w": d["ring_w"] + d["broil_w"] + d["boiler_w"]}
    r["tank_min_full_steam"] = d["tank_l"] * 1000 / r["steam_g_min"]
    return r, {"holds 250 C on one third of its power": loss <= d["limit_w"] / 3, "case at or below 55 C": r["case_c"] <= 55,
               "preheats in 15 min": r["preheat_min"] <= 15, "elements exceed the limit, so firmware must share power": r["installed_w"] > d["limit_w"]}

def pizza(d, a):
    w, dp, h = d["cavity"]; t = d["insul"]; dT = d["max_c"] - a; P = d["top_w"] + d["bottom_w"]
    win = d["window"][0] * d["window"][1] * MM * MM
    mean = (box_area(w, dp, h) * box_area(w + 2*t, dp + 2*t, h + 2*t)) ** .5 - win
    q, rise = wall(dT, t, d["k_insul"]); loss = q * mean * 1.3 + d["glass_u"] * win * dT
    s = d["stone"]; stone = s[0] * s[1] * s[2] * 1e-9 * 2000
    e = (stone * 1000 + d["liner_kg"] * 550) * dT + mean * t * MM * 250 * 900 * dT / 2
    need = d["pizza_kg"] * 2800 * 75 + .11 * d["pizza_kg"] * H_FG          # warm the dough, boil off 11%
    draw = need / d["bake_s"]; deficit = max(0, need - (P - loss) * d["bake_s"])
    r = {"power_w": P, "stone_kg": stone, "loss_at_max_w": loss, "preheat_min": e / (P - loss / 2) / 60, "case_c": a + rise,
         "pizza_heat_kj": need / 1e3, "pizza_draw_w": draw, "recovery_s": deficit / (P - loss), "stone_drop_c": deficit / (stone * 1000)}
    r["cycle_min"] = (d["bake_s"] + r["recovery_s"] + 60) / 60               # 60 s to unload and load
    return r, {"on one circuit": P <= 1800, "holds 450 C on one third of its power": loss <= P / 3, "case at or below 55 C": r["case_c"] <= 55,
               "preheats in 40 min": r["preheat_min"] <= 40, "5 pizzas in 40 min": 5 * r["cycle_min"] <= 40}

def knives(d, a):
    r = {}
    for n, (L, H) in d["blades"].items():
        r[n] = {"length_mm": L, "height_mm": H, "grind_deg_per_side": math.degrees(math.atan((d["spine_t"] - d["behind_edge_t"]) / 2 / H))}
    n = len(d["blades"]) + len(d["others"]); r["pieces"] = n
    return r, {"11 pieces": n == 11, "edge steeper than the grind on every blade": all(v["grind_deg_per_side"] < d["edge_deg_per_side"] for v in r.values() if isinstance(v, dict))}

def pans(d, a):
    r, ok = {}, {}
    t = sum(p[1] for p in d["ply"]); kt = sum(p[1] * MM * p[4] for p in d["ply"]); area_c = sum(p[1] * MM * p[2] * p[3] for p in d["ply"]); rho_t = sum(p[1] * MM * p[2] for p in d["ply"])
    for rim, dep in zip(d["rim_in"], d["depth"]):
        R = rim * 12.7; rb = R * d["base_ratio"]; slant = math.hypot(R - rb, dep)
        A = (math.pi * rb * rb + math.pi * (R + rb) * slant) * 1e-6
        m = math.sqrt(d["h_loss"] / kt); edge = 1 / math.cosh(m * max(0, R - min(d["coil_r"], rb)) * MM)
        r[f"{rim}in"] = {"base_d_mm": 2 * rb, "body_kg": A * rho_t, "to_200c_s_at_1500w": A * area_c * 175 / 1500, "rim_heat_fraction": edge}
        ok[f"{rim} in rim keeps 80% of the base's temperature rise"] = edge >= .8
    r["wall_mm"] = t; return r, ok

def pot(d, a):
    R, h, c = d["inner_d"] / 2, d["inner_h"], d.get("corner_r", 0)
    if "draft" in d:
        rb = R - h * math.tan(math.radians(d["draft"])); vol = math.pi * h * (R*R + R*rb + rb*rb) / 3; side = math.pi * (R + rb) * math.hypot(h, R - rb)
    else:
        rb = R; vol = math.pi * R * R * h - (2 - math.pi / 2) * c * c * math.pi * (R - .22 * c); side = 2 * math.pi * R * h
    mass = (side * d["wall"] + math.pi * rb * rb * d["base"]) * 1e-9 * d["rho"]
    r = {"brimful_l": vol / 1e6, "brimful_qt": vol / 1e6 / .9464, "body_kg_no_handles": mass}
    if "draft" in d: return r, {"body at or below 3.0 kg": mass <= 3}
    return r, {"6 qt within 3%": abs(r["brimful_qt"] / 6 - 1) <= .03}

def induction(d, a):
    L = d["coil_uH"] * 1e-6; w0 = 2 * math.pi * d["f0_khz"] * 1e3; vrms = .9 * d["line_v"]      # full bridge, unsmoothed bus, fundamental
    pmax = vrms ** 2 / d["loaded_r_ohm"]; i = math.sqrt(d["zones_w"][0] * d["line_eff"] / d["loaded_r_ohm"])
    r = {"resonant_cap_uF": 1e6 / (w0 * w0 * L), "q_loaded": w0 * L / d["loaded_r_ohm"], "max_coil_w_at_resonance": pmax, "coil_a_rms": i,
         "cap_v_peak": i * math.sqrt(2) * math.sqrt(2) * w0 * L, "heat_in_case_w": d["limit_w"] * (1 - d["line_eff"]), "sum_zones_w": sum(d["zones_w"])}
    return r, {"bridge can reach full zone power": pmax >= d["zones_w"][0] * d["line_eff"], "above hearing, 20 kHz": d["f0_khz"] > 20,
               "zones exceed the limit, so firmware must share power": r["sum_zones_w"] > d["limit_w"]}

def fridge(d, a):
    def load_(c, t, T, k):
        w, dp, h = c; A = (box_area(w, dp, h) * box_area(w + 2*t, dp + 2*t, h + 2*t)) ** .5
        return k / (t * MM) * A * (d["t_test"] - T) + 2 * (w + h) * MM * d["gasket_w_mk"] * (d["t_test"] - T)
    qf, qz = load_(d["fresh"], d["insul_fresh"], d["t_fresh"], d["k_foam"]), load_(d["freezer"], d["insul_freezer"], d["t_freezer"], d["k_freezer_wall"])
    q = qf + qz + d["aux_w"]; p = (qf / d["cop_fresh"] + (qz + d["aux_w"]) / d["cop_freezer"]) / d["cop_derate"] + d["aux_w"]
    vol = lambda c: c[0] * c[1] * c[2] / 1e6 * .93                                                 # 7% lost to shelves and ducts
    av = (vol(d["fresh"]) + 1.47 * vol(d["freezer"])) / 28.317                                      # adjusted volume, 10 CFR 430 product class 5
    H = d["insul_fresh"] + d["fresh"][2] + d["mullion"] + d["freezer"][2] + d["insul_freezer"] + d["base_h"]
    r = {"fresh_l": vol(d["fresh"]), "freezer_l": vol(d["freezer"]), "total_cu_ft": (vol(d["fresh"]) + vol(d["freezer"])) / 28.317, "height_mm": H,
         "gain_fresh_w": qf, "gain_freezer_w": qz, "run_fraction": q / d["compressor_w_at_m23"], "kwh_day": p * .024, "kwh_year": p * 8.76, "us_limit_kwh_year": 8.85 * av + 317, "us_limit_2030_kwh_year": 7.61 * av + 272.6,
         "chill_10kg_food_h": 10 * 3600 * 20 / ((d["compressor_w_at_m23"] - q) * 3600)}
    return r, {"11 cu ft or more usable": r["total_cu_ft"] >= 11, "compressor idle at least 30% of the time at 90 F": r["run_fraction"] <= .7,
               "meets the 2030 U.S. energy limit on paper": p * 8.76 <= 7.61 * av + 272.6,
               "isobutane charge under one half of the limit": d["charge_g"] <= d["charge_limit_g"] / 2, "fits 600 mm wide": d["fresh"][0] + 2 * d["insul_fresh"] <= d["outer_w"] and d["freezer"][0] + 2 * d["insul_freezer"] <= d["outer_w"]}

def mixer(d, a):
    w = d["hook_rpm"] * 2 * math.pi / 60; run = d["torque_run_nm"] * w; peak = d["torque_peak_nm"] * w
    r = {"hook_run_w": run, "hook_peak_w": peak, "motor_run_w": run / d["gear_eff"], "motor_peak_w": peak / d["gear_eff"], "motor_torque_peak_nm": d["torque_peak_nm"] / d["gear_ratio"] / d["gear_eff"],
         "motor_rpm_at_hook_speed": d["hook_rpm"] * d["gear_ratio"], "motor_rpm_at_whisk_speed": d["whisk_rpm"] * d["gear_ratio"],
         "dough_warm_c_per_min": run * 60 / (d["dough_kg"] * 2800), "tip_resist_nm": d["mass_kg"] * 9.81 * d["base"][0] / 2 * MM}
    return r, {"motor covers the running load": r["motor_run_w"] <= d["motor_w"], "short peaks within 1.5x motor rating": r["motor_peak_w"] <= 1.5 * d["motor_w"],
               "bowl drops clear of the 150 mm hook": d["lift_travel"] >= 155, "whisk speed within the motor's top speed": r["motor_rpm_at_whisk_speed"] <= d["motor_max_rpm"], "8 min of kneading warms dough 15 C at most, with no cooling": r["dough_warm_c_per_min"] * 8 <= 15}

def bot(d, a):
    g = 9.81; U, F = d["upper"] * MM, d["fore"] * MM; tip = d["m_wrist"] + d["payload"]
    sh = g * (d["m_upper"] * U / 2 + d["m_elbow"] * U + d["m_fore"] * (U + F / 2) + tip * (U + F)); el = g * (d["m_fore"] * F / 2 + tip * F)
    moving = d["m_upper"] + d["m_elbow"] + d["m_fore"] + tip
    r = {"reach_mm": d["upper"] + d["fore"], "shoulder_static_nm": sh, "elbow_static_nm": el, "energy_at_max_speed_j": .5 * moving * d["v_max"] ** 2}
    return r, {"shoulder has its margin": d["shoulder_nm"] >= d["torque_margin"] * sh, "elbow has its margin": d["elbow_nm"] >= d["torque_margin"] * el, "moving energy below 1 J": r["energy_at_max_speed_j"] < 1}

FUNCS = {"circulator": circulator, "oven": oven, "pizza": pizza, "knives": knives, "pans": pans, "dutch": pot, "skillet": pot, "induction": induction, "fridge": fridge, "mixer": mixer, "bot": bot}

def run(D):
    out = {}
    for n, f in FUNCS.items():
        r, ok = f(D[n], D["ambient_c"]); out[n] = {"code": D[n]["code"], "results": r, "checks": ok}
    return out

def rnd(x): return {k: rnd(v) for k, v in x.items()} if isinstance(x, dict) else (float(f"{x:.4g}") if isinstance(x, float) else x)

if __name__ == "__main__":
    out = rnd(run(load())); json.dump(out, open(f"{ROOT}/data/designs_results.json", "w"), indent=1)
    for n, o in out.items():
        print(f"\n{o['code']}  {n}"); [print(f"   {k}: {v}") for k, v in o["results"].items()]
        [print(f"   {'PASS' if v else 'FAIL'}  {k}") for k, v in o["checks"].items()]
    sys.exit(0 if all(all(o["checks"].values()) for o in out.values()) else 1)
