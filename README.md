# Coffee table V4: saw-guide jigs for the leg-top slots

Four 3D-printable jigs (STL, already in print orientation: flat top face down, no supports) that guide a Japanese pull saw when cutting the 8 slots in the tops of the V4 coffee-table legs.

| File | Use |
| --- | --- |
| `LegJig_EW_L.stl`, `LegJig_EW_R.stl` | East and west legs (slots enter the inner face) |
| `LegJig_NS_L.stl`, `LegJig_NS_R.stl` | North and south legs (slots enter the side faces) |

Each leg takes one L and one R (R is the mirror of L). The jig seats on the leg top with two corner skirts and a peg in the 5/8" bore (drill the bore first). Use it to start each kerf, then remove it and let the saw follow its own kerf to the full 3" depth.

`LegJig_preview.png` shows a jig on the east leg. Slit width assumes a 0.016" saw plate; measure your saw and edit `SAW_PLATE`/`SAW_KERF` in `CoffeeTableV4_LegJig.py`, then rerun (`freecadcmd CoffeeTableV4_LegJig.py`).

`check_LegJig.py` fits every jig to the V4 leg solids; it expects `CoffeeTableV4.py` (not included here) at the path set inside the script. Not yet printed or test-cut.
