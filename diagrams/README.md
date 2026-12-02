# WhalePi diagrams

Editable versions of the website's diagrams, for papers and talks.

| Diagram | PowerPoint (editable) | PDF (vector) | SVG |
|---|---|---|---|
| Drifter configuration | `WhalePi drifter diagram.pptx` | `WhalePi drifter diagram.pdf` | `drifter_diagram_dark.svg`, `drifter_diagram_light.svg` |
| Recorder wiring | `WhalePi recorder wiring.pptx` | `WhalePi recorder wiring.pdf` | `recorder_wiring_dark.svg`, `recorder_wiring_light.svg` |
| Firmware architecture | `WhalePi firmware diagram.pptx` | `WhalePi firmware diagram.pdf` | `firmware_diagram_dark.svg`, `firmware_diagram_light.svg` |

Each PowerPoint and PDF has two slides/pages: **1 = dark**, **2 = light**.

In PowerPoint every box, line, curve and label is a native shape, grouped as "Dark diagram" /
"Light diagram". Ungroup (or double-click into the group) to edit. The background is a shape too;
delete it for a transparent background. Fonts are Arial and Consolas.

## Regenerating

The website's SVGs in `../images/` are the source. To rebuild after changing one:

```bash
python3 make_light.py ../images/drifter_diagram.svg drifter_diagram_light.svg
python3 svg_to_pptx.py "WhalePi drifter diagram.pptx" "Dark=../images/drifter_diagram.svg" "Light=drifter_diagram_light.svg"
```

`svg_to_pptx.py` needs `pip install python-pptx lxml`.
