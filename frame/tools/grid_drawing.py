#!/usr/bin/env python3
"""Raster van flipdot-panelen (2 kolommen x 4 rijen), Inkscape-SVG in mm."""

COLS, ROWS = 2, 4
W, H = 488.5, 244.25
D, R, M4 = 9.5, 4.75, 4.0
OUT_X, OUT_Y = 451.5, 207.5          # buitenmaat bussen horizontaal / verticaal
PAIR = [76.25, 91.5]
SPAN = OUT_X - D
CC = PAIR + [SPAN - 2 * sum(PAIR)] + PAIR[::-1]
X0 = (W - SPAN) / 2
xs = [X0]
for c in CC:
    xs.append(xs[-1] + c)
Y0 = (H - (OUT_Y - D)) / 2
ys = [Y0, H - Y0]

PITCH, BH_W, MARGIN = 2.54, 8.25, 2.5
bh = lambda cols: cols * PITCH + 7.62
L17, L8 = bh(17), bh(8)
VR, VT = 48.0, 62.5
headers = [((W - L17) / 2, 125.0, L17, BH_W),            # 2x17: 125 van boven, 111 van onder
           (W - VR - BH_W, VT, BH_W, L8),
           (W - VR - BH_W, H - VT - L8, BH_W, L8)]

TW, TH = COLS * W, ROWS * H
OX, OY = 95.0, 95.0
PW, PH = OX + TW + 40, OY + TH + 160
FS = 6.0

def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")

def hdim(x1, x2, y, yref, label, fs=FS):
    return (f'<line x1="{x1}" y1="{yref}" x2="{x1}" y2="{y-2}" class="ext"/>'
            f'<line x1="{x2}" y1="{yref}" x2="{x2}" y2="{y-2}" class="ext"/>'
            f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" class="dim" marker-start="url(#arr)" marker-end="url(#arr)"/>'
            f'<text x="{(x1+x2)/2}" y="{y-2}" class="t" style="font-size:{fs}px" text-anchor="middle">{label}</text>')

def vdim(y1, y2, x, xref, label, fs=FS):
    cy = (y1 + y2) / 2
    return (f'<line x1="{xref}" y1="{y1}" x2="{x-2}" y2="{y1}" class="ext"/>'
            f'<line x1="{xref}" y1="{y2}" x2="{x-2}" y2="{y2}" class="ext"/>'
            f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" class="dim" marker-start="url(#arr)" marker-end="url(#arr)"/>'
            f'<text x="{x-2}" y="{cy}" class="t" style="font-size:{fs}px" text-anchor="middle" transform="rotate(-90 {x-2} {cy})">{label}</text>')

def layer(name, lid, body):
    return f'<g inkscape:groupmode="layer" inkscape:label="{name}" id="{lid}">\n{body}\n</g>'

panels, holes, conns = [], [], []
k = 0
for r in range(ROWS):
    for c in range(COLS):
        k += 1
        px, py = OX + c * W, OY + r * H
        panels.append(f'<g id="paneel_{k}"><rect x="{px}" y="{py}" width="{W}" height="{H}" class="outline"/>'
                      f'<text x="{px+W/2}" y="{py+H/2-14}" class="tp" text-anchor="middle">P{k}</text></g>')
        for j, y in enumerate(ys):
            for i, x in enumerate(xs):
                cx, cy = px + x, py + y
                holes.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" class="bus"/>'
                             f'<circle cx="{cx}" cy="{cy}" r="{M4/2}" class="hole"/>'
                             f'<path d="M {cx-7} {cy} H {cx+7} M {cx} {cy-7} V {cy+7}" class="center"/>')
        for (hx, hy, hw, hh) in headers:
            conns.append(f'<rect x="{px+hx-MARGIN}" y="{py+hy-MARGIN}" width="{hw+2*MARGIN}" height="{hh+2*MARGIN}" class="zone"/>'
                         f'<rect x="{px+hx}" y="{py+hy}" width="{hw}" height="{hh}" class="bh"/>')

dims = []
# hart-hart keten van alle bussen, horizontaal (boven)
gx = [c * W + x for c in range(COLS) for x in xs]
pts = [0] + gx + [TW]
for a, b in zip(pts[:-1], pts[1:]):
    dims.append(hdim(OX + a, OX + b, OY - 14, OY - 1, n(b - a), 5))
dims.append(hdim(OX, OX + W, OY - 32, OY - 1, n(W)))
dims.append(hdim(OX + W, OX + TW, OY - 32, OY - 1, n(W)))
dims.append(hdim(OX, OX + TW, OY - 50, OY - 1, n(TW)))
# verticaal (links)
gy = [r * H + y for r in range(ROWS) for y in ys]
pts = [0] + gy + [TH]
for a, b in zip(pts[:-1], pts[1:]):
    dims.append(vdim(OY + a, OY + b, OX - 14, OX - 1, n(b - a), 5))
for r in range(ROWS):
    dims.append(vdim(OY + r * H, OY + (r + 1) * H, OX - 32, OX - 1, n(H)))
dims.append(vdim(OY, OY + TH, OX - 50, OX - 1, n(TH)))


# ---------------- FRAME (2 lagen) ----------------
import sys
FRAME = "--frame" in sys.argv
frame, fdims = [], []
if FRAME:
    T_ED, T_SEAM, ST_W = 44.0, 69.0, 44.0
    rails = [(0, T_ED)] + [(r * H - T_SEAM / 2, T_SEAM) for r in range(1, ROWS)] + [(TH - T_ED, T_ED)]
    stiles = [c * W + x for c in range(COLS) for x in (145.0, 344.0)]
    TB = 18.0                # boven- en onderlat 18x18 in laag 2
    # laag 2: staanders (achter de regels)
    for sx in stiles:
        frame.append(f'<rect x="{OX+sx-ST_W/2}" y="{OY+TB}" width="{ST_W}" height="{TH-2*TB}" class="stile"/>')
    # randlatten: 36 diep x 18 breed (2x 18x18 verlijmd), tegen de kopse kanten van de regels
    EDGE_W = 18.0
    for ex in (0.0, TW - EDGE_W):
        frame.append(f'<rect x="{OX+ex}" y="{OY}" width="{EDGE_W}" height="{TH}" class="stile edge"/>')
    # laag 1: regels tegen de panelen
    for (ry, rw) in rails:
        frame.append(f'<rect x="{OX+EDGE_W}" y="{OY+ry}" width="{TW-2*EDGE_W}" height="{rw}" class="rail"/>')
    # boven- en onderlat: 18x18, laag 2, tussen de randlatten
    for ty in (0.0, TH - TB):
        frame.append(f'<rect x="{OX+EDGE_W}" y="{OY+ty}" width="{TW-2*EDGE_W}" height="{TB}" class="stile edge"/>')
    # schroeven
    for r in range(ROWS):
        for c in range(COLS):
            for y in ys:
                for i, x in enumerate(xs):
                    skip = (c == 0 and i == 0) or (c == COLS - 1 and i == 5)
                    csk = (r == 0 and y == ys[0]) or (r == ROWS - 1 and y == ys[1])
                    cls = "noscrew" if skip else ("csk" if csk else "screw")
                    frame.append(f'<circle cx="{OX+c*W+x}" cy="{OY+r*H+y}" r="3.5" class="{cls}"/>')
    # maten staanders (onder)
    pts = [0, EDGE_W] + [p for sx in stiles for p in (sx - ST_W/2, sx + ST_W/2)] + [TW - EDGE_W, TW]
    for a, b in zip(pts[:-1], pts[1:]):
        fdims.append(hdim(OX + a, OX + b, OY + TH + 14, OY + TH + 1, n(b - a), 5).replace('y="' + str(OY+TH+14-2) + '"', 'y="' + str(OY+TH+14+6) + '"'))
    # maten regels (rechts)
    rx = OX + TW + 16
    for (ry, rw) in rails:
        fdims.append(vdim(OY + ry, OY + ry + rw, rx, OX + TW + 1, n(rw), 5))
    PH_EXTRA = 20

ny = OY + TH + (40 if FRAME else 20)
notes = [
    f"RASTER FLIPDOT-PANELEN — {COLS} × {ROWS} panelen, strak tegen elkaar — maten in mm, schaal 1:1",
    f"Totaal {n(TW)} × {n(TH)}. Per paneel {n(W)} × {n(H)}, 12 montagebussen Ø9,5 / M4, 3 box headers (2×17 midden, 2×8 rechts).",
    f"Maatketens boven en links: hart-hart van alle montagebussen. Over de naad: {n(2*X0)} horizontaal, {n(2*ys[0])} verticaal.",
    f"{COLS*ROWS*12} montagegaten in totaal. Detailmaten per paneel: zie panel.svg.",
]
if FRAME:
    notes[0] = notes[0].replace("RASTER", "FRAME + RASTER")
    notes += [
        "ACHTERAANZICHT (kant met bussen en connectoren).",
        f"Laag 1 (tegen panelen, liggend): 2× 18×44 rand-regels en 3× 18×69 naad-regels, alle {n(TW-36)} lang ({n(TW)} − 2×18).",
        f"Laag 2 (achter laag 1, staand): 4× 18×44 staanders, {n(TH-36)} lang, op 145 en 344 vanaf linkerkant van elke paneelkolom. Kruisingen lijmen + 2 schroeven.",
        f"Boven- en onderlat: 18×18, {n(TW-36)} lang, in laag 2 op de rand-regel; staanders stoten ertegen. Lijm + 3,5×30 in de regel, 4×50 in elke staander en randlat.",
        f"Randlatten links en rechts: 18 breed × 36 diep (2× 18×18 verlijmd), {n(TH)} lang, tegen de kopse kanten van de regels; lijm + 2× 4×50 per regel, voorboren.",
        "Bouten: per paneel per rij bus 1, 3, 4, 6 — behalve aan de buitenranden: daar bus 2 i.p.v. 1 (links) en 5 i.p.v. 6 (rechts). Open rondje = niet gebruiken.",
        f"Bovenste en onderste busrij (wit rondje): VERZONKEN M4-bout zonder sluitring, kop verzonken in de regel; de boven-/onderlat zit {n(ys[0]-18)} mm van het boutmidden.",
        "Bevestiging paneel: M4 bout door de regel (voorboren 4,5) in de bus, met sluitring. Lengte = 18 + insteekdiepte bus (meten!).",
    ]
notes_svg = "\n".join(f'<text x="{OX}" y="{ny + i*10}" class="{"tb" if i == 0 else "t"}">{s}</text>'
                      for i, s in enumerate(notes))

svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
     xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
     width="{PW}mm" height="{PH}mm" viewBox="0 0 {PW} {PH}">
<sodipodi:namedview id="nv" inkscape:document-units="mm" units="mm" pagecolor="#ffffff"/>
<defs>
  <marker id="arr" viewBox="-4 -2 8 4" markerWidth="8" markerHeight="4" orient="auto-start-reverse" markerUnits="userSpaceOnUse">
    <path d="M -4 -1.2 L 0 0 L -4 1.2 z" fill="#1a56b0"/>
  </marker>
  <style>
    .outline {{ fill:#f4f4f4; stroke:#000; stroke-width:0.6 }}
    .bus {{ fill:#fff; stroke:#000; stroke-width:0.35 }}
    .hole {{ fill:#888; stroke:#000; stroke-width:0.25 }}
    .center {{ stroke:#c0392b; stroke-width:0.2; fill:none }}
    .dim {{ stroke:#1a56b0; stroke-width:0.25; fill:none }}
    .ext {{ stroke:#1a56b0; stroke-width:0.15; fill:none }}
    .zone {{ fill:#fde9c8; stroke:#d4810b; stroke-width:0.3; stroke-dasharray:2,1 }}
    .bh {{ fill:none; stroke:#000; stroke-width:0.3 }}
    .rail {{ fill:#c8935a; fill-opacity:0.55; stroke:#7a4a1c; stroke-width:0.4 }}
    .stile {{ fill:#a8692e; fill-opacity:0.55; stroke:#5c3510; stroke-width:0.4 }}
    .edge {{ fill:#7a4a1c; fill-opacity:0.6 }}
    .noscrew {{ fill:none; stroke:#333; stroke-width:0.5; stroke-dasharray:1,1 }}
    .csk {{ fill:#fff; stroke:#333; stroke-width:0.6 }}
    .screw {{ fill:#333; stroke:#fff; stroke-width:0.4 }}
    .t {{ font-family:sans-serif; font-size:{FS}px; fill:#1a56b0 }}
    .tp {{ font-family:sans-serif; font-size:24px; font-weight:bold; fill:#bbb }}
    .tb {{ font-family:sans-serif; font-size:8px; font-weight:bold; fill:#000 }}
  </style>
</defs>
{layer("Panelen", "l_panelen", chr(10).join(panels))}
{layer("Montagebussen", "l_bussen", chr(10).join(holes))}
{layer("Connectoren", "l_connectoren", chr(10).join(conns))}
{layer("Frame", "l_frame", chr(10).join(frame))}
{layer("Maatvoering", "l_maten", chr(10).join(dims + fdims))}
{layer("Titel en notities", "l_titel", notes_svg)}
</svg>
'''
open("frame_2x4.svg" if FRAME else "grid_2x4.svg", "w").write(svg)
