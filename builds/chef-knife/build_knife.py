#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""SB-KNF-01 chef's knife: geometry, checks, STEP and DXF files.   python3 builds/chef-knife/build_knife.py"""
import bisect, json, math, os
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/out"
P = json.load(open(f"{HERE}/params.json"))

# ---------- profile, as exact arcs ----------
TX, TZ = P["tip"]; H = P["heel_h"]; R1 = P["edge_r1"]; X1 = P["edge_r1_end_x"]; XS = P["spine_flat_to_x"]
Z1 = R1 - math.sqrt(R1**2 - X1**2); TH = math.asin(X1 / R1)                         # end of the flat heel arc and its slope
dx, dz = TX - X1, TZ - Z1; R2 = (dx*dx + dz*dz) / (2 * (-math.sin(TH) * dx + math.cos(TH) * dz))      # tangent arc from there to the tip
C2 = (X1 - R2 * math.sin(TH), Z1 + R2 * math.cos(TH))
RS = ((TX - XS)**2 + (H - TZ)**2) / (2 * (H - TZ)); CS = (XS, H - RS)                                  # spine arc, tangent to the flat spine
def edge_z(x): return R1 - math.sqrt(R1**2 - x*x) if x <= X1 else C2[1] - math.sqrt(R2**2 - (x - C2[0])**2)
def spine_z(x): return H if x <= XS else CS[1] + math.sqrt(RS**2 - (x - XS)**2)
def spine_t(x):
    xs = [a for a, _ in P["spine_t"]]; i = min(max(bisect.bisect_right(xs, x) - 1, 0), len(xs) - 2); (a, ta), (b, tb) = P["spine_t"][i:i+2]; return ta + (tb - ta) * (x - a) / (b - a)
def t_at(x, up):                                                                                       # blade thickness 'up' mm above the edge
    h = spine_z(x) - edge_z(x); return P["behind_edge_t"] + (spine_t(x) - P["behind_edge_t"]) * min(1, up / h)

def outline(front=True):
    """Closed XZ wire. front=False: handle only, for the scales."""
    bx, (gx, gz), (tx, tz), r = P["butt_x"], P["belly"], P["tang_front"], P["choil_r"]; w = cq.Workplane("XZ")
    if front:
        m1, m2, ms = X1 / 2, (X1 + TX) / 2, (XS + TX) / 2
        w = w.moveTo(0, 0).threePointArc((m1, edge_z(m1)), (X1, Z1)).threePointArc((m2, edge_z(m2)), (TX, TZ)).threePointArc((ms, spine_z(ms)), (XS, H)).lineTo(0, H)
    else:
        fx = P["scale_front_x"]; w = w.moveTo(fx, tz).lineTo(fx, H + (P["butt_top_z"] - H) * fx / bx)
    w = w.lineTo(bx, P["butt_top_z"]).lineTo(bx, P["butt_bottom_z"]).threePointArc((gx, gz), (tx, tz))
    if front: w = w.lineTo(-r, tz).threePointArc((-r + r * math.sin(math.pi/4), tz - r + r * math.cos(math.pi/4)), (0, tz - r))
    return w.close()

def slab(front, t, y0=None):
    s = outline(front).extrude(t); s = s.translate((0, t / 2 if y0 is None else y0 + t, 0))             # XZ extrudes toward -Y
    return s.edges(cq.selectors.BoxSelector((P["butt_x"] - 1, -50, 0), (P["butt_x"] + 1, 50, 60))).edges("|Y").fillet(P["butt_r"])
def holes(s, y=60):
    for x, z in P["pins"]: s = s.cut(cq.Workplane("XZ").center(x, z).circle(P["hole_d"] / 2).extrude(y, both=True))
    return s

def blank(): return holes(slab(True, P["stock_t"]))
def ground():
    """Finished blade before the 15 degree sharpening bevel."""
    st = P["stock_t"]; e = P["behind_edge_t"] / 2; px = P["plunge_x"]
    def sec(x, z0, z1, a, b): return cq.Wire.makePolygon([cq.Vector(x, -a, z0), cq.Vector(x, a, z0), cq.Vector(x, b, z1), cq.Vector(x, -b, z1)], close=True)
    xs = [0, 20, 40, 60, 80, 100, 115, 130, 145, 160, 170, 180, 188, 194, 198, 201, 202.5]
    blade = cq.Workplane(obj=cq.Solid.makeLoft([sec(x, edge_z(x), spine_z(x), e, spine_t(x) / 2) for x in xs], True))
    ramp = cq.Workplane(obj=cq.Solid.makeLoft([sec(px, 0, 60, st / 2, st / 2), sec(0, 0, 60, e, e + (st / 2 - e) * 60 / H)], True))
    b = blank(); tang = b.cut(cq.Workplane("XY").box(400, 40, 200).translate((200 + px, 0, 0)))
    mid = b.intersect(cq.Workplane("XY").box(-px, 40, 200).translate((px / 2, 0, 0))).intersect(ramp)
    return tang.union(mid).union(blade)
def scale(side):
    s = slab(False, P["scale_t"], P["stock_t"] / 2 if side > 0 else -P["stock_t"] / 2 - P["scale_t"])
    s = s.faces(">Y" if side > 0 else "<Y").edges().fillet(P["scale_round_r"]); return holes(s)
def pins():
    L = P["stock_t"] + 2 * P["scale_t"]; out = None
    for x, z in P["pins"]: p = cq.Workplane("XZ").center(x, z).circle(P["pin_d"] / 2).extrude(L / 2, both=True); out = p if out is None else out.union(p)
    return out

def mass_props(parts):
    m = mx = 0
    for s, rho in parts:
        for v in s.vals(): k = v.Volume() / 1000 * rho; m += k; mx += k * v.Center().x
    return m, mx / m

def results():
    g, a, b, p = ground(), scale(1), scale(-1), pins(); rho = P["rho_g_cm3"]; m, bal = mass_props([(g, rho["steel"]), (a, rho["g10"]), (b, rho["g10"]), (p, rho["pin"])])
    x, z = P["pins"][0]; h = (H + (P["butt_top_z"] - H) * x / P["butt_x"]) - P["tang_front"][1]; net = h - P["hole_d"]; t = P["stock_t"]
    # side load at the tip, vertical load on the edge 100 mm out, both carried by the tang alone at the first pin
    r = {"edge_r2": R2, "edge_join_z": Z1, "spine_r": RS, "length_overall": TX - P["butt_x"], "blank_g": mass_props([(blank(), rho["steel"])])[0], "blade_g": mass_props([(g, rho["steel"])])[0],
         "finished_g": m, "balance_x": bal, "handle_thick": t + 2 * P["scale_t"], "tang_stress_20N_side_at_tip_mpa": 20 * (TX - x) / (net * t * t / 6), "tang_stress_200N_down_100mm_out_mpa": 200 * (100 - x) / (t * (h**3 - P["hole_d"]**3) / 12 / (h / 2)),
         "bevel_height": (P["behind_edge_t"] / 2) / math.tan(math.radians(P["edge_deg_per_side"]))}
    st = []; EI = lambda x: 210e3 * (spine_z(x) - edge_z(x)) * (spine_t(x)**2 + P["behind_edge_t"]**2) * (spine_t(x) + P["behind_edge_t"]) / 48       # trapezoid section, sideways
    N = 400; r["tip_flex_20N_mm"] = sum(20 * (TX - x)**2 / EI(x) * (190 / N) for x in ((i + .5) * 190 / N for i in range(N)))
    r["blade_stress_max_20N_side_mpa"] = max(20 * (TX - x) * spine_t(x) / 2 / (EI(x) / 210e3) for x in range(0, 191))
    for x in (0, 25, 50, 75, 100, 125, 150, 175, 190): st.append({"x": x, "edge_z": round(edge_z(x), 2), "spine_z": round(spine_z(x), 2), "height": round(spine_z(x) - edge_z(x), 2), "spine_t": round(spine_t(x), 2), "t_10mm_up": round(t_at(x, 10), 2)})
    r = {k: round(v, 2) for k, v in r.items()}; r["stations"] = st
    lim = P["yield_mpa_assumed"] / 3
    r["checks"] = {"finished weight 170 to 260 g": 170 <= m <= 260, "balance within 25 mm of the heel": abs(bal) <= 25, "stresses below one third of assumed yield": max(r["tang_stress_20N_side_at_tip_mpa"], r["tang_stress_200N_down_100mm_out_mpa"], r["blade_stress_max_20N_side_mpa"]) <= lim,
                   "edge never dips below the heel": min(edge_z(i / 2) for i in range(0, 406)) >= 0, "every pin has 6 mm of tang around it": all(min(H + (P["butt_top_z"] - H) * x / P["butt_x"] - z, z - 22) - P["hole_d"] / 2 >= 6 for x, z in P["pins"]),
                   "fits the 11-piece block slot": H <= 52 and TX <= 211}
    return r, (g, a, b, p)

def main():
    r, (g, a, b, p) = results(); os.makedirs(OUT, exist_ok=True)
    for n, s in (("blank", blank()), ("blade_ground", g), ("scale_right", a), ("scale_left", b)):
        assert len(s.vals()) and all(v.isValid() for v in s.vals()) and len(s.solids().vals()) == 1, n; cq.exporters.export(s, f"{OUT}/{n}.step")
    asm = cq.Assembly(name="SB-KNF-01")
    for n, s, c in (("blade", g, (.8,.81,.82)), ("scale_right", a, (.1,.1,.11)), ("scale_left", b, (.1,.1,.11)), ("pins", p, (.85,.85,.86))): asm.add(s, name=n, color=cq.Color(*c))
    asm.export(f"{OUT}/assembly.step")
    for n, s in (("blank", blank()), ("scale", scale(1))):                    # flat face, real arcs and circles
        f = (s.faces("<Y") if n == "blank" else holes(slab(False, 1)).faces("<Y")).val(); o = cq.Workplane(obj=f).rotate((0,0,0), (1,0,0), -90).val()
        cq.exporters.export(cq.Workplane("XY").newObject([o.translate(cq.Vector(0, 0, -o.Center().z))]), f"{OUT}/{n}.dxf")
    json.dump(r, open(f"{OUT}/results.json", "w"), indent=1); print(json.dumps(r, indent=1)); assert all(r["checks"].values())
if __name__ == "__main__": main()
