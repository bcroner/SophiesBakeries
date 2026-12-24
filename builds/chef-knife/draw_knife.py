#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Draw SB-KNF-01 on three A3 sheets at 1:1.   python3 builds/chef-knife/draw_knife.py   (run build_knife.py first)"""
import json, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import build_knife as k
P, OUT = k.P, k.OUT; R = json.load(open(f"{OUT}/results.json")); W, HT = 420, 297; MM = 1 / 25.4
plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42}); LW = .9

class Sheet:
    def __init__(s, n, title):
        s.f = plt.figure(figsize=(W * MM, HT * MM)); s.a = s.f.add_axes([0, 0, 1, 1]); s.a.set_xlim(0, W); s.a.set_ylim(0, HT); s.a.axis("off")
        s.line([(8, 8), (W-8, 8), (W-8, HT-8), (8, HT-8), (8, 8)], 1.2); s.line([(250, 8), (250, 32), (W-8, 32)], .8)
        s.txt(254, 26, f"{P['part']}  {P['name']}", 11, weight="bold"); s.txt(254, 19.5, title, 9); s.txt(254, 13, f"Rev {P['revision']}   Sheet {n} of 3   A3   mm   AGPL-3.0-or-later   SophiesBakeries", 7.5)
    def line(s, pts, lw=LW, c="k", ls="-"): s.a.plot(*zip(*pts), color=c, lw=lw, ls=ls, solid_joinstyle="round", dash_capstyle="butt")
    def txt(s, x, y, t, fs=7.5, ha="left", va="center", rot=0, **kw): s.a.text(x, y, t, fontsize=fs, ha=ha, va=va, rotation=rot, bbox=dict(fc="w", ec="none", pad=.6) if kw.pop("bg", False) else None, **kw)
    def arrow(s, p, q): s.a.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>,head_width=.12,head_length=.35", lw=.5, color="k", shrinkA=0, shrinkB=0))
    def hdim(s, x0, x1, y, t, f0=None, f1=None):
        for x, f in ((x0, f0), (x1, f1)):
            if f is not None: s.line([(x, f + (1.5 if y > f else -1.5)), (x, y + (1.5 if y > f else -1.5))], .35)
        s.arrow(((x0+x1)/2, y), (x0, y)); s.arrow(((x0+x1)/2, y), (x1, y)); s.txt((x0+x1)/2, y, t, ha="center", bg=True)
    def vdim(s, y0, y1, x, t, f0=None, f1=None):
        for y, f in ((y0, f0), (y1, f1)):
            if f is not None: s.line([(f + (1.5 if x > f else -1.5), y), (x + (1.5 if x > f else -1.5), y)], .35)
        s.arrow((x, (y0+y1)/2), (x, y0)); s.arrow((x, (y0+y1)/2), (x, y1)); s.txt(x, (y0+y1)/2, t, ha="center", rot=90, bg=True)
    def note(s, p, q, t, ha="left"): s.arrow(q, p); s.txt(q[0] + (1 if ha == "left" else -1), q[1], t, ha=ha, bg=True)
    def table(s, x, y, cols, rows, widths, h=5.2, fs=7):
        for j, r in enumerate([cols] + rows):
            cx = x
            for c, w in zip(r, widths): s.txt(cx + 1.2, y - j*h - h/2, str(c), fs, weight="bold" if j == 0 else "normal"); cx += w
            s.line([(x, y - (j+1)*h), (x + sum(widths), y - (j+1)*h)], .7 if j == 0 else .25)
        s.line([(x, y), (x + sum(widths), y)], .7)

def face_loops(shape, sel="<Y"):
    f = shape.faces(sel).val(); out = []
    for w in [f.outerWire()] + f.innerWires():
        left = []
        for e in w.Edges():
            n = 2 if e.geomType() == "LINE" else 80; left.append([(q.x, q.z) for q in (e.positionAt(i / (n - 1)) for i in range(n))])
        pts = left.pop(0)
        while left:                                          # chain segments end to end
            i, rev = min(((i, r) for i in range(len(left)) for r in (0, 1)), key=lambda c: math.dist(pts[-1], left[c[0]][-c[1]]))
            q = left.pop(i); q = q[::-1] if rev else q; assert math.dist(pts[-1], q[0]) < .01, "outline has a gap"; pts += q
        assert math.dist(pts[-1], pts[0]) < .01, "outline is open"; out.append(pts)
    return out
def holes(s, ox, oy, lab=True):
    for x, z in P["pins"]: s.line([(ox+x-4.5, oy+z), (ox+x+4.5, oy+z)], .3); s.line([(ox+x, oy+z-4.5), (ox+x, oy+z+4.5)], .3)

def sheet1():
    s = Sheet(1, "BLANK: cut from 2.5 mm sheet. Print at 100% as a template"); ox, oy = 150, 175; T = lambda p: (ox + p[0], oy + p[1])
    for l in face_loops(k.blank()): s.line([T(p) for p in l], 1.3)
    holes(s, ox, oy); bx = P["butt_x"]; tx, tz = P["tip"]; g = lambda x: ox + x; v = lambda z: oy + z
    s.hdim(g(bx), g(tx), v(-26), f"{tx - bx}  overall", v(20), v(tz)); s.hdim(g(0), g(tx), v(-13), f"{tx} ±0.5  blade", v(0), v(tz)); s.hdim(g(bx), g(0), v(-13), f"{-bx}", v(20), v(0))
    s.vdim(v(0), v(P["heel_h"]), g(-131), "48 ±0.3", g(0), g(-60)); s.vdim(v(0), v(tz), g(tx + 14), "26 ±0.5", g(10), g(tx))
    for i, (x, z) in enumerate(P["pins"]): s.hdim(g(x), g(0), v(56 + 8*i), f"{-x} ±0.1", v(z), v(48))
    s.hdim(g(0), g(P["spine_flat_to_x"]), v(56), "60 straight", v(48), v(48))
    s.note((g(130), v(k.spine_z(130))), (g(142), v(56)), f"spine arc R{R['spine_r']:.1f}, tangent at 60"); s.note((g(75), v(k.edge_z(75))), (g(58), v(14)), "edge arc 1: R1600, tangent to the board at the heel", )
    s.note((g(150), v(k.edge_z(150))), (g(118), v(24)), f"edge arc 2: R{R['edge_r2']:.1f}, joins arc 1 at x 110, z {R['edge_join_z']:.2f}"); s.note((g(-1.5), v(20.3)), (g(14), v(36)), "R6. Keep this corner smooth: no notch"); s.note((g(-26), v(34)), (g(-60), v(8)), "3 × Ø5.1 +0.1/0", "right")
    s.note((g(bx + 2), v(23)), (g(bx + 6), v(8)), "R7 both corners"); s.note((g(0), v(0)), (g(-14), v(-5.5)), "round heel corner R0.5 at the end", "right")
    s.table(16, 122, ["Hole or point", "x from heel", "z from edge line"], [["Front pin", -26, 34], ["Middle pin", -64, 32], ["Rear pin", -102, 32.5], ["Belly of handle", -62, 18.5], ["Handle front, lower", -14, 22], ["Butt, top / bottom corner", bx, "44 / 21"]], [42, 24, 30])
    s.table(130, 122, ["x", "edge z", "spine z", "height"], [[q["x"], f"{q['edge_z']:.2f}", f"{q['spine_z']:.2f}", f"{q['height']:.2f}"] for q in R["stations"]], [16, 20, 20, 20])
    for i, t in enumerate(["1. Material X50CrMoV15 (1.4116), annealed, 2.5 ±0.1.", "2. Profile tolerance ±0.3 unless shown.", "3. Laser, waterjet or saw. Remove all burnt edge.", "4. Drill or ream holes BEFORE heat treatment.", "5. Leave the edge square. Do not sharpen yet.", "6. z = 0 is the cutting-board line, touching the heel.", "7. blank.dxf governs if a print is unclear."]): s.txt(222, 118 - i * 6, t, 8)
    s.line([(16, 24), (116, 24)], 1); [s.line([(16 + i*10, 24), (16 + i*10, 27 if i % 5 else 29)], .7) for i in range(11)]; s.txt(16, 17, "PRINT CHECK: this bar must measure 100.0 mm. If not, use the DXF.", 8, weight="bold"); return s

def sheet2():
    s = Sheet(2, "GRINDING: flat from spine to edge, both faces alike"); ox, oy = 150, 215; g = lambda x: ox + x; v = lambda z: oy + z
    for l in face_loops(k.blank()): s.line([(g(a), v(b)) for a, b in l], 1.1)
    s.line([(g(P["plunge_x"]), v(22)), (g(P["plunge_x"]), v(48))], .7, "tab:blue", "--"); s.note((g(P["plunge_x"]), v(40)), (g(-22), v(56)), "grind fades out here, 8 behind the heel: smooth, no step", "right")
    for q in R["stations"][1:]: x = q["x"]; s.line([(g(x), v(q["edge_z"] - 3)), (g(x), v(q["spine_z"] + 3))], .35, "tab:red", "--"); s.txt(g(x), v(q["spine_z"] + 6), x, 7, ha="center", color="tab:red")
    s.txt(g(100), v(-12), "Stations: distance from the heel in mm", 8, ha="center", color="tab:red")
    s.table(16, 188, ["Station x", "Spine, rough", "Spine, final ±0.1", "10 above edge ±0.1", "Edge, rough", "Edge, final"], [[q["x"], f"{min(2.5, q['spine_t'] + .15):.2f}", f"{q['spine_t']:.2f}", f"{q['t_10mm_up']:.2f}" if q["x"] < 190 else "at spine", "0.80 ±0.05", "0.35 ±0.05"] for q in R["stations"]], [20, 24, 31, 34, 26, 26])
    s.txt(16, 131, "Rough = before heat treatment. Final = after heat treatment, before sharpening.", 7.5)
    cx, cy, K = 225, 60, 2.4                                                                              # section, 2.4:1 high, x10 wide so the taper shows
    q = R["stations"][2]; h, t, e = q["height"], q["spine_t"], .35; K2 = 10
    s.line([(cx - e/2*K2, cy), (cx + e/2*K2, cy), (cx + t/2*K2, cy + h*K), (cx - t/2*K2, cy + h*K), (cx - e/2*K2, cy)], 1.2); s.a.fill([cx - e/2*K2, cx + e/2*K2, cx + t/2*K2, cx - t/2*K2], [cy, cy, cy + h*K, cy + h*K], color=".88")
    s.line([(cx, cy - 5), (cx, cy + h*K + 5)], .3, "k", "-."); s.hdim(cx - t/2*K2, cx + t/2*K2, cy + h*K + 6, f"{t:.2f}", cy + h*K, cy + h*K); s.vdim(cy, cy + h*K, cx + 24, f"{h:.1f}", cx + 2, cx + t/2*K2); s.txt(cx, cy - 9, "0.35 at the edge", 7.5, ha="center"); s.txt(cx, cy + h*K + 15, "Section at x = 50\n(width ×10, height ×2.4)", 8, ha="center", weight="bold")
    bx, by, K = 335, 62, 40; bh = R["bevel_height"]; a = .35/2; top = by + 1.6*K
    s.line([(bx, by), (bx + a*K, by + bh*K), (bx + (a+.03)*K, top)], 1.2); s.line([(bx, by), (bx - a*K, by + bh*K), (bx - (a+.03)*K, top)], 1.2); s.line([(bx, by - 5), (bx, top + 4)], .3, "k", "-."); s.line([(bx - a*K, by + bh*K), (bx + a*K, by + bh*K)], .4, "k", ":")
    s.hdim(bx - a*K, bx + a*K, top - 8, "0.35", None, None); s.vdim(by, by + bh*K, bx + 26, f"{bh:.2f}", bx, bx + a*K); s.txt(bx - 12, by + 7, "15° ±1.5° each side", 7.5, ha="right"); s.txt(bx, top + 10, "Sharpened edge, 40:1", 8, ha="center", weight="bold")
    for i, t in enumerate(["1. Centre the edge: within 0.05 of the blade's mid-plane.", "2. Alternate faces every few passes to keep it straight.", "3. After heat treatment the blade must stay cool enough to hold bare-handed.", "4. Final finish: lines along or across the blade, 400 grit or finer.", "5. Break the spine edges R0.3 so they do not cut the hand."]): s.txt(16, 112 - i * 7, t, 8)
    return s

def sheet3():
    s = Sheet(3, "HANDLE AND ASSEMBLY"); ox, oy = 150, 215; g = lambda x: ox + x; v = lambda z: oy + z
    bl = face_loops(k.blank()); sc = face_loops(k.holes(k.slab(False, 1)))
    s.line([(g(a), v(b)) for a, b in bl[0]], 1.1); s.a.fill(*zip(*[(g(a), v(b)) for a, b in sc[0]]), color=".82"); s.line([(g(a), v(b)) for a, b in sc[0]], 1.2)
    for x, z in P["pins"]: s.a.add_patch(plt.Circle((g(x), v(z)), 2.5, fc="w", ec="k", lw=.9))
    s.hdim(g(-118), g(-10), v(56), "108", v(44), v(48)); s.hdim(g(-10), g(0), v(-8), "10", v(22), v(0)); s.note((g(-64), v(32)), (g(-74), v(3)), "3 pins Ø5, 304 stainless", "right")
    b = R["balance_x"]; s.line([(g(b), v(14)), (g(b), v(20))], .8, "tab:red"); s.txt(g(-3), v(10.5), f"balance point, {-b:.0f} behind the heel (calculated)", 7.5, ha="right", color="tab:red")
    y = 176; t = P["stock_t"]; c = P["scale_t"]; e = .5                                                     # top view
    s.line([(g(-118), y - t/2), (g(0), y - t/2)] + [(g(x), y - k.spine_t(x)/2) for x in range(0, 204, 7)] + [(g(203), y)] + [(g(x), y + k.spine_t(x)/2) for x in range(203, -1, -7)] + [(g(0), y + t/2), (g(-118), y + t/2), (g(-118), y - t/2)], .9)
    for sg in (1, -1): s.a.add_patch(plt.Rectangle((g(-118), y + (t/2 if sg > 0 else -t/2 - c)), 108, c, fc=".82", ec="k", lw=1.1))
    s.vdim(y - t/2 - c, y + t/2 + c, g(-126), "18.5 ±0.5", g(-118), g(-118)); s.vdim(y + t/2, y + t/2 + c, g(-1), "8", g(-10), g(-10)); s.txt(g(110), y - 7, "Top view", 8, ha="center", weight="bold")
    ax, ay = 60, 105; oy2 = ay - 34                                                                          # one scale, inside face
    for l in sc: s.line([(ax + 80 + a, oy2 + b) for a, b in l], 1.2)
    s.txt(ax + 16, oy2 + 56, "One scale (make 2, mirror pair), 1:1, seen from the outside", 8, ha="center", weight="bold")
    s.hdim(ax + 80 - 118, ax + 80 - 10, oy2 + 10, "108", oy2 + 21, oy2 + 21); s.note((ax + 80 - 10, oy2 + 35), (ax + 82, oy2 + 42), "finish this front face\nBEFORE gluing"); s.note((ax + 80 - 26, oy2 + 34), (ax + 82, oy2 + 30), "drill Ø5.1 through\nthe tang holes")
    s.txt(ax - 36, oy2 + 2, "Round all outer edges R4. Inside face flat within 0.05.", 7.5)
    s.table(200, 152, ["Finished check", "Accept"], [["Hardness, on the coupon", "55 to 57 HRC"], ["Straightness along the spine", "0.5 or better over the blade"], ["Edge at 15° each side", "±1.5°"], ["Edge touches the board", "rocks smoothly, no gap at the heel"], ["Gap, scale to tang", "0.05 feeler will not enter"], ["Scale and pins to tang", "flush, nothing catches a cotton swab"], ["Weight", f"{R['finished_g']:.0f} g ±25 g"], ["Balance", f"{-R['balance_x']:.0f} ±10 behind the heel"]], [62, 74], 6.2, 8)
    s.table(200, 88, ["Qty", "Part", "Material and size"], [[1, "Blade", "X50CrMoV15 (1.4116), 2.5 × 60 × 330"], [2, "Scale", "G10 glass-epoxy, 8 × 35 × 120"], [3, "Pin", "304 stainless rod, Ø5 × 22, trim flush"], ["-", "Glue", "Toughened two-part epoxy, slow-setting"], [1, "Test coupon", "Same sheet, 2.5 × 30 × 30"]], [12, 30, 94], 6.2, 8); return s

if __name__ == "__main__":
    with PdfPages(f"{OUT}/SB-KNF-01_drawings_A3.pdf") as pdf:
        for i, f in enumerate((sheet1, sheet2, sheet3), 1): s = f(); pdf.savefig(s.f); s.f.savefig(f"{OUT}/sheet{i}.png", dpi=130); plt.close(s.f)
