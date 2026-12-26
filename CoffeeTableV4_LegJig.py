# =============================================================
#  Coffee Table V4 -- saw-guide jig for the slots in the leg tops
#  ----------------------------------------------------------
#  FreeCAD script (Part module). Builds four 3D-printable jigs and writes
#  them as STL, already turned over into print orientation:
#
#     LegJig_EW_L.stl   LegJig_EW_R.stl    for the EAST and WEST legs
#     LegJig_NS_L.stl   LegJig_NS_R.stl    for the NORTH and SOUTH legs
#
#  L / R: stand facing the face the slot enters, leg top up. "L" hugs the
#  corner on your LEFT, "R" the corner on your RIGHT. R is the mirror image
#  of L. Every slot leans away from the corner its jig hugs, so the same two
#  shapes (L and R) cut all 8 slots: each leg uses one L and one R.
#
#  WHAT THE JIG DOES
#    * The jig sits on the square top of a leg. Two skirts hug the corner and
#      the face the slot enters; a peg drops into the 5/8" bore (drill the bore
#      first, as the cutting sheet says).
#    * Two thin slits, one for each wall of the slot, are cut at 23.5 deg off
#      square, 1/3" apart, through the plate and the entry skirt.
#      A Japanese pull saw dropped into a slit cuts the slot wall.
#    * Each slit stops just short of the bore, so the peg is never cut and the
#      jig stays in one piece. The last sliver at the bore is pared by hand,
#      as the cutting sheet already says for the tenon-tip corners.
#    * The top is one flat face (plate = ~0.55" thick, no rib); it prints face-down.
#    * The guide is deliberately low (~0.55"): a pull saw's
#      plate is only 1.5-2" wide, so a tall guide would use up its depth of
#      cut. Use the jig to START each kerf, take it off, and let the saw follow
#      its own kerf down to the full 3".
#
#  SAW ALLOWANCE
#    The slit's face on the GOOD side of the line is set half a kerf-minus-
#    plate (SAW_KERF - SAW_PLATE)/2 into the waste, so that when the saw plate
#    is pressed against that face the kerf's good-side edge lands exactly on the
#    wall line. Press the saw against the face nearest the wood you are keeping.
#    PARE_ALLOWANCE > 0 moves both walls further into the waste, leaving wood
#    to pare to the line.
#
#  HOW TO RUN
#    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd CoffeeTableV4_LegJig.py
#    (or Macro > Execute inside FreeCAD). Edit PARAMETERS, run again, reprint.
#    check_LegJig.py then fits every jig to the real V4 leg solids and reports
#    the errors.
#
#  All dimensions are inches; FreeCAD works in mm, converted with IN = 25.4.
# =============================================================

import math
import os
import FreeCAD as App
import Part

IN = 25.4
V = App.Vector

# ---------------------------------------------------------------
# PARAMETERS (inches). The first block mirrors CoffeeTableV4.py -- keep in step.
# ---------------------------------------------------------------
FRAME_HALF_X     = 17.25     # rail angle comes from these two numbers
FRAME_HALF_Y     = 7.5
LEG_SIZE         = 2.25      # square post at the top of the leg
LEG_TOP_Z        = 18.5      # global height of the top of the leg (floor = 0)
TENON_THICKNESS  = 1.0 / 3.0 # slot width, measured square to the wall
BORE_DIA         = 0.625     # Forstner bore, drilled first

# Bore centre as (distance along the entry face from the hugged corner,
#                  depth in from the entry face), per leg type. From the cutting sheet.
BORE = {
    "EW": (LEG_SIZE / 2.0, 1.491),    # east/west legs: slots enter the inner face
    "NS": (1.3125, LEG_SIZE / 2.0),   # north/south legs: slots enter the side faces
}

# Your saw (Japanese pull saw). MEASURE YOURS and rerun: plate thickness
# with a caliper, kerf by cutting a scrap and measuring the slot.
SAW_PLATE        = 0.016     # plate thickness
SAW_KERF         = 0.024     # width of the cut it leaves
SLIT_CLEARANCE   = 0.012     # slit is this much wider than the plate (printing tolerance)
PARE_ALLOWANCE   = 0.0       # wood left on each wall for paring; 0 = cut to the line

# Jig body
PLATE_T          = 0.20      # plate thickness (before the extra guide height)
RIB_H            = 0.35      # extra thickness added to the whole plate for saw guidance (flat top)
SKIRT_T          = 0.20      # skirt wall thickness
SKIRT_H          = 0.75      # how far the skirts hang down the leg faces
FIT_CLEARANCE    = 0.005     # gap between skirts and leg faces
PEG_DIA          = 0.610     # a little under the 0.625 bore
PEG_LEN          = 0.80
PEG_CHAMFER      = 0.04
SLIT_END_MARGIN  = 0.03      # slits stop this far short of the bore
SLIT_TIP_FALLBACK = 1.60     # slit length if a wall misses the bore circle

# Where to put the STL files
OUTDIR = os.environ.get("LEGJIG_OUT", "/Users/dwinsemius/Documents/CoffeeTable/LegJig")

# ---------------------------------------------------------------
# DERIVED GEOMETRY (jig-local frame, hand "L")
#   origin = the leg-top corner the jig hugs; +x along the entry face, away
#   from that corner; +y into the leg, square to the entry face; +z up, leg top at z = 0
# ---------------------------------------------------------------
THETA = math.atan2(FRAME_HALF_Y, FRAME_HALF_X)            # 23.4986 deg
U = (math.sin(THETA), math.cos(THETA))                    # direction the slot runs
N = (math.cos(THETA), -math.sin(THETA))                   # square to the slot, toward +x
H = TENON_THICKNESS / 2.0
X0 = (LEG_SIZE / 2.0) * (1.0 - math.tan(THETA))           # where the slot centreline meets the face
DELTA = (SAW_KERF - SAW_PLATE) / 2.0 + PARE_ALLOWANCE     # slit's good-side face sits this far into the waste
SLIT_W = SAW_PLATE + SLIT_CLEARANCE
FOOT_LO = -(FIT_CLEARANCE + SKIRT_T)                       # outer edge of the skirts
FOOT_HI = LEG_SIZE                                         # the plate ends flush with the leg's far edges


def pt(s, n):
    """Plan point at distance s along the slot and n across it (jig-local, inches)."""
    return (X0 + s * U[0] + n * N[0], s * U[1] + n * N[1])


def slits(bore):
    """The two slits. Each: name, n_lo, n_hi (across the slot), s_end (where it stops)."""
    bx, by = bore
    r_stop = BORE_DIA / 2.0 + SLIT_END_MARGIN
    out = []
    # wall at n = -H (corner side): waste is toward +n; the saw presses on the -n face
    out.append(("wall_corner_side", -H + DELTA, -H + DELTA + SLIT_W))
    # wall at n = +H (far side): waste is toward -n; the saw presses on the +n face
    out.append(("wall_far_side", H - DELTA - SLIT_W, H - DELTA))
    res = []
    for name, lo, hi in out:
        ends = []
        for n in (lo, hi):
            qx, qy = X0 + n * N[0] - bx, n * N[1] - by
            qu = qx * U[0] + qy * U[1]
            disc = qu * qu - (qx * qx + qy * qy - r_stop * r_stop)
            if disc > 0:
                ends.append(-qu - math.sqrt(disc))        # first crossing of the stop circle
        s_end = min(ends) if ends else SLIT_TIP_FALLBACK
        res.append({"name": name, "n_lo": lo, "n_hi": hi, "s_end": s_end})
    return res


# ---------------------------------------------------------------
# LOW-LEVEL SOLID HELPERS (inputs inches, geometry mm)
# ---------------------------------------------------------------
def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox((x1 - x0) * IN, (y1 - y0) * IN, (z1 - z0) * IN, V(x0 * IN, y0 * IN, z0 * IN))


def prism(points_xy, z0, z1):
    pts = [V(x * IN, y * IN, z0 * IN) for x, y in points_xy]
    pts.append(pts[0])
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, (z1 - z0) * IN))


def oriented_slab(s0, s1, n0, n1, z0, z1):
    return prism([pt(s0, n0), pt(s1, n0), pt(s1, n1), pt(s0, n1)], z0, z1)


# ---------------------------------------------------------------
# THE JIG (hand L, jig-local frame)
# ---------------------------------------------------------------
def build_jig(kind):
    bx, by = BORE[kind]
    top = PLATE_T + RIB_H          # the whole top is one flat face at this height (it prints face-down)
    plate = box(FOOT_LO, FOOT_LO, 0, FOOT_HI, FOOT_HI, top)
    entry_skirt = box(FOOT_LO, FOOT_LO, -SKIRT_H, FOOT_HI, -FIT_CLEARANCE, 0)
    corner_skirt = box(FOOT_LO, -FIT_CLEARANCE, -SKIRT_H, -FIT_CLEARANCE, FOOT_HI, 0)

    sl = slits(BORE[kind])

    r = PEG_DIA / 2.0
    peg = Part.makeCylinder(r * IN, (PEG_LEN - PEG_CHAMFER) * IN, V(bx * IN, by * IN, -(PEG_LEN - PEG_CHAMFER) * IN))
    tip = Part.makeCone((r - PEG_CHAMFER) * IN, r * IN, PEG_CHAMFER * IN, V(bx * IN, by * IN, -PEG_LEN * IN))
    peg = peg.fuse(tip)

    jig = plate.fuse(entry_skirt).fuse(corner_skirt).fuse(peg)
    for x in sl:
        cutter = oriented_slab(-1.5, x["s_end"], x["n_lo"], x["n_hi"], -SKIRT_H - 0.1, top + 0.1)
        jig = jig.cut(cutter)
    jig = jig.removeSplitter()
    return jig, sl, peg


def mirror_jig(shape):
    """Hand R: the mirror image of hand L about the middle of the leg top."""
    return shape.mirror(V(LEG_SIZE / 2.0 * IN, 0, 0), V(1, 0, 0))


def print_orientation(shape):
    """Turn the jig over (flat top face down on the bed) so the skirts and peg stand up
    and nothing needs support; the slits then print as straight vertical gaps."""
    s = shape.copy()
    s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    bb = s.BoundBox
    s.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    return s


def write_stl(shape, path):
    try:
        import MeshPart
        mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.01 * IN / 10.0, AngularDeflection=0.1)
        mesh.write(path)
    except Exception as exc:                      # fall back to the plain exporter
        print("MeshPart failed (%s); using exportStl" % exc)
        shape.exportStl(path)


# ---------------------------------------------------------------
# PLACING A JIG ON A LEG (used by check_LegJig.py)
#   corner C, direction t along the entry face away from C, inward direction i (all global, inches)
#   A jig whose mapping would be a reflection is the R hand (mirror image) instead.
# ---------------------------------------------------------------
def place(shape_L, corner, t, inward):
    cross = t[0] * inward[1] - t[1] * inward[0]
    cx, cy = corner
    if cross > 0:     # proper rotation: hand L
        cols, origin, shape, hand = (t, inward), (cx, cy), shape_L, "L"
    else:             # mirror: hand R. Build the mirror image, then map it with a proper rotation
        cols = ((-t[0], -t[1]), inward)
        origin = (cx + LEG_SIZE * t[0], cy + LEG_SIZE * t[1])
        shape, hand = mirror_jig(shape_L), "R"
    (ax, ay), (bx_, by_) = cols
    m = App.Matrix(ax, bx_, 0, origin[0] * IN,
                   ay, by_, 0, origin[1] * IN,
                   0, 0, 1, LEG_TOP_Z * IN,
                   0, 0, 0, 1)
    placed = shape.copy()
    placed.transformShape(m)
    return placed, hand


# The 8 slots of the V4 table: (leg, type, hugged corner, t, inward). Global inches.
def leg_slots():
    g = LEG_SIZE / 2.0
    spec = []
    ex, wx, ny, sy = FRAME_HALF_X, -FRAME_HALF_X, FRAME_HALF_Y, -FRAME_HALF_Y
    # east / west: both slots enter the inner face
    spec += [("E", "EW", (ex - g, +g), (0, -1), (1, 0)), ("E", "EW", (ex - g, -g), (0, +1), (1, 0))]
    spec += [("W", "EW", (wx + g, +g), (0, -1), (-1, 0)), ("W", "EW", (wx + g, -g), (0, +1), (-1, 0))]
    # north / south: one slot on each side face, near the inner corner
    spec += [("N", "NS", (+g, ny - g), (0, +1), (-1, 0)), ("N", "NS", (-g, ny - g), (0, +1), (1, 0))]
    spec += [("S", "NS", (+g, sy + g), (0, -1), (-1, 0)), ("S", "NS", (-g, sy + g), (0, -1), (1, 0))]
    return spec


def export_all():
    os.makedirs(OUTDIR, exist_ok=True)
    print("slot angle %.4f deg; slot centre %.4f in from the corner; slit width %.3f in; good-side offset %.4f in"
          % (math.degrees(THETA), X0, SLIT_W, DELTA))
    for kind in ("EW", "NS"):
        jig_L, sl, peg = build_jig(kind)
        for hand, shape in (("L", jig_L), ("R", mirror_jig(jig_L))):
            out = print_orientation(shape)
            path = os.path.join(OUTDIR, "LegJig_%s_%s.stl" % (kind, hand))
            write_stl(out, path)
            bb = out.BoundBox
            print("%s-%s: valid=%s volume=%.2f in^3  size %.1f x %.1f x %.1f mm  slits end at s=%.3f, %.3f in  -> %s" % (
                kind, hand, out.isValid(), out.Volume / IN ** 3, bb.XLength, bb.YLength, bb.ZLength,
                sl[0]["s_end"], sl[1]["s_end"], path))


if not globals().get("LEGJIG_IMPORT_ONLY"):
    export_all()
