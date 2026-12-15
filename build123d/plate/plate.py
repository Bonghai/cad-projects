"""Test plate in build123d: 60x40x5 mm, R4 corner fillets, 8 mm center hole.

Run:  pip install build123d   then   python plate.py
Exports plate.step and plate.stl next to this script and prints checks.
To view it live in VS Code, install the OCP CAD Viewer extension and
`pip install ocp-vscode`, then uncomment the show() lines at the bottom.
"""
from build123d import *

# parameters, mm
length, width, thick = 60, 40, 5
corner_r = 4
hole_dia = 8

plate = Box(length, width, thick, align=(Align.MIN, Align.MIN, Align.MIN))
plate = fillet(plate.edges().filter_by(Axis.Z), radius=corner_r)
plate -= Pos(length / 2, width / 2, thick / 2) * Cylinder(
    radius=hole_dia / 2, height=thick + 2
)

# checks: fail loudly if a parameter change breaks the design intent
bb = plate.bounding_box()
assert abs(bb.size.X - length) < 0.01, bb.size
assert abs(bb.size.Y - width) < 0.01, bb.size
assert abs(bb.size.Z - thick) < 0.01, bb.size
holes = [f for f in plate.faces() if f.geom_type == GeomType.CYLINDER]
print("bbox mm:", tuple(round(v, 3) for v in bb.size))
print("volume mm3:", round(plate.volume, 1))
print("cylindrical faces:", len(holes), "(4 corner fillets + 1 hole)")

export_step(plate, "plate.step")
export_stl(plate, "plate.stl")
print("wrote plate.step and plate.stl")

# from ocp_vscode import show
# show(plate)
