#!/usr/bin/env python3
"""Genereert montagetekening flipdot-paneel als Inkscape-SVG (eenheden: mm)."""

W, H = 488.5, 244.25        # paneel (nagemeten)
D = 9.5                      # diameter montagebus
R = D / 2
M4 = 4.0                     # schroefgat M4
OUT_X = 451.5                # buitenmaat bus 1 - bus 6 (gemeten)
OUT_Y = 207.5                # buitenmaat bovenste - onderste busrij (gemeten)
PAIR = [76.25, 91.5]         # hart-hart buitenste paren (buitenmaat 85,75 en 101 gemeten)
SPAN = OUT_X - D
CC = PAIR + [SPAN - 2 * sum(PAIR)] + PAIR[::-1]   # middelste paar sluit de totaalmaat
OUT = [c + D for c in CC]               # buitenmaat per buspaar
X0 = (W - SPAN) / 2                     # gatenpatroon gecentreerd
xs = [X0]
for c in CC:
    xs.append(xs[-1] + c)
Y0 = (H - (OUT_Y - D)) / 2
ys = [Y0, H - Y0]
EDGE_V = Y0 - R              # boven/onder tot rand bus

OX, OY = 45.0, 70.0          # paneel-oorsprong op het blad
PW, PH = 590.0, 405.0        # blad

def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")

FS = 4.0
parts = []
def add(s): parts.append(s)

def hdim(x1, x2, y, yref, label, above=True):
    """horizontale maatlijn op hoogte y, hulplijnen vanaf yref."""
    g = []
    ext = -2 if above else 2
    for x in (x1, x2):
        g.append(f'<line x1="{x}" y1="{yref}" x2="{x}" y2="{y+ext}" class="ext"/>')
    g.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" class="dim" '
             f'marker-start="url(#arr)" marker-end="url(#arr)"/>')
    ty = y - 1.5 if above else y + FS + 1
    g.append(f'<text x="{(x1+x2)/2}" y="{ty}" class="t" text-anchor="middle">{label}</text>')
    return "\n".join(g)

def vdim(y1, y2, x, xref, label):
    g = []
    for y in (y1, y2):
        g.append(f'<line x1="{xref}" y1="{y}" x2="{x-2}" y2="{y}" class="ext"/>')
    g.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" class="dim" '
             f'marker-start="url(#arr)" marker-end="url(#arr)"/>')
    cy = (y1 + y2) / 2
    g.append(f'<text x="{x-1.5}" y="{cy}" class="t" text-anchor="middle" '
             f'transform="rotate(-90 {x-1.5} {cy})">{label}</text>')
    return "\n".join(g)

L = lambda name, lid, body: (f'<g inkscape:groupmode="layer" inkscape:label="{name}" id="{lid}">\n'
                             f'{body}\n</g>')

# --- Paneel
panel = f'<rect x="{OX}" y="{OY}" width="{W}" height="{H}" class="outline"/>'
# hartlijnen paneel
panel += (f'\n<line x1="{OX+W/2}" y1="{OY-6}" x2="{OX+W/2}" y2="{OY+H+6}" class="center"/>'
          f'\n<line x1="{OX-6}" y1="{OY+H/2}" x2="{OX+W+6}" y2="{OY+H/2}" class="center"/>')

# --- Bussen
holes = []
for j, y in enumerate(ys):
    for i, x in enumerate(xs):
        cx, cy = OX + x, OY + y
        holes.append(
            f'<g id="bus_{j+1}_{i+1}">'
            f'<circle cx="{cx}" cy="{cy}" r="{R}" class="bus"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{M4/2}" class="hole"/>'
            f'<line x1="{cx-7}" y1="{cy}" x2="{cx+7}" y2="{cy}" class="center"/>'
            f'<line x1="{cx}" y1="{cy-7}" x2="{cx}" y2="{cy+7}" class="center"/>'
            f'</g>')
        if j == 0:
            holes.append(f'<text x="{cx}" y="{cy+R+5.5}" class="ts" text-anchor="middle">{i+1}</text>')

# --- Maatvoering
dims = []
top = OY + ys[0]
pts = [0] + xs + [W]
# keten hart-hart boven
yc = OY - 12
for a, b in zip(pts[:-1], pts[1:]):
    yref = OY if (a in (0, W) and b in (0, W)) else top
    dims.append(hdim(OX + a, OX + b, yc, OY - 1 if a == 0 or b == W else top - R - 1, n(b - a)))
# totaal breedte
dims.append(hdim(OX, OX + W, OY - 26, OY - 1, n(W)))
# hart-hart bus 1-6
dims.append(hdim(OX + xs[0], OX + xs[-1], OY + H + 14, OY + ys[1] + R + 1, f"{n(SPAN)} (hart 1–6)", above=False))
# buitenmaten (zoals gemeten) onder onderste rij
yb = OY + ys[1]
for i, o in enumerate(OUT):
    a = xs[i] - R; b = xs[i + 1] + R
    yy = OY + H + 26 + (i % 2) * 9
    dims.append(hdim(OX + a, OX + b, yy, yb + R + 1, f"{n(o)} buiten", above=False))
# verticaal links
vx = OX - 12
dims.append(vdim(OY, OY + ys[0], vx, OX - 1, n(ys[0])))
dims.append(vdim(OY + ys[0], OY + ys[1], vx, OX + xs[0] - R - 1, n(ys[1] - ys[0])))
dims.append(vdim(OY + ys[1], OY + H, vx, OX - 1, n(H - ys[1])))
dims.append(vdim(OY, OY + H, OX - 26, OX - 1, n(H)))
# rechts: 18 mm tot rand bus
dims.append(vdim(OY, OY + ys[0] - R, OX + W + 12, OX + W + 1, n(EDGE_V)))
# callout
c1x, c1y = OX + xs[1], OY + ys[0]
dims.append(f'<path d="M {c1x+3.5} {c1y+3.5} L {c1x+22} {c1y+22} L {c1x+60} {c1y+22}" class="dim" marker-start="url(#dot)"/>'
            f'<text x="{c1x+23}" y="{c1y+20.5}" class="t">12× montagebus Ø{n(D)}, draad M4</text>')

# --- Connectoren (box headers, raster 2,54)
PITCH = 2.54
def bh_len(cols):            # lengte standaard box header
    return cols * PITCH + 7.62
BH_W = 8.25                  # breedte box header (gemeten)
MARGIN = 2.5                 # extra ruimte rondom
conn = []
def header(x, y, w, h, label, lx, ly, anchor="start"):
    """x,y,w,h = werkelijke box header (paneelcoördinaten)."""
    g = [f'<rect x="{OX+x-MARGIN}" y="{OY+y-MARGIN}" width="{w+2*MARGIN}" height="{h+2*MARGIN}" class="zone"/>',
         f'<rect x="{OX+x}" y="{OY+y}" width="{w}" height="{h}" class="bh"/>']
    g.append(f'<text x="{OX+lx}" y="{OY+ly}" class="tc" text-anchor="{anchor}">{label}</text>')
    conn.append("\n".join(g))

# 2x17 horizontaal, gecentreerd
L17 = bh_len(17)
HDR_TOP, HDR_BOT = 125.0, 111.0    # 2x17: bovenkant/onderkant paneel tot rand header
hx, hy = (W - L17) / 2, HDR_TOP
header(hx, hy, L17, BH_W, f"box header 2×17 ({n(L17)} × {n(BH_W)})", W / 2, hy - MARGIN - 2.5, "middle")
# 2x8 verticaal, boven elkaar
L8 = bh_len(8)
VR, VT = 48.0, 62.5          # vanaf rechterkant tot rand box header
VX = W - VR - BH_W           # linkerrand box header
LX = VX - MARGIN - 2         # labels links van de header
header(VX, VT, BH_W, L8, "box header 2×8", LX, VT + L8 / 2 + 1.5, "end")
header(VX, H - VT - L8, BH_W, L8, "box header 2×8", LX, H - VT - L8 / 2 + 1.5, "end")
conn.append(f'<text x="{OX+LX}" y="{OY+VT+L8/2+6.5}" class="ts" text-anchor="end">{n(L8)} × {n(BH_W)}</text>')
# maatvoering connectoren (binnen het paneel)
dims.append(hdim(OX + VX + BH_W, OX + W, OY + VT - 8, OY + VT - 1, n(VR)))
dims.append(vdim(OY, OY + VT, OX + VX - 14, OX + VX - 1, n(VT)))
dims.append(vdim(OY + H - VT, OY + H, OX + VX - 14, OX + VX - 1, n(VT)))
dims.append(vdim(OY + VT + L8, OY + H - VT - L8, OX + VX + BH_W + 8, OX + VX + BH_W + 1, n(H - 2 * VT - 2 * L8)))

dims.append(vdim(OY, OY + hy, OX + hx + L17 + 14, OX + hx + L17 + 1, n(HDR_TOP)))
dims.append(vdim(OY + hy + BH_W, OY + H, OX + hx + L17 + 14, OX + hx + L17 + 1, n(H - hy - BH_W)))

# --- Titelblok / notities
tb_y = OY + H + 50
note = [
    "MONTAGETEKENING FLIPDOT-PANEEL — maten in mm, schaal 1:1",
    f"Paneel {n(W)} × {n(H)}. Bussen Ø{n(D)} met M4; rijen op {n(ys[0])} van boven/onderkant ({n(EDGE_V)} tot rand bus).",
    f"Hart-hart bussen: {' – '.join(n(c) for c in CC)} (= buitenmaat − {n(D)}).",
    f"Connectoren: zwarte rechthoek = box header (lengte = pennen/2 × 2,54 + 7,62), oranje = vrijloop +{n(MARGIN)} rondom. Maten naar rand box header.",
    f"Nagemeten: buitenmaat bus 1–6 = {n(OUT_X)}, buitenmaat busrijen = {n(OUT_Y)}, box header 2×17 op {n(HDR_TOP)} van boven / {n(HDR_BOT)} van onder.",
]
notes = "\n".join(f'<text x="{OX}" y="{tb_y + i*6.5}" class="{"tb" if i == 0 else "t"}">{s}</text>'
                  for i, s in enumerate(note))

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
  <marker id="dot" viewBox="-1 -1 2 2" markerWidth="1.6" markerHeight="1.6" markerUnits="userSpaceOnUse">
    <circle r="1" fill="#1a56b0"/>
  </marker>
  <style>
    .outline {{ fill:#f4f4f4; stroke:#000; stroke-width:0.5 }}
    .bus {{ fill:#fff; stroke:#000; stroke-width:0.35 }}
    .hole {{ fill:#888; stroke:#000; stroke-width:0.25 }}
    .center {{ stroke:#c0392b; stroke-width:0.18; stroke-dasharray:4,1,1,1; fill:none }}
    .dim {{ stroke:#1a56b0; stroke-width:0.18; fill:none }}
    .ext {{ stroke:#1a56b0; stroke-width:0.12; fill:none }}
    .t {{ font-family:sans-serif; font-size:{FS}px; fill:#1a56b0 }}
    .ts {{ font-family:sans-serif; font-size:3.2px; fill:#555 }}
    .zone {{ fill:#fde9c8; stroke:#d4810b; stroke-width:0.3; stroke-dasharray:2,1 }}
    .bh {{ fill:none; stroke:#000; stroke-width:0.3 }}
    .tc {{ font-family:sans-serif; font-size:3.5px; fill:#9a5a00 }}
    .tb {{ font-family:sans-serif; font-size:5px; font-weight:bold; fill:#000 }}
  </style>
</defs>
{L("Paneel", "l_paneel", panel)}
{L("Montagebussen", "l_bussen", chr(10).join(holes))}
{L("Connectoren", "l_connectoren", chr(10).join(conn))}
{L("Maatvoering", "l_maten", chr(10).join(dims))}
{L("Titel en notities", "l_titel", notes)}
</svg>
'''
open("panel.svg", "w").write(svg)
print("bus-x:", [round(x, 2) for x in xs], "rij-y:", ys)
