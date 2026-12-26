# Dump triangles of the east leg top + its two jigs (CSV) for render_preview.R
LEGJIG_IMPORT_ONLY = True
exec(open('/Users/dwinsemius/Documents/CoffeeTable/CoffeeTableV4.py').read())
exec(open('/Users/dwinsemius/Documents/CoffeeTable/LegJig/CoffeeTableV4_LegJig.py').read())
import os
leg = [o.Shape for o in doc.Objects if o.Name == "Leg_E"][0]
leg = leg.common(Part.makeBox(4*IN, 4*IN, 5*IN, V(16.0*IN-1*IN+1*IN, -2*IN, 14.0*IN)).copy()) if False else \
      leg.common(Part.makeBox(6*IN, 6*IN, 6*IN, V((FRAME_HALF_X-3)*IN, -3*IN, 13.5*IN)))
jigL, _, _ = build_jig("EW")
items = [("leg", leg)]
for (lg, kind, corner, t, inward) in leg_slots():
    if lg == "E":
        placed, hand = place(jigL, corner, t, inward)
        items.append(("jig" + hand, placed))
out = os.path.join(os.environ.get("TMPOUT", "."), "preview_mesh.csv")
with open(out, "w") as f:
    f.write("grp,x1,y1,z1,x2,y2,z2,x3,y3,z3\n")
    for g, s in items:
        vs, fs = s.tessellate(0.05)
        for a, b, c in fs:
            f.write("%s,%s\n" % (g, ",".join("%.4f" % (v / IN) for i in (a, b, c) for v in (vs[i].x, vs[i].y, vs[i].z))))
print("wrote", out, [g for g, _ in items])
