#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Build the 3D models from data/designs.json.   python3 cad/build.py [names...]

Writes cad/out/<name>.step (parts named and colored, mm), <name>.stl, knife blank DXFs, and cad/out/properties.json.
Z is up; the front faces -Y. Fasteners, wiring and seals are not modeled.
"""
import json, math, os, sys
import cadquery as cq
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f"{ROOT}/cad/out"
D = json.load(open(f"{ROOT}/data/designs.json"))
STEEL, DARK, BLACK, GLASS, RED, COPPER, WOOD, STONE, CREAM, FOAM, ALU, BLUE = ((.78,.79,.80),(.30,.31,.33),(.10,.10,.11),(.55,.72,.80,.35),(.75,.12,.12),(.80,.48,.25),(.72,.52,.33),(.80,.74,.64),(.95,.92,.85),(.95,.85,.55),(.88,.89,.90),(.16,.32,.50))
RHO = {STEEL: 7850, DARK: 1200, BLACK: 1200, GLASS: 2500, RED: 1200, COPPER: 8000, WOOD: 700, STONE: 2000, CREAM: 7150, FOAM: 60, ALU: 2700, BLUE: 7150}
W = cq.Workplane

def box(w, d, h, x=0, y=0, z=0, r=0):            # centered in x, y; sits on z
    b = W().box(w, d, h, centered=(True, True, False)); b = b.edges("|Z").fillet(r) if r else b
    return b.translate((x, y, z))
def cyl(d, h, x=0, y=0, z=0): return W().circle(d / 2).extrude(h).translate((x, y, z))
def rod(p, q, d):
    v = cq.Vector(*q) - cq.Vector(*p); return W(obj=cq.Solid.makeCylinder(d / 2, v.Length, cq.Vector(*p), v))
def tube(pts, d):                                # round bar along a polyline with ball joints
    s = rod(pts[0], pts[1], d)
    for a, b in zip(pts[1:], pts[2:]): s = s.union(W("XY").sphere(d / 2).translate(a)).union(rod(a, b, d))
    return s
def rev(pts): return W("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))   # (radius, z)
def vessel(ri, h, wall, base, rb=None, corner=0):
    rb = rb or ri; s = W("XZ").moveTo(0, 0).lineTo(rb + wall, 0).lineTo(ri + wall, h + base).lineTo(0, h + base).close().revolve(360, (0,0,0), (0,1,0))
    c = W("XZ").moveTo(0, base).lineTo(rb, base).lineTo(ri, h + base).lineTo(0, h + base).close().revolve(360, (0,0,0), (0,1,0))
    if corner: s = s.faces("<Z").edges().fillet(corner + wall * .6); c = c.faces("<Z").edges().fillet(corner)
    return s.cut(c), c
def ring(r, d, z, x=0, y=0): return W(obj=cq.Solid.makeTorus(r, d / 2, cq.Vector(x, y, z), cq.Vector(0, 0, 1)))
def knob(d, h, x, y, z): return rod((x, y, z), (x, y - h, z), d)

def circulator():
    d = D["circulator"]; T, H, hw, hd, hh = d["tube_d"], d["tube_h"], d["head_w"], d["head_d"], d["head_h"]; P = {}
    skirt = cyl(T, H).cut(cyl(T - 2, H)); 
    for z in range(12, 50, 9):
        for a in range(0, 360, 45): skirt = skirt.cut(W("XY").box(T, 5, 5).translate((T / 2, 0, z)).rotate((0,0,0), (0,0,1), a))
    P["skirt_316"] = (skirt, STEEL); P["impeller"] = (cyl(34, 9, z=10).union(cyl(6, 170, z=19)), DARK)
    r = (T - 2) / 2 - 7; coil = ring(r, d["element_d"], 62)
    for z in (75, 88, 101): coil = coil.union(ring(r, d["element_d"], z))
    P["heater_coil"] = (coil.union(rod((r, 0, 62), (r, 0, H), d["element_d"])).union(rod((-r, 0, 101), (-r, 0, H), d["element_d"])), COPPER)
    P["sensor_1"] = (rod((0, 18, 45), (0, 18, H), 4), STEEL); P["sensor_2_and_cutoff"] = (rod((0, -18, 45), (0, -18, H), 4), STEEL)
    P["wet_seal_plate"] = (cyl(T + 6, 8, z=H), BLACK)
    head = box(hw, hd, hh, z=H + 8, r=18).edges(">Z").fillet(6).cut(box(hw - 5, hd - 5, hh - 5, z=H + 8, r=15.5)).cut(box(46, 8, 28, y=-hd / 2, z=H + 78)); P["head_shell"] = (head, DARK)
    P["display"] = (box(46, 3, 28, y=-hd / 2 + .5, z=H + 78), GLASS); P["stop_button"] = (knob(20, 9, 0, -hd / 2 + 1, H + 45), RED)
    P["clamp"] = (box(26, 34, 14, y=hd / 2 - 16 + 20, z=H - 6).union(box(26, 8, 70, y=hd / 2 + 17, z=H - 70)).union(rod((0, hd / 2 + 14, H - 50), (0, hd / 2 + 52, H - 50), 8)).union(knob(26, 10, 0, hd / 2 + 62, H - 50)), DARK)
    return P

def heated_box(cav, ins, case_t, base_h, door_t, P, liner=.8):
    w, dp, h = cav; ow, od, oh = w + 2 * ins, dp + ins, h + 2 * ins; z = base_h
    outer = box(ow, od, oh + z, r=10); P["case"] = (outer.cut(box(ow - 2*case_t, od - 2*case_t, oh + z - 2*case_t, z=case_t, r=9)).cut(box(w + 2*liner + .2, 60, h + 2*liner + .2, y=-od / 2, z=z + ins - liner - .1)), STEEL)
    yc = -ins / 2; lin = box(w + 2*liner, dp + liner, h + 2*liner, y=yc + liner / 2, z=z + ins - liner).cut(box(w, dp + 1, h, y=yc - .5, z=z + ins)); P["liner"] = (lin, STEEL)
    P["insulation"] = (box(ow - 2*case_t - 1, od - 2*case_t - 1, oh - case_t - 1, z=z, r=8).cut(box(w + 2*liner + .2, dp + 40 + 2*liner, h + 2*liner + .4, y=yc - 20 + liner, z=z + ins - liner)), FOAM)
    return ow, od, oh, yc, z + ins

def oven():
    d = D["oven"]; w, dp, h = d["cavity"]; P = {}; ow, od, oh, yc, z0 = heated_box(d["cavity"], d["insul"], d["case_t"], d["base_h"], d["door_t"], P)
    yd = -od / 2 - d["door_t"] / 2 - 1; dt = d["door_t"]
    P["door_frame"] = (box(ow, dt, oh, y=yd, z=d["base_h"], r=6).cut(box(w - 40, dt + 2, h - 40, y=yd, z=z0 + 20)), DARK)
    for i, y in enumerate((-dt / 2 + 3, 0, dt / 2 - 3)): P[f"door_glass_{i+1}"] = (box(w - 40, 4, h - 40, y=yd + y, z=z0 + 20), GLASS)
    P["door_handle"] = (tube([(-ow/2+50, yd - dt/2, d["base_h"] + oh - 28), (-ow/2+50, yd - dt/2 - 38, d["base_h"] + oh - 28), (ow/2-50, yd - dt/2 - 38, d["base_h"] + oh - 28), (ow/2-50, yd - dt/2, d["base_h"] + oh - 28)], 14), STEEL)
    yb = yc + dp / 2; P["ring_element_1400W"] = (W("XZ").circle(88).circle(80).extrude(8).translate((0, yb - 12, z0 + h / 2)), COPPER)
    P["convection_fan"] = (W("XZ").circle(65).extrude(18).translate((0, yb - 6, z0 + h / 2)), DARK)
    P["fan_baffle"] = (box(w - 60, 1, h - 50, y=yb - 40, z=z0 + 25).cut(W("XZ").circle(45).extrude(20, both=True).translate((0, yb - 40, z0 + h / 2))), STEEL)
    br = None
    for i in range(-3, 4): s = rod((i * 50, yc - dp / 2 + 45, z0 + h - 16), (i * 50, yb - 60, z0 + h - 16), 7); br = s if br is None else br.union(s)
    P["broil_element_1200W"] = (br, COPPER)
    rk = box(w - 6, 6, 5, y=yc - dp/2 + 12, z=z0 + 90).union(box(w - 6, 6, 5, y=yb - 55, z=z0 + 90))
    for i in range(-9, 10): rk = rk.union(rod((i * 21, yc - dp/2 + 12, z0 + 92), (i * 21, yb - 55, z0 + 92), 4))
    P["rack"] = (rk, STEEL); P["water_tank_2_4L"] = (box(250, 200, 50, x=-100, y=-od/2 + 105, z=10, r=8), GLASS); P["steam_boiler_900W"] = (box(120, 90, 45, x=130, y=60, z=12, r=8), COPPER)
    P["control_bar"] = (box(ow, dt, d["base_h"] - 6, y=yd, z=4, r=6), BLACK); P["dial"] = (knob(38, 16, ow/2 - 60, yd - dt/2, 36), STEEL); P["stop_button"] = (knob(22, 9, -ow/2 + 50, yd - dt/2, 36), RED)
    P["feet"] = (cyl(28, 12, ow/2-40, od/2-40, -12).union(cyl(28, 12, -ow/2+40, od/2-40, -12)).union(cyl(28, 12, ow/2-40, -od/2+40, -12)).union(cyl(28, 12, -ow/2+40, -od/2+40, -12)), BLACK)
    return P

def pizza():
    d = D["pizza"]; w, dp, h = d["cavity"]; P = {}; ow, od, oh, yc, z0 = heated_box(d["cavity"], d["insul"], d["case_t"], d["base_h"], 40, P); s = d["stone"]
    P["cordierite_stone"] = (box(s[0], s[1], s[2], y=yc, z=z0 + 18, r=6), STONE)
    for nm, z, n in (("bottom_element_650W", z0 + 8, 5), ("top_element_950W", z0 + h - 10, 7)):
        e = None
        for i in range(n): x = (i - (n - 1) / 2) * 300 / (n - 1); r = rod((x, yc - 155, z), (x, yc + 155, z), 6.5); e = r if e is None else e.union(r)
        P[nm] = (e, COPPER)
    yd = -od/2 - 16; gw, gh = d["window"]
    P["door"] = (box(ow, 30, oh - 10, y=yd, z=d["base_h"] + 5, r=8).cut(box(gw, 40, gh, y=yd, z=z0 + (h - gh) / 2)).cut(box(gw + 10, 8, gh + 8, y=yd + 13, z=z0 + (h - gh) / 2 - 4)), DARK)
    P["ceramic_glass_inner"] = (box(gw + 10, 4, gh + 8, y=yd + 11, z=z0 + (h - gh) / 2 - 4), GLASS); P["ceramic_glass_outer"] = (box(gw, 4, gh, y=yd - 10, z=z0 + (h - gh) / 2), GLASS)
    zt = d["base_h"] + oh - 20; P["door_handle"] = (tube([(-140, yd - 15, zt), (-140, yd - 50, zt), (140, yd - 50, zt), (140, yd - 15, zt)], 14), WOOD)
    P["control_bar"] = (box(ow, 30, d["base_h"] + 2, y=yd, z=0, r=6), BLACK)
    for i, x in enumerate((-60, 20, 100)): P[f"dial_{i+1}"] = (knob(28, 14, x, yd - 15, 24), STEEL)
    P["stop_button"] = (knob(22, 9, -170, yd - 15, 24), RED); P["feet"] = (cyl(30, 14, ow/2-45, od/2-45, -14).union(cyl(30, 14, -ow/2+45, od/2-45, -14)).union(cyl(30, 14, ow/2-45, -od/2+45, -14)).union(cyl(30, 14, -ow/2+45, -od/2+45, -14)), BLACK)
    return P

def blade_profile(n, L, H):
    """Closed blank outline: edge along the bottom, full tang to -X. Heel at x=0."""
    T, th = (118 if L > 120 else 100), min(24, H * .8); up = H - 2
    s = W("XZ").moveTo(-T, up - th).lineTo(-6, up - th)
    s = s.lineTo(0, 0)
    if n.startswith("santoku"): s = s.spline([(L * .6, .8), (L, H * .22)], includeCurrent=True).spline([(L - 9, H * .72), (L - 48, H)], includeCurrent=True)
    elif n.startswith("slicer"): s = s.lineTo(L - 16, 0).threePointArc((L - 4, H * .35), (L - 14, H))
    elif n.startswith("bread"): s = s.threePointArc((L * .5, -4), (L - 8, H * .35)).lineTo(L, H * .72).lineTo(L - 30, H)
    elif n.startswith("birds"): s = s.threePointArc((L * .5, 5), (L, 1)).threePointArc((L * .72, H * .72), (L * .4, H))
    elif n.startswith("boning"): s = s.spline([(L * .55, 0), (L, H * .80)], includeCurrent=True).lineTo(L * .55, H * .92).lineTo(L * .3, H)
    else: s = s.spline([(L * .55, 1.2), (L, H * .58)], includeCurrent=True).spline([(L * .6, H * .96), (L * .35, H)], includeCurrent=True)
    s = s.lineTo(0, H).lineTo(-T + 6, up).lineTo(-T, up - 6).close(); return s, T, up, th

def knife(n):
    d = D["knives"]; L, H = d["blades"][n]; t = d["spine_t"]; s, T, up, th = blade_profile(n, L, H); blank = s.extrude(t / 2, both=True)
    # flat grind: remove a thin wedge on both faces from spine to edge, blade only
    e = d["behind_edge_t"] / 2
    for sg in (1, -1):
        wedge = W("YZ").polyline([(sg * t / 2, H), (sg * (t / 2 + 5), H), (sg * (t / 2 + 5), -8), (sg * (e - (t / 2 - e) * 8 / H), -8)]).close().extrude(L + 20).translate((2, 0, 0)); blank = blank.cut(wedge)
    if n.startswith("bread"):
        for i in range(8, L - 12, 9): blank = blank.cut(rod((i, -10, -4.0 * math.sin(math.pi * i / L) - 1.5), (i, 10, -4.0 * math.sin(math.pi * i / L) - 1.5), 7))
    hl = T - 8; sc = box(hl, 17, th + 1, x=-T / 2 - 4, z=up - th - .5).edges("|X").fillet(6).cut(box(T * 2, t, 80, z=-20)); pins = None
    for f in (.2, .5, .8): r = rod((-T + 4 + hl * (f - .04), -8.6, up - th / 2), (-T + 4 + hl * (f - .04), 8.6, up - th / 2), 5); pins = r if pins is None else pins.union(r)
    return blank, sc.cut(pins), pins

def knives():
    d = D["knives"]; P = {}; z = 0
    for n in d["blades"]:
        b, s, p = knife(n); up = lambda o: o.rotate((0,0,0), (1,0,0), 90).translate((-150, z, 6))
        P[n + "_blade"], P[n + "_scales"], P[n + "_pins"] = (up(b), STEEL), (up(s), BLACK), (up(p), STEEL); z += d["blades"][n][1] + 22
        flat = blade_profile(n, *d["blades"][n])[0].extrude(1).rotate((0,0,0), (1,0,0), -90).faces("<Z").val()
        cq.exporters.export(W("XY").newObject([flat.translate(cq.Vector(0, 0, -flat.Center().z))]), f"{OUT}/knife_{n}.dxf")      # fresh XY plane, or the export is edge-on
    P["honing_rod"] = (rod((-20, z + 5, 10), (235, z + 5, 10), 12), STEEL); P["honing_handle"] = (rod((-135, z + 5, 10), (-20, z + 5, 10), 24), BLACK); z += 45
    b1 = W("XY").polyline([(0, -6), (95, 0), (0, 12)]).close().extrude(3); 
    for sg, zz in ((1, 5), (-1, 8)):
        arm = b1.union(box(60, 13, 3, x=-20, y=4)).union(W("XY").ellipse(34, 21).ellipse(25, 13).extrude(8).translate((-75, 14, -2.5)))
        arm = arm if sg > 0 else arm.mirror("XZ"); P[f"shears_{'a' if sg > 0 else 'b'}"] = (arm.rotate((0,0,0), (0,0,1), 5 * sg).translate((20, z + 32, zz)), STEEL if sg > 0 else DARK)
    # block: knives stand in slots; a hinged clear cover with a key lock encloses every handle
    n = len(d["blades"]); Bw, Bd, Bh = 300, 120, 285; x0 = 330; blk = box(Bw, Bd, Bh, x=x0, y=180, r=10); names = list(d["blades"])
    for i, k in enumerate(names):
        L, H = d["blades"][k]; r, c = divmod(i, 4); blk = blk.cut(box(H + 4, 4, min(L + 8, Bh - 12), x=x0 - 108 + c * 72, y=152 + r * 56, z=Bh - min(L + 8, Bh - 12)))
    blk = blk.cut(cyl(16, 260, x0 - 144 + 8 + 4, 180, Bh - 250)).cut(box(30, 12, 110, x=x0 + 128, y=180, z=Bh - 110)); P["block"] = (blk, WOOD)
    cz = 135; P["locking_cover"] = (box(Bw - 4, Bd - 4, cz, x=x0, y=180, z=Bh, r=10).cut(box(Bw - 10, Bd - 10, cz - 3, x=x0, y=180, z=Bh, r=7)), GLASS)
    P["key_lock"] = (rod((x0, 180 - Bd/2 + 1.9, Bh + 14), (x0, 180 - Bd/2 - 12, Bh + 14), 20), COPPER); P["hinge"] = (rod((x0 - 120, 180 + Bd/2 + 2.5, Bh), (x0 + 120, 180 + Bd/2 + 2.5, Bh), 8), STEEL)
    return P

def pan_parts(R, rb, dep, x=0, P=None, tag=""):
    ply = [p[1] for p in D["pans"]["ply"]]; t = sum(ply); P = {} if P is None else P; off = t
    zz, cols = 0, (DARK, ALU, STEEL)
    for (nm, th, *_), col in zip(reversed(D["pans"]["ply"]), cols):       # bottom ply first, nested shells
        a, b = zz, zz + th
        sh = rev([(0, a), (rb + t - a, a), (R + t - a, dep + t), (R + t - b, dep + t), (rb + t - b, b), (0, b)])
        P[f"{tag}{nm.split()[-2] if ',' not in nm else nm.split(',')[0].replace(' ', '_')}"] = (sh.translate((x, 0, 0)), col); zz = b
    return P

def handle(R, z, L, x=0):
    h = W("YZ").ellipse(11, 5).workplane(offset=L * .35).ellipse(8, 5).workplane(offset=L * .65).ellipse(13, 6).loft()
    return h.rotate((0,0,0), (0,1,0), -14).translate((x + R + 2, 0, z)).union(box(16, 34, 24, x=x + R + 3, z=z - 14).cut(cyl(2 * R + 3, 200, x=x, z=z - 100)))

def pans():
    d = D["pans"]; d_t = sum(p[1] for p in d["ply"]); P = {}; x = 0; prev = 0
    for rim, dep in zip(d["rim_in"], d["depth"]):
        R = rim * 12.7; rb = R * d["base_ratio"]; x = x + prev + R + 30 if prev else 0
        pan_parts(R, rb, dep, x, P, f"p{rim}_"); P[f"p{rim}_handle"] = (handle(R, dep - 6, R * .75 + 95, 0).rotate((0,0,0), (0,0,1), -90).translate((x, 0, 0)), STEEL)
        z = dep + d_t; P[f"p{rim}_lid_glass"] = (rev([(0, z + 22), (R * .5, z + 17), (R - 3, z + 2), (R - 3, z + 6), (R * .5, z + 21), (0, z + 26)]).translate((x, 0, 0)), GLASS)
        P[f"p{rim}_lid_rim"] = (ring(R - 1, 5, z + 3, x), STEEL); P[f"p{rim}_lid_knob"] = (cyl(12, 14, x, 0, z + 26).union(cyl(34, 9, x, 0, z + 40)), STEEL); prev = R
    return P

def dutch():
    d = D["dutch"]; ri, h, w, b = d["inner_d"] / 2, d["inner_h"], d["wall"], d["base"]; P = {}; pot, cav = vessel(ri, h, w, b, corner=d["corner_r"]); ro = ri + w
    lug = None
    for sg in (1, -1):
        l = box(46, 120, 11, x=sg * (ro + 18), z=h - 26, r=14).cut(box(26, 88, 30, x=sg * (ro + 19), z=h - 36, r=11)).cut(cyl(2 * ri + 4, 60, z=h - 50)); lug = l if lug is None else lug.union(l)
    P["pot"] = (pot.union(lug), BLUE); zt = h + b + 1.5
    lid = rev([(0, zt + 14), (ro * .55, zt + 12), (ro - 6, zt + 1.5), (ro, zt), (ro, zt + 4.5), (ro - 6, zt + 6), (ro * .55, zt + 17), (0, zt + 19)]).union(rev([(ri - 7, zt - 6), (ri - 2, zt - 6), (ri - 2, zt + 5), (ri - 7, zt + 6)]))
    for r, n in ((35, 6), (70, 12), (100, 18)):
        for i in range(n): a = 2 * math.pi * i / n; lid = lid.union(cyl(5, 10, r * math.cos(a), r * math.sin(a), zt + (4 if r < 90 else 0)))
    P["lid_with_drip_studs"] = (lid, BLUE); P["loop_knob"] = (tube([(-32, 0, zt + 15), (-26, 0, zt + 42), (26, 0, zt + 42), (32, 0, zt + 15)], 12), STEEL)
    P["_cavity"] = (cav, None); return P

def skillet():
    d = D["skillet"]; R, h = d["inner_d"] / 2, d["inner_h"]; rb = R - h * math.tan(math.radians(d["draft"])); body, cav = vessel(R, h, d["wall"], d["base"], rb)
    top = h + d["base"]; gr = handle(R, h - 4, 150).union(box(28, 90, 10, x=-R - 14, z=h - 12, r=10).cut(cyl(2 * R + 4, 60, z=h - 40)))
    for sg in (1, -1): body = body.cut(W("XY").sphere(17).translate((0, sg * (R + 6), top + 9)))
    return {"cast_body": (body.union(gr).cut(cyl(16, 80, x=R + 132, z=h - 10)), BLACK), "_cavity": (cav, None)}

def induction():
    d = D["induction"]; w, dp, h = d["size"]; P = {}; P["case"] = (box(w, dp, h - 4, r=14).cut(box(w - 4, dp - 4, h - 6, z=2, r=12)).cut(box(76, 76, 10, x=-120, y=-60, z=-5)).cut(box(76, 76, 10, x=120, y=-60, z=-5)), DARK)
    P["glass_ceramic"] = (box(w, dp, d["glass_t"], z=h - 4, r=14), (.08, .08, .09, .55))
    for i, (od, x) in enumerate(zip(d["coil_od"], (-150, 150))):
        P[f"coil_{i+1}"] = (cyl(od, 5, x, 25, h - 13).cut(cyl(d["coil_id"], 5, x, 25, h - 13)), COPPER); P[f"ferrite_{i+1}"] = (box(od, 14, 5, x=x, y=25, z=h - 19).union(box(14, od, 5, x=x, y=25, z=h - 19)).union(box(od, 14, 5, y=0, z=h - 19).rotate((0,0,0), (0,0,1), 45).translate((x, 25, 0))), BLACK)
        P[f"glass_sensor_{i+1}"] = (cyl(12, 10, x, 25, h - 15), RED); P[f"zone_mark_{i+1}"] = (cyl(od + 6, .3, x, 25, h).cut(cyl(od, .3, x, 25, h)), STEEL); P[f"dial_{i+1}"] = (cyl(34, 14, x, -dp / 2 + 32, h), STEEL)
    P["inverter_board"] = (box(260, 130, 3, y=60, z=12), (.1, .35, .2)); P["heat_sink"] = (box(110, 60, 28, x=-60, y=60, z=15), ALU); P["fan_1"] = (cyl(76, 18, -120, -60, 4), BLACK); P["fan_2"] = (cyl(76, 18, 120, -60, 4), BLACK)
    P["stop_button"] = (cyl(24, 10, 0, -dp / 2 + 32, h), RED); return P

def fridge():
    d = D["fridge"]; w, dp = d["outer_w"], d["outer_d"]; dt = d["door_t"]; f, z = d["fresh"], d["freezer"]; b = d["base_h"]; H = d["insul_fresh"] + f[2] + d["mullion"] + z[2] + d["insul_freezer"] + b; bd = dp - dt - 5; yb = (dt + 5) / 2; P = {}
    zf = b + d["insul_freezer"]; zr = zf + z[2] + d["mullion"]; front = yb - bd / 2
    cabinet = box(w, bd, H - 20, y=yb, z=20, r=4)
    inner = box(f[0], f[1] + 1, f[2], y=front + f[1] / 2 - .5, z=zr).union(box(z[0], z[1] + 1, z[2], y=front + z[1] / 2 - .5, z=zf))
    mech = box(w - 40, 220, b - 40, y=yb + bd / 2 - 108, z=20); P["cabinet_and_foam"] = (cabinet.cut(inner).cut(mech), ALU)
    P["compressor_R600a"] = (cyl(130, 95, -130, yb + bd/2 - 110, 24).edges(">Z").fillet(25), BLACK); P["condenser_and_fan"] = (box(200, 130, 85, x=110, y=yb + bd/2 - 110, z=24), COPPER)
    P["fresh_evaporator"] = (box(f[0] - 60, 12, 300, y=front + f[1] - 8, z=zr + 620), COPPER); P["freezer_evaporator"] = (box(z[0] - 40, 50, 160, y=front + z[1] - 27, z=zf + 290), COPPER)
    for i, zz in enumerate((250, 470, 690)): P[f"shelf_{i+1}"] = (box(f[0] - 6, f[1] - 60, 5, y=front + f[1]/2 - 15, z=zr + zz), GLASS)
    P["crisper"] = (box(f[0] - 16, f[1] - 70, 190, y=front + f[1]/2 - 15, z=zr + 10, r=8).cut(box(f[0] - 22, f[1] - 76, 190, y=front + f[1]/2 - 15, z=zr + 13, r=6)), GLASS)
    for i, zz in enumerate((10, 165, 320)): P[f"freezer_drawer_{i+1}"] = (box(z[0] - 14, z[1] - 70, 140, y=front + z[1]/2 - 30, z=zf + zz, r=8).cut(box(z[0] - 20, z[1] - 76, 140, y=front + z[1]/2 - 30, z=zf + zz + 3, r=6)), GLASS)
    split = zr - d["mullion"] / 2; yd = front - 5 - dt / 2
    fr = box(w - 4, dt, H - split - 4, y=0, z=0, r=8); frz = box(w - 4, dt, split - 60 - 4, y=yd, z=60, r=8)
    fr = fr.union(tube([(-w/2 + 45, -dt/2, 60), (-w/2 + 45, -dt/2 - 40, 60), (-w/2 + 45, -dt/2 - 40, 560), (-w/2 + 45, -dt/2, 560)], 16))
    P["fresh_door"] = (fr.translate((-w/2, dt/2, 0)).rotate((0,0,0), (0,0,1), 0).translate((w/2, -dt/2, 0)).rotate((w/2, dt/2, 0), (w/2, dt/2, 1), 100).translate((0, yd, split + 2)), (.93, .94, .95))
    P["freezer_door"] = (frz.union(tube([(-200, yd - dt/2, split - 60), (-200, yd - dt/2 - 40, split - 60), (200, yd - dt/2 - 40, split - 60), (200, yd - dt/2, split - 60)], 16)), (.93, .94, .95))
    P["feet"] = (cyl(40, 20, w/2-50, dp/2-60).union(cyl(40, 20, -w/2+50, dp/2-60)).union(cyl(40, 20, w/2-50, front+40)).union(cyl(40, 20, -w/2+50, front+40)), BLACK); return P

def mixer():
    d = D["mixer"]; bw, bd = d["base"]; H = d["height"]; P = {}; yb = 20                      # open two-post portal, bowl raised from below
    P["base"] = (box(bw, bd, 38, r=22).edges(">Z").chamfer(4), CREAM)
    for sg in (1, -1): P[f"post_{'r' if sg > 0 else 'l'}"] = (box(30, 90, H - 38 - 95, x=sg * (bw/2 - 15), y=yb, z=38, r=6), STEEL)
    zh = H - 95; P["bridge"] = (box(bw, 190, 95, y=yb, z=zh, r=10).edges(">Z").chamfer(8).cut(box(bw - 16, 174, 84, y=yb, z=zh + 3, r=6)).cut(cyl(112, 20, 20, yb - 5, zh - 5)), CREAM); P["motor_350W"] = (rod((-140, yb + 40, zh + 46), (-32, yb + 40, zh + 46), 78), DARK); P["gearbox"] = (cyl(104, 70, 22, yb - 5, zh + 6), ALU)
    P["planet_carrier"] = (cyl(120, 16, 0, yb, zh - 16), ALU); ex = 34; zt = zh - 16; P["tool_shaft"] = (cyl(16, 24, ex, yb, zt - 24), STEEL)
    pts = [(ex + (24 * math.cos(a / 9 * 3 * math.pi)) * min(1, a / 3), yb + (24 * math.sin(a / 9 * 3 * math.pi)) * min(1, a / 3), zt - 20 - a * 13) for a in range(0, 11)]; P["dough_hook"] = (tube(pts, 13), STEEL)
    R = d["bowl_d"] / 2; h = 158; bz = zt - 165; bowl = W("XZ").moveTo(0, 0).lineTo(55, 0).threePointArc((97, 38), (R, 95)).lineTo(R, h).lineTo(R - 1.2, h).lineTo(R - 1.2, 95).threePointArc((95.8, 38.6), (54.6, 1.2)).lineTo(0, 1.2).close().revolve(360, (0,0,0), (0,1,0))
    P["bowl_6qt"] = (bowl.translate((0, yb, bz)), STEEL); P["lift_table"] = (cyl(150, 12, 0, yb, bz - 12), DARK); P["lift_column"] = (cyl(64, (bz - 12 - 38) / 2, 0, yb, 38).union(cyl(48, bz - 12 - 38, 0, yb, 38)), STEEL)
    P["speed_dial"] = (knob(44, 18, 70, yb - 95, zh + 48), STEEL); P["stop_button"] = (knob(30, 12, -70, yb - 95, zh + 48), RED)
    P["bowl_guard"] = (W("XY").circle(R + 5).circle(R + 2).extrude(16).translate((0, yb, zt - 3)), GLASS); return P

def bot():
    d = D["bot"]; U, F, R = d["upper"], d["fore"], d["rail"]; P = {}; a1, a2 = math.radians(62), math.radians(-28); y = 0
    P["rail"] = (box(R, 70, 30, y=y), STEEL); P["carriage"] = (box(130, 130, 28, x=-180, z=32, r=10), DARK); P["turret"] = (cyl(110, 70, -180, 0, 60), CREAM)
    s = (-180, 0, 150); e = (s[0] + U * math.cos(a1), 0, s[2] + U * math.sin(a1)); w = (e[0] + F * math.cos(a2), 0, e[2] + F * math.sin(a2))
    P["shoulder"] = (rod((s[0], -55, s[2]), (s[0], 55, s[2]), 92), DARK); P["upper_arm"] = (rod(s, e, 62), CREAM); P["elbow"] = (rod((e[0], -46, e[2]), (e[0], 46, e[2]), 78), DARK)
    P["forearm"] = (rod(e, w, 52), CREAM); P["wrist"] = (rod((w[0], -36, w[2]), (w[0], 36, w[2]), 60), DARK); P["tool_flange"] = (cyl(46, 60, w[0], 0, w[2] - 85), STEEL)
    P["gripper_body"] = (box(90, 46, 36, x=w[0], z=w[2] - 120, r=8), DARK)
    for sg in (1, -1): P[f"finger_{'r' if sg > 0 else 'l'}"] = (box(10, 26, 80, x=w[0] + sg * 24, z=w[2] - 200), STEEL)
    P["camera"] = (box(60, 18, 22, x=w[0], y=-34, z=w[2] - 108, r=4), BLACK); P["stop_button"] = (cyl(60, 14, R/2 - 60, -95, 30).union(cyl(40, 20, R/2 - 60, -95, 44)), RED); P["stop_box"] = (box(90, 90, 30, x=R/2 - 60, y=-95, r=8), (.95, .80, .15))
    P["guard"] = (box(R, 5, 420, y=-170).edges("|Y and >Z").fillet(40), GLASS); return P

def tools():
    """Gadgets, laid out on a grid of 420 mm cells."""
    P = {}; n = [0]
    def add(name, s, col):
        assert s.vals(), name
        i = n[0]; bb = s.val().BoundingBox() if len(s.vals()) == 1 else cq.Compound.makeCompound(s.vals()).BoundingBox(); c, r = i % 6, i // 6
        P[name] = (s.translate((c * 420 - (bb.xmin + bb.xmax) / 2, -r * 420 - (bb.ymin + bb.ymax) / 2, -bb.zmin)), col); n[0] += 1
    pot = lambda di, h, t=1.2: vessel(di / 2, h, t, 4 * t, corner=8)[0]
    ears = lambda R, z: tube([(R, -40, z), (R + 38, -40, z), (R + 38, 40, z), (R, 40, z)], 9).union(tube([(-R, -40, z), (-R - 38, -40, z), (-R - 38, 40, z), (-R, 40, z)], 9))
    add("stockpot_8qt", pot(240, 170).union(ears(121, 140)), STEEL); add("saucepan_3qt", pot(180, 114).union(handle(91, 95, 170)), STEEL)
    add("sheet_pan", box(400, 300, 20, r=12).cut(box(397.6, 297.6, 20, z=1.2, r=11)), ALU)
    rk = tube([(-190, -140, 20), (190, -140, 20), (190, 140, 20), (-190, 140, 20), (-190, -140, 20)], 5)
    for i in range(-8, 9): rk = rk.union(rod((i * 21, -140, 22), (i * 21, 140, 22), 3))
    for x in (-180, 180):
        for y in (-130, 130): rk = rk.union(cyl(5, 20, x, y))
    add("cooling_rack", rk, STEEL)
    lp = W("XY").rect(190, 90).workplane(offset=70).rect(215, 115).loft(); lc = W("XY").workplane(offset=1.2).rect(188, 88).workplane(offset=70).rect(213, 113).loft(); add("loaf_pan_1lb", lp.cut(lc), DARK)
    bowls = None
    for i, r in enumerate((135, 105, 78)): z = i * 12; b = W("XZ").moveTo(0, z).lineTo(r * .4, z).threePointArc((r * .8, z + r * .3), (r, z + r * .85)).lineTo(r - 1, z + r * .85).threePointArc((r * .8 - 1, z + r * .3 + 1), (r * .4, z + 1)).lineTo(0, z + 1).close().revolve(360, (0,0,0), (0,1,0)); bowls = b if bowls is None else bowls.add(b)
    add("mixing_bowls_x3", bowls, STEEL)
    add("pizza_peel_13in", box(330, 300, 1.6, r=40).union(box(26, 90, 6, y=185)), ALU); add("turning_peel_8in", cyl(200, 1.6).cut(W("XY").rect(10, 60).extrude(3).translate((0, 0, -.5))).union(rod((0, 95, 4), (0, 290, 14), 14)), ALU)
    add("bench_scraper", box(150, 90, 1.5, r=3).union(rod((-75, 45, 1), (75, 45, 1), 24)), STEEL); add("spatula", box(85, 110, 1.2, r=8).cut(box(6, 70, 5, z=-1)).cut(box(6, 70, 5, x=20, z=-1)).cut(box(6, 70, 5, x=-20, z=-1)).union(box(16, 220, 3, y=160)), STEEL)
    add("ladle_8oz", W("XY").sphere(48).cut(W("XY").sphere(46.8)).cut(box(120, 120, 60)).union(rod((47, 0, -2), (90, 0, 250), 7)), STEEL)
    wk = rod((0, 0, 0), (0, 130, 0), 22)
    for a in range(0, 180, 30): wk = wk.union(tube([(32 * math.sin(t * math.pi / 6) * math.cos(math.radians(a)), -72 + 76 * math.cos(t * math.pi / 6), 32 * math.sin(t * math.pi / 6) * math.sin(math.radians(a))) for t in range(13)], 2))
    add("whisk", wk, STEEL)
    add("tongs", box(18, 260, 1.5, x=-22).rotate((0,0,0), (0,0,1), 3).union(box(18, 260, 1.5, x=22).rotate((0,0,0), (0,0,1), -3)).union(cyl(52, 1.5, 0, 128).cut(cyl(20, 5, 0, 128, -1))), STEEL)
    add("rolling_pin", rod((-200, 0, 24), (200, 0, 24), 48), WOOD); add("cutting_board", box(400, 280, 18, r=20).cut(box(110, 24, 40, y=118, z=-5, r=11)), WOOD)
    cups = None
    for i, r in enumerate((41, 33, 28.5, 26)): c = vessel(r, r * 1.08, .8, .8, corner=4)[0].union(box(70, 14, 1.5, x=r + 33, z=r * .95)).translate((0, i * 85, 0)); cups = c if cups is None else cups.add(c)
    add("measuring_cups_x4", cups, STEEL)
    col = vessel(125, 105, 1, 1, rb=80)[0].union(ears(120, 88))
    for r in (15, 30, 45, 60):
        for i in range(int(r / 2.5)): t = 2 * math.pi * i / int(r / 2.5); col = col.cut(cyl(4, 6, r * math.cos(t), r * math.sin(t), -2))
    add("colander", col, STEEL)
    add("scale_11lb_1g", box(200, 240, 14, r=14).union(box(190, 180, 3, y=26, z=16, r=12)).union(box(60, 50, 3, y=26, z=13.5)).union(box(80, 26, 2, y=-94, z=14)), DARK)
    add("probe_thermometer", rod((0, 0, 0), (0, 120, 0), 3.5).union(rod((0, 118, 0), (0, 230, 0), 22)).union(box(26, 60, 26, y=190, z=-13)), RED)
    add("sous_vide_lid", box(330, 270, 3, r=20).union(box(312, 252, 5, z=-5, r=14)).cut(cyl(64, 40, 110, 80, -20)).cut(box(64, 80, 40, x=110, y=120, z=-20)), GLASS)
    add("vacuum_sealer", box(380, 170, 70, r=14).cut(box(320, 40, 12, y=-40, z=60, r=5)).union(box(330, 6, 6, y=-68, z=68)), DARK)
    add("grater", W("XY").rect(100, 70).workplane(offset=210).rect(62, 40).loft().cut(W("XY").workplane(offset=-1).rect(98, 68).workplane(offset=212).rect(60, 38).loft()).union(tube([(-22, 0, 208), (-22, 0, 240), (22, 0, 240), (22, 0, 208)], 9)), STEEL)
    add("drying_rack", tube([(-190, -130, 100), (190, -130, 100), (190, 130, 100), (-190, 130, 100), (-190, -130, 100)], 7).union(box(360, 240, 4, r=10)).union(rod((-180, -120, 0), (-180, -120, 100), 7)).union(rod((180, -120, 0), (180, -120, 100), 7)).union(rod((-180, 120, 0), (-180, 120, 100), 7)).union(rod((180, 120, 0), (180, 120, 100), 7)), STEEL)
    add("link_meter", box(75, 130, 45, r=10).union(box(44, 24, 2, y=36, z=45)).union(cyl(38, 2, 0, -22, 45)), BLACK); return P

def table():
    P = {}; P["top_304_1_2mm"] = (box(1219, 610, 38, z=862).cut(box(1216.6, 607.6, 36.8, z=861)), STEEL); P["shelf"] = (box(1130, 520, 25, z=220), STEEL); L = None
    for x in (-565, 565):
        for y in (-260, 260): l = cyl(41, 846, x, y, 18).union(cyl(55, 18, x, y)); L = l if L is None else L.union(l)
    P["legs"] = (L, ALU); return P

ALL = {f.__name__: f for f in (circulator, oven, pizza, knives, pans, dutch, skillet, induction, fridge, mixer, bot, tools, table)}

def build(name):
    P = ALL[name](); a = cq.Assembly(name=name); mass = 0; solids = []; info = {}
    cav = P.pop("_cavity", None)
    for k, (s, c) in P.items():
        a.add(s, name=k, color=cq.Color(*c)); v = sum(x.Volume() for x in s.vals()); solids += s.vals(); m = v * 1e-9 * RHO.get(c, 1500)
        assert v > 0 and all(x.isValid() for x in s.vals()), f"{name}.{k} is not a valid solid"; info[k] = round(v / 1000, 2)
    comp = cq.Compound.makeCompound(solids); bb = comp.BoundingBox(); r = {"size_mm": [round(bb.xlen), round(bb.ylen), round(bb.zlen)], "part_volume_cm3": info}
    if cav: r["brimful_l"] = round(cav[0].val().Volume() / 1e6, 3); r["body_kg"] = round(sum(x.Volume() for x in P["pot" if name == "dutch" else "cast_body"][0].vals()) * 7150e-9, 2)
    a.export(f"{OUT}/{name}.step") if hasattr(a, "export") else a.save(f"{OUT}/{name}.step")
    cq.exporters.export(W(obj=comp), f"{OUT}/{name}.stl", tolerance=.4, angularTolerance=.3); return P, r

def clashes(P, tol=1.0):
    """Pairs of parts that share more than tol cm3 of space."""
    L = [(k, s) for k, (s, _) in P.items() if k != "_cavity"]; B = [cq.Compound.makeCompound(s.vals()).BoundingBox() for _, s in L]; out = []
    for i in range(len(L)):
        for j in range(i + 1, len(L)):
            a, b = B[i], B[j]
            if a.xmax < b.xmin or b.xmax < a.xmin or a.ymax < b.ymin or b.ymax < a.ymin or a.zmax < b.zmin or b.zmax < a.zmin: continue
            v = sum(x.Volume() for x in L[i][1].intersect(L[j][1]).vals() if hasattr(x, "Volume")) / 1000
            if v > tol: out.append((L[i][0], L[j][0], round(v, 1)))
    return out

if __name__ == "__main__":
    f = f"{OUT}/properties.json"; props = json.load(open(f)) if os.path.exists(f) else {}
    for n in sys.argv[1:] or ALL:
        _, props[n] = build(n); print(n, props[n]["size_mm"], {k: v for k, v in props[n].items() if k in ("brimful_l", "body_kg")}, clashes(_), flush=True)
    json.dump(props, open(f, "w"), indent=1)
