# Frame

Mounting drawings and a wooden frame that holds 8 flip dot panels together: 2 columns × 4 rows, 977 × 977 mm.
The labels in the drawings are in Dutch.

| File | What |
|---|---|
| [panel.svg](panel.svg) | Mounting drawing of one panel (488.5 × 244.25): 12 mounting bushes Ø9.5 with M4 thread, 3 box headers |
| [grid_2x4.svg](grid_2x4.svg) | The 8 panels butted together, with center-to-center dimensions of all 96 bushes |
| [frame_2x4.svg](frame_2x4.svg) | The frame drawn over the grid (back view) |
| [frame.html](frame.html) | Rotatable 3D model, cutting plan, bill of materials and assembly order. View it at https://sebastius.github.io/dotflipper/frame/ |
| [frame.stl](frame.stl) | The frame as a 3D model (wood only) |
| [drill_templates.pdf](drill_templates.pdf) | 1:1 drilling templates for every lath type, on A4 strips to tape together, with a list of positions |
| [tools/](tools) | Python scripts that generate all of the above |

All SVGs are 1:1 in mm and open in Inkscape, with separate layers for panels, bushes, connectors, dimensions and frame.

## The frame

Planed spruce (vuren geschaafd), standard DIY-store sizes, in two layers:

- **Layer 1, against the panels:** 5 horizontal rails, 941 long. 18×44 at the top and bottom edge, 18×69 over each
  horizontal seam, so one rail catches the bush rows of both panels (46.25 mm apart).
- **Layer 2, behind it:** 4 vertical stiles 18×44, 941 long, at 145 and 344 mm from the left of each panel column.
  They run between the bushes and stay about 50 mm clear of every connector.
- **Edge strips:** 18 × 36 (two 18×18 glued together), 977 long, against the end grain of the rails on the left
  and right, plus an 18×18 strip (941) at the top and bottom of layer 2, so the back has a closed rim all around.

Panels are bolted to the rails with M4 bolts: bushes 1, 3, 4 and 6 per row, except at the outer edges, where bush 2
(left) and 5 (right) are used instead, because bushes 1 and 6 sit too close to the shortened rail ends.
The top and bottom bush rows get countersunk bolts without washers, because the top/bottom strip sits 5.1 mm from
the bolt centre.

Shopping list: 3× 18×44, 2× 18×69 and 3× 18×18, all 210 cm; 48 × M4×25 socket head bolts with large washers
(DIN 9021) and 16 × M4×25 countersunk bolts; 60 × 3.5×30 and 32 × 4×50 wood screws; wood glue. Details in [frame.html](frame.html).

## Measurements

Measured on a panel: 488.5 × 244.25 mm; bushes 1 to 6 are 451.5 mm apart and the two bush rows 207.5 mm apart,
both measured over the outside of the bushes. The 2×17 box header sits 125 mm from the top and 111 mm from the
bottom. Still to measure: how deep the M4 thread goes into the bushes, which sets the bolt length.

## Regenerating

```sh
cd frame
python3 tools/panel_drawing.py
python3 tools/grid_drawing.py           # grid_2x4.svg
python3 tools/grid_drawing.py --frame   # frame_2x4.svg
python3 tools/frame_stl.py
python3 tools/drill_templates.py     # needs rsvg-convert
```

Panel size, bush pattern and connector positions are at the top of each script.
