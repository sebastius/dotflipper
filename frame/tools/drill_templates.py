#!/usr/bin/env python3
"""Boormallen 1:1 voor de latten van het flipdot-frame.

Maakt A4-pagina's (liggend) met stroken van 250 mm die je uitknipt en aan elkaar plakt,
plus een voorblad met instructies en maatlijst. Uitvoer: drill_templates.pdf (via rsvg-convert).
Alle maten in mm; posities 'vanaf begin' = vanaf de kopse kant aan de linkerkant (gezien van achteren),
of de bovenkant bij staanders en randlatten.
"""
import os, subprocess, tempfile

# ---- frame-geometrie (zelfde als grid_drawing.py / frame_stl.py) ----
W, H, COLS, ROWS = 488.5, 244.25, 2, 4
TW, TH = COLS * W, ROWS * H
D, R = 9.5, 4.75
OUT_X, OUT_Y = 451.5, 207.5
PAIR = [76.25, 91.5]
SPAN = OUT_X - D
CC = PAIR + [SPAN - 2 * sum(PAIR)] + PAIR[::-1]
X0 = (W - SPAN) / 2
xs = [X0]
for c in CC:
    xs.append(xs[-1] + c)
Y0 = (H - (OUT_Y - D)) / 2                      # busrij vanaf boven-/onderkant paneel
T, EDGE, SW, TB = 18.0, 18.0, 44.0, 18.0
SEAM_W, EDGE_RAIL_W = 69.0, 44.0
STILE_X = [c * W + x for c in range(COLS) for x in (145.0, 344.0)]
RAILS = [(0.0, EDGE_RAIL_W)] + [(r * H - SEAM_W / 2, SEAM_W) for r in range(1, ROWS)] + [(TH - EDGE_RAIL_W, EDGE_RAIL_W)]
L_IN = TW - 2 * EDGE                            # 941: regels, staanders, boven-/onderlat
L_EDGE = TH                                     # 977: randlatten

# gebruikte bussen: 1,3,4,6, maar aan de buitenranden 2 i.p.v. 1 en 5 i.p.v. 6
bolt_x = []
for c in range(COLS):
    idx = [1 if c == 0 else 0, 2, 3, 4 if c == COLS - 1 else 5]
    bolt_x += [c * W + xs[i] for i in idx]
U_BOLT = [x - EDGE for x in bolt_x]             # vanaf begin van de regel

def mid_gaps(L, blocks, per_gap):
    """schroefposities midden in de vrije stukken tussen blokken (u-bereiken)."""
    edges = [0.0] + [p for a, b in blocks for p in (a, b)] + [L]
    out = []
    for a, b, k in zip(edges[::2], edges[1::2], per_gap):
        for j in range(k):
            out.append(a + (b - a) * (j + 1) / (k + 1))
    return out

stile_u = [x - EDGE for x in STILE_X]           # middens staanders in regel-/latcoördinaten
stile_blocks = [(u - SW / 2, u + SW / 2) for u in stile_u]

# ---- mallen ----
# feature: (u, v, soort, label); v gemeten vanaf de bovenrand van de mal
templates = []

templates.append(dict(
    key="A", name="Randregel 18×44", count=2, L=L_IN, bands=[(EDGE_RAIL_W, "")],
    top="BUITENKANT FRAME (boven- of onderrand)", bottom="binnenkant",
    feats=[(u, Y0, "csk", None) for u in U_BOLT],
    note=f"Ø4,5 door, aan de ACHTERKANT verzinken voor M4 verzonken kop. Gat op {Y0:.3f}".rstrip("0").rstrip(".").replace(".", ",") + " van de buitenrand."))

sv = (SEAM_W - 2 * Y0) / 2
templates.append(dict(
    key="B", name="Naadregel 18×69", count=3, L=L_IN, bands=[(SEAM_W, "")],
    top="rand naar paneel erboven", bottom="rand naar paneel eronder",
    feats=[(u, v, "bolt", None) for u in U_BOLT for v in (sv, SEAM_W - sv)],
    note="Ø4,5 door. Twee rijen, elk " + f"{sv:g}".replace(".", ",") + " mm van de rand."))

# staander: kruisingen met regels (lengte loopt van boven naar beneden)
zones = []
for y, w in RAILS:
    a, b = max(y, TB) - TB, min(y + w, TH - TB) - TB
    zones.append((a, b))
templates.append(dict(
    key="C", name="Staander 18×44", count=4, L=L_IN, bands=[(SW, "")],
    top="", bottom="", zones=[(a, b, "regel") for a, b in zones],
    feats=[((a + b) / 2, v, "screw", None) for a, b in zones for v in (11.0, 33.0)],
    note="Voorboren Ø2,5 vanaf de achterkant; 3,5×30 + lijm. Begin = bovenkant (tegen de bovenlat)."))

strip_screws = mid_gaps(L_IN, stile_blocks, [1, 1, 0, 1, 1])
strip_screws += [L_IN / 2 - 50.5, L_IN / 2 + 50.5]   # middenvak: 2 schroeven, vrij van de naad
strip_screws.sort()
templates.append(dict(
    key="D", name="Boven-/onderlat 18×18", count=2, L=L_IN,
    bands=[(TB, "ACHTERKANT: 3,5×30 in regel"), (TB, "BUITENKANT: 4×50 in staander")],
    top="", bottom="", zones2=[(a, b, 1) for a, b in stile_blocks],
    feats=[(u, TB / 2, "screw", None) for u in strip_screws] + [(u, TB + TB / 2, "screw3", None) for u in stile_u],
    note="Twee zijden van dezelfde lat. Achterkant Ø2,5 voorboren; buitenkant Ø3 voorboren en verzinken."))

edge_feats = []
for y, w in RAILS:
    off = 11.0 if w < 50 else 17.0
    edge_feats += [(y + off, T / 2, "screw3", None), (y + w - off, T / 2, "screw3", None)]
edge_feats += [(TB / 2, T + T / 2, "screw3", None), (TH - TB / 2, T + T / 2, "screw3", None)]
templates.append(dict(
    key="E", name="Randlat 18×36 (2× 18×18)", count=2, L=L_EDGE,
    bands=[(T, "PANEELKANT: in kop van regel"), (T, "ACHTERKANT: in kop boven-/onderlat")],
    top="", bottom="", zones=[(y, y + w, "regel") for y, w in RAILS],
    feats=edge_feats,
    note="Op de zijkant van 36. Ø3 voorboren en verzinken; 4×50 + lijm. Begin = bovenkant."))

# ---- tekenen ----
PW, PH, M = 297.0, 210.0, 12.0
SEG, TAB = 250.0, 12.0
FONT = "font-family:Inter,DejaVu Sans,sans-serif"

def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")

def svg_page(body, num, total):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{PW}mm" height="{PH}mm" viewBox="0 0 {PW} {PH}">
<style>
.t{{{FONT};font-size:3px;fill:#222}} .ts{{{FONT};font-size:2.4px;fill:#555}} .tb{{{FONT};font-size:4.2px;font-weight:bold;fill:#111}}
.lath{{fill:#fff;stroke:#000;stroke-width:0.3}} .tab{{fill:#e9e9e9;stroke:#777;stroke-width:0.25;stroke-dasharray:1.2,0.8}}
.zone{{fill:#f3dcc0;stroke:none}} .tick{{stroke:#000;stroke-width:0.15}} .reg{{stroke:#d00;stroke-width:0.35}}
.hole{{fill:none;stroke:#000;stroke-width:0.25}} .cross{{stroke:#000;stroke-width:0.18}} .csk{{fill:none;stroke:#000;stroke-width:0.2;stroke-dasharray:0.8,0.5}}
</style>
{body}
<text x="{PW-M}" y="{PH-6}" class="ts" text-anchor="end">Flipdot frame boormallen — pagina {num}/{total} — afdrukken op 100% (werkelijke grootte)</text>
</svg>'''

def calib(x, y):
    g = [f'<line x1="{x}" y1="{y}" x2="{x+100}" y2="{y}" stroke="#000" stroke-width="0.4"/>']
    for i in range(0, 101, 10):
        h = 3 if i % 50 == 0 else 1.8
        g.append(f'<line x1="{x+i}" y1="{y}" x2="{x+i}" y2="{y-h}" class="tick"/>')
    g.append(f'<text x="{x+102}" y="{y}" class="ts">← moet precies 100 mm zijn</text>')
    return "\n".join(g)

def mark(kind, x, y):
    c = [f'<line x1="{x-3}" y1="{y}" x2="{x+3}" y2="{y}" class="cross"/>',
         f'<line x1="{x}" y1="{y-3}" x2="{x}" y2="{y+3}" class="cross"/>']
    if kind in ("bolt", "csk"):
        c.append(f'<circle cx="{x}" cy="{y}" r="2.25" class="hole"/>')
    if kind == "csk":
        c.append(f'<circle cx="{x}" cy="{y}" r="4.2" class="csk"/>')
    if kind == "screw":
        c.append(f'<circle cx="{x}" cy="{y}" r="1.25" class="hole"/>')
    if kind == "screw3":
        c.append(f'<circle cx="{x}" cy="{y}" r="1.5" class="hole"/><circle cx="{x}" cy="{y}" r="3.5" class="csk"/>')
    c.append(f'<circle cx="{x}" cy="{y}" r="0.3" fill="#000"/>')
    return "".join(c)

def strip(tp, k, nseg, ox, oy):
    """één strook: u-bereik [k*SEG, min(L,(k+1)*SEG)] + lipje."""
    L = tp["L"]; wd = sum(b[0] for b in tp["bands"])
    u0, u1 = k * SEG, min(L, (k + 1) * SEG)
    last = u1 >= L
    utab = u1 if last else min(L, u1 + TAB)
    cid = f"c{tp['key']}{k}"
    X = lambda u: ox + (u - u0)
    top = f'  <tspan class="ts">bovenrand mal = {tp["top"]}</tspan>' if tp.get("top") else ""
    g = [f'<text x="{ox}" y="{oy-4.5}" class="tb">{tp["key"]}{k+1}/{nseg}  {tp["name"]}  ({tp["count"]}×, {n(L)} lang){top}</text>']
    g.append(f'<clipPath id="{cid}"><rect x="{X(u0)}" y="{oy}" width="{utab-u0}" height="{wd}"/></clipPath>')
    g.append(f'<rect x="{X(u0)}" y="{oy}" width="{u1-u0}" height="{wd}" class="lath"/>')
    if not last:
        g.append(f'<rect x="{X(u1)}" y="{oy}" width="{utab-u1}" height="{wd}" class="tab"/>')
    inner = []
    for a, b, lab in tp.get("zones", []):
        inner.append(f'<rect x="{X(a)}" y="{oy}" width="{b-a}" height="{wd}" class="zone"/>')
        if u0 <= (a + b) / 2 <= u1:
            inner.append(f'<text x="{X((a+b)/2)}" y="{oy+wd-1}" class="ts" text-anchor="middle">{lab}</text>')
    for a, b, band in tp.get("zones2", []):
        y0 = oy + sum(bb[0] for bb in tp["bands"][:band])
        inner.append(f'<rect x="{X(a)}" y="{y0}" width="{b-a}" height="{tp["bands"][band][0]}" class="zone"/>')
    yb = oy
    for i, (bh, lab) in enumerate(tp["bands"]):
        if i:
            inner.append(f'<line x1="{X(u0)}" y1="{yb}" x2="{X(utab)}" y2="{yb}" stroke="#000" stroke-width="0.25" stroke-dasharray="2,1"/>')
        if lab:
            inner.append(f'<text x="{X(u0)+1.5}" y="{yb+3.2}" class="ts">{lab}</text>')
        yb += bh
    for u, v, kind, _ in tp["feats"]:
        inner.append(mark(kind, X(u), oy + v))
    g.append(f'<g clip-path="url(#{cid})">{"".join(inner)}</g>')
    # maatgetallen van de gaten (alleen in eigen bereik)
    lastx, lift = -99, 0
    for u in sorted({round(u, 2) for u, v, kind, _ in tp["feats"] if u0 <= u <= u1}):
        lift = 3.3 if (X(u) - lastx < 10 and lift == 0) else 0
        anchor = "start" if X(u) - ox < 4 else "middle"
        g.append(f'<text x="{X(u)}" y="{oy-1-lift}" class="t" text-anchor="{anchor}">{n(u)}</text>')
        lastx = X(u)
    # liniaal onder de lat
    yr = oy + wd
    u = int(u0 // 10 * 10)
    while u <= utab + 0.01:
        if u >= u0:
            h = 3 if u % 50 == 0 else 1.6
            g.append(f'<line x1="{X(u)}" y1="{yr}" x2="{X(u)}" y2="{yr+h}" class="tick"/>')
            if u % 50 == 0 and u <= u1:
                g.append(f'<text x="{X(u)}" y="{yr+6}" class="ts" text-anchor="middle">{u}</text>')
        u += 10
    # begin/eind en uitlijnstrepen
    if k == 0:
        g.append(f'<line x1="{X(0)}" y1="{oy-3}" x2="{X(0)}" y2="{yr+3}" stroke="#000" stroke-width="0.8"/>')
        g.append(f'<text x="{X(0)+1}" y="{yr+9.5}" class="ts">◀ BEGIN: gelijk met kopse kant</text>')
    else:
        g.append(f'<line x1="{X(u0)}" y1="{oy-2}" x2="{X(u0)}" y2="{yr+2}" class="reg"/>')
        g.append(f'<text x="{X(u0)+1}" y="{yr+9.5}" class="ts">✂ hier knippen, op rode streep {n(u0)} van {tp["key"]}{k} leggen</text>')
    if last:
        g.append(f'<line x1="{X(L)}" y1="{oy-3}" x2="{X(L)}" y2="{yr+3}" stroke="#000" stroke-width="0.8"/>')
        g.append(f'<text x="{X(L)-1}" y="{yr+9.5}" class="ts" text-anchor="end">EIND ({n(L)}) ▶</text>')
    else:
        g.append(f'<line x1="{X(u1)}" y1="{oy-2}" x2="{X(u1)}" y2="{yr+2}" class="reg"/>')
        g.append(f'<text x="{X(u1)-1}" y="{yr+9.5}" class="ts" text-anchor="end">grijs lipje: hier komt {tp["key"]}{k+2} overheen ▶</text>')
    return "\n".join(g), wd + 22

def cover(total):
    rows = []
    y = 40
    for tp in templates:
        us = sorted({round(u, 2) for u, v, kind, _ in tp["feats"]})
        rows.append(f'<text x="{M}" y="{y}" class="tb">{tp["key"]}  {tp["name"]} — {tp["count"]}× — {n(tp["L"])} lang</text>')
        rows.append(f'<text x="{M+6}" y="{y+5}" class="t">{tp["note"]}</text>')
        rows.append(f'<text x="{M+6}" y="{y+10}" class="t">Vanaf begin: {" · ".join(n(u) for u in us)}</text>')
        y += 19
    intro = [
        "Zo gebruik je de mallen",
        "1. Druk af op 100% / werkelijke grootte (geen 'passend maken'). Controleer de schaalstreep hieronder: precies 100 mm.",
        "2. Knip de stroken uit langs de lat-omtrek. Plak strook 2 over het grijze lipje van strook 1, rode strepen precies op elkaar, enz.",
        "3. Leg de mal met BEGIN gelijk aan de (haaks gezaagde) kopse kant, plak vast met schilderstape en prik elk kruis aan met een priem.",
        "4. Boor één lat per type en controleer die tegen een paneel vóór je de rest boort. Daarna kun je die lat ook als mal gebruiken.",
        "Begin = linkerkant gezien van achteren (regels, boven-/onderlat) of bovenkant (staanders, randlatten). De gatenpatronen zijn symmetrisch.",
    ]
    body = [f'<text x="{M}" y="18" class="tb" style="font-size:6.5px">Boormallen flipdot-frame (977 × 977)</text>']
    for i, t in enumerate(intro):
        body.append(f'<text x="{M}" y="{y+8+i*5.2}" class="{"tb" if i == 0 else "t"}">{t}</text>')
    body.append(f'<text x="{M}" y="27" class="t">Paneel {n(W)} × {n(H)}; bussen buitenom {n(OUT_X)} × {n(OUT_Y)}. Maten in mm vanaf het begin van de lat.</text>')
    body += rows
    body.append(calib(M, PH - 16))
    return svg_page("\n".join(body), 1, total)

# stroken over pagina's verdelen
blocks = []
for tp in templates:
    nseg = int(-(-tp["L"] // SEG))
    for k in range(nseg):
        blocks.append((tp, k, nseg))

TOP0, BLOCK = 4.0, 20.0
pages, cur, y = [], [], TOP0
for tp, k, nseg in blocks:
    wd = sum(b[0] for b in tp["bands"]) + BLOCK
    if y + wd > PH - 10 and cur:
        pages.append(cur); cur, y = [], TOP0
    cur.append((tp, k, nseg, y)); y += wd
if cur:
    pages.append(cur)

total = len(pages) + 1
svgs = [cover(total)]
for i, pg in enumerate(pages):
    body = [calib(M, PH - 6)]
    for tp, k, nseg, oy in pg:
        s, _ = strip(tp, k, nseg, M + 6, oy + 6)
        body.append(s)
    svgs.append(svg_page("\n".join(body), i + 2, total))

tmp = tempfile.mkdtemp()
files = []
for i, s in enumerate(svgs):
    f = os.path.join(tmp, f"p{i:02d}.svg"); open(f, "w").write(s); files.append(f)
subprocess.run(["rsvg-convert", "-f", "pdf", "-o", "drill_templates.pdf", *files], check=True)
print(f"{total} pagina's -> drill_templates.pdf")
for tp in templates:
    print(tp["key"], tp["name"], sorted({round(u, 2) for u, v, kd, _ in tp["feats"]}))
