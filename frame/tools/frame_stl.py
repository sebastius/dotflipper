#!/usr/bin/env python3
"""Exports the wooden frame (2x4 flipdot panels) as an ASCII STL, units mm.

Axes: x to the right and y upwards, seen from the back; z away from the panels (z=0 = back of panels).
"""
W, H, COLS, ROWS = 488.5, 244.25, 2, 4
TW, TH = COLS * W, ROWS * H
T, EDGE, SW = 18.0, 18.0, 44.0
RAILS = [(0, 44), (H - 34.5, 69), (2 * H - 34.5, 69), (3 * H - 34.5, 69), (TH - 44, 44)]
STILES = [c * W + x for c in range(COLS) for x in (145, 344)]

boxes = []  # (x, y_top, z, w, h, d) in drawing coordinates (y measured from the top)
for y, w in RAILS:
    boxes.append((EDGE, y, 0, TW - 2 * EDGE, w, T))
for x in STILES:
    boxes.append((x - SW / 2, T, T, SW, TH - 2 * T, T))
boxes.append((EDGE, 0, T, TW - 2 * EDGE, T, T))            # bovenlat 18x18
boxes.append((EDGE, TH - T, T, TW - 2 * EDGE, T, T))       # onderlat 18x18
boxes.append((0, 0, 0, EDGE, TH, 2 * T))
boxes.append((TW - EDGE, 0, 0, EDGE, TH, 2 * T))

def facets(x, yt, z, w, h, d):
    y0, y1 = TH - yt - h, TH - yt
    x0, x1, z0, z1 = x, x + w, z, z + d
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    quads = [((0, 3, 2, 1), (0, 0, -1)), ((4, 5, 6, 7), (0, 0, 1)),
             ((0, 1, 5, 4), (0, -1, 0)), ((2, 3, 7, 6), (0, 1, 0)),
             ((1, 2, 6, 5), (1, 0, 0)), ((0, 4, 7, 3), (-1, 0, 0))]
    for (a, b, c, e), n in quads:
        for tri in ((a, b, c), (a, c, e)):
            yield n, [v[i] for i in tri]

with open("frame.stl", "w") as f:
    f.write("solid dotflipper_frame\n")
    for bx in boxes:
        for n, tri in facets(*bx):
            f.write(f"  facet normal {n[0]} {n[1]} {n[2]}\n    outer loop\n")
            for p in tri:
                f.write(f"      vertex {p[0]:.3f} {p[1]:.3f} {p[2]:.3f}\n")
            f.write("    endloop\n  endfacet\n")
    f.write("endsolid dotflipper_frame\n")
print(f"{len(boxes)} parts written to frame.stl")
