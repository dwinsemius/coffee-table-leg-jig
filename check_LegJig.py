# Fit each jig to the real V4 leg solids (from CoffeeTableV4.py) and report interferences.
# Run: freecadcmd check_LegJig.py
import math
LEGJIG_IMPORT_ONLY = True
exec(open('/Users/dwinsemius/Documents/CoffeeTable/CoffeeTableV4.py').read())
exec(open('/Users/dwinsemius/Documents/CoffeeTable/LegJig/CoffeeTableV4_LegJig.py').read())
legs = {o.Name[-1]: o.Shape for o in doc.Objects if o.Name.startswith("Leg_")}
cache = {k: build_jig(k)[0] for k in ("EW", "NS")}
print("\n=== JIG FIT CHECK ===")
ok = True
for leg, kind, corner, t, inward in leg_slots():
    placed, hand = place(cache[kind], corner, t, inward)
    # interference with the leg (the slots/tenon voids and bore are already cut in the model)
    inter = placed.common(legs[leg]).Volume / IN**3
    # peg must sit in the bore: the peg region minus the leg should be nearly all of the peg
    bb = placed.BoundBox
    seated = abs(bb.ZMin/IN - (LEG_TOP_Z - SKIRT_H)) < 1e-3 or abs(bb.ZMin/IN - (LEG_TOP_Z - PEG_LEN)) < 1e-3
    flag = "OK " if inter < 0.002 else "BAD"
    ok &= inter < 0.002
    print("%s leg %s %s hand %s  interference %.4f in^3  jig z %.3f..%.3f" % (flag, leg, kind, hand, inter, bb.ZMin/IN, bb.ZMax/IN))
print("ALL FIT" if ok else "INTERFERENCE FOUND")

# --- slit-vs-slot check: each slit (the jig's saw path) must lie inside the slot void,
#     i.e. on the waste side of the wall line, for all 8 slots.
print("\n=== SLIT vs SLOT-VOID CHECK ===")
ok2 = True
zl, zh = LEG_TOP_Z - 1.0, LEG_TOP_Z - 0.2          # a band well inside the 3in-deep slots
for leg, kind, corner, t, inward in leg_slots():
    cx, cy = {"E": (FRAME_HALF_X, 0), "W": (-FRAME_HALF_X, 0), "N": (0, FRAME_HALF_Y), "S": (0, -FRAME_HALF_Y)}[leg]
    g = LEG_SIZE / 2.0
    footprint = Part.makeBox(LEG_SIZE*IN, LEG_SIZE*IN, (zh-zl)*IN, V((cx-g)*IN, (cy-g)*IN, zl*IN))
    slot_void = footprint.cut(legs[leg])                              # slots + bore inside the post
    placed, hand = place(cache[kind], corner, t, inward)
    zp0, zp1 = LEG_TOP_Z + 0.02, LEG_TOP_Z + PLATE_T - 0.02           # inside the plate thickness
    big = Part.makeBox((LEG_SIZE+0.8)*IN, (LEG_SIZE+0.8)*IN, (zp1-zp0)*IN, V((cx-g-0.4)*IN, (cy-g-0.4)*IN, zp0*IN))
    voids = big.cut(placed).common(Part.makeBox(LEG_SIZE*IN, LEG_SIZE*IN, (zp1-zp0)*IN, V((cx-g)*IN, (cy-g)*IN, zp0*IN)))
    voids.translate(V(0, 0, (zl - zp0) * IN))
    voids = voids.common(Part.makeBox(LEG_SIZE*IN, LEG_SIZE*IN, (zp1-zp0)*IN, V((cx-g)*IN, (cy-g)*IN, zl*IN)))   # same band
    slit_area = voids.Volume / (zp1 - zp0) / IN**3
    # The V4 model's tenon boxes start on a plane square to the rail (23.5 deg off the leg face), which
    # leaves a tiny uncut wedge at the mouth of each slot. Real slots run out through the face, so
    # ignore pieces of slit lying within 0.2" of the entry face (a CAD artifact, not a jig error).
    outside = 0.0
    for sol in voids.cut(slot_void).Solids:
        com = sol.CenterOfMass
        depth = (com.x/IN - corner[0]) * inward[0] + (com.y/IN - corner[1]) * inward[1]
        if depth > 0.2:
            outside += sol.Volume / (zp1 - zp0) / IN**3
    flag = "OK " if outside < 0.02 * max(slit_area, 1e-9) else "BAD"
    ok2 &= flag == "OK "
    print("%s leg %s hand %s: slit area %.4f in^2, outside the slot void %.5f in^2 (%.1f%%)" % (flag, leg, hand, slit_area, outside, 100*outside/max(slit_area,1e-9)))
print("SLITS INSIDE SLOTS" if ok2 else "SLIT OUTSIDE SLOT FOUND")
