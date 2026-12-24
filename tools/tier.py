#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check a tier file: upfront budget, monthly budget, and circuit loading. Standard library only."""
import json, sys

PLANS = {"low": 0, "moderate": 1, "liberal": 2}

def load(path="data/tier-10k.json"):
    with open(path) as f:
        return json.load(f)

def upfront(d, price="now", swap_range=False):
    items = sum(i["qty"] * i[price] for i in d["items"] if not (swap_range and i["id"] == "induction"))
    if swap_range:
        items += d["range_option"]["list"]
    gadgets = sum(q * p for _, q, p, _ in d["gadgets"])
    sub = items + gadgets
    tax = sub * d["sales_tax"]
    return {"items": items, "gadgets": gadgets, "tax": tax, "total": sub + tax, "margin": d["ceiling_usd"] - sub - tax}

def food(d, plan=None):
    k = PLANS[plan or d["food_plan"]]
    return d["household_adj_7plus"] * sum(d["usda_july_2026"][band][k] for _, band in d["family"])

def kwh_day(d, runs):
    return sum(d["appliances"][a][0] * d["appliances"][a][1] * (t1 - t0) for _, a, t0, t1 in runs) / 1000

def electricity(d):
    s = d["schedules"].values()
    return sum(kwh_day(d, x["runs"]) * x["weight"] for x in s) / sum(x["weight"] for x in s) * 365 / 12

def reserve(d):
    """Straight-line replacement at list price plus tax, per month."""
    y = sum(i["qty"] * i["list"] / i["life_y"] for i in d["items"]) + sum(q * p / life for _, q, p, life in d["gadgets"])
    return y * (1 + d["sales_tax"]) / 12

def monthly(d, plan=None):
    r = {"food": food(d, plan), "electricity": electricity(d) * d["kwh_usd"], **d["monthly_other"], "replacement reserve": reserve(d)}
    r["left for new equipment (bot fund)"] = d["ceiling_usd"] * d["monthly_fraction"] - sum(r.values())
    return r

def check_circuits(d, runs, merge=False):
    """Return (peak watts per circuit, problems). merge=True puts everything on one circuit."""
    c = d["circuit"]; cap = c["volts"] * c["amps"]; peaks, bad = {}, []
    runs = [("one" if merge else ck, a, t0, t1) for ck, a, t0, t1 in runs]
    for ck in sorted({r[0] for r in runs}):
        mine = [r for r in runs if r[0] == ck]
        for t in sorted({r[2] for r in mine}):
            on = [r for r in mine if r[2] <= t < r[3]]
            w = sum(d["appliances"][r[1]][0] for r in on)
            peaks[ck] = max(peaks.get(ck, 0), w)
            names = " + ".join(r[1] for r in on)
            if w > cap:
                bad.append(f"circuit {ck} at {t:05.2f} h: {names} = {w} W > {cap} W")
            cont = sum(d["appliances"][r[1]][0] for r in on if r[3] - r[2] >= c["continuous_hours"])
            if cont > cap * c["continuous_fraction"]:
                bad.append(f"circuit {ck} at {t:05.2f} h: continuous load {cont} W > {cap*c['continuous_fraction']:.0f} W")
    return peaks, bad

def main():
    d = load(*sys.argv[1:2])
    print(f"{d['tier']} tier, revision {d['revision']}, priced {d['priced_on']}\n\nUPFRONT")
    for label, kw in (("list prices", {"price": "list"}), ("current prices", {}), ("current, 240 V range", {"swap_range": True})):
        u = upfront(d, **kw)
        print(f"  {label:22s} items {u['items']:9,.2f}  gadgets {u['gadgets']:8,.2f}  tax {u['tax']:7,.2f}  total {u['total']:9,.2f}  margin {u['margin']:9,.2f}")
    print("\nMONTHLY (allowance %.2f)" % (d["ceiling_usd"] * d["monthly_fraction"]))
    for k, v in monthly(d).items():
        print(f"  {k:62s}{v:9,.2f}")
    for p in PLANS:
        print(f"  food, {p} plan: {food(d, p):,.2f}; bot fund {monthly(d, p)['left for new equipment (bot fund)']:,.2f}")
    print("\nCIRCUITS")
    fail = upfront(d)["margin"] < 0 or min(monthly(d).values()) < 0
    for name, s in d["schedules"].items():
        peaks, bad = check_circuits(d, s["runs"]); fail |= bool(bad)
        print(f"  {name}: {kwh_day(d, s['runs']):.1f} kWh/day, peaks {peaks}, {'OK' if not bad else bad}")
        print(f"    same day on ONE circuit: {len(check_circuits(d, s['runs'], True)[1])} overloads")
    print(f"  electricity {electricity(d):.0f} kWh/month")
    return int(fail)

if __name__ == "__main__":
    sys.exit(main())
