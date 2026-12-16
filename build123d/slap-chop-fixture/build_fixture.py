"""Vertical slap-chop fixture, one PLA print + one M6 clamp bolt.

Like LargeJuicerBottle.STL: square plate, split cylindrical shell,
clamp tabs at split. Vertical, handle bottom, cup removed, plunger
down/locked (37mm stroke from STEP position).

Validated stack (fixture z, base bottom 0), from STEP solids:
  handle/flange dia64 z8..22, exposed shaft dia36 z22..31,
  red neck dia49 z31..55, taper z55..82, red collar dia96.5
  z82..108 (groove dia87 z90..100), housing top z112.6.
  Shaft rod is rigidly attached to handle and ends inside it; the
  STEP rod solid overlaps through the handle (to z-16.6) as a
  modeling artifact, so base is solid, no center hole.
Snap lip ID94 at z112..116 captures housing top face. Funnel mouth
z116..124. Clamp tabs/bolt at z100, over upper collar band.
"""
from build123d import *
from pathlib import Path
OUT = Path(__file__).parent

base = Pos(0, 0, 4) * Box(125, 125, 8)
for cx in (-50, 50):
    for cy in (-50, 50):
        base = base - Pos(cx, cy, 4) * Cylinder(radius=3.3, height=10)
        base = base - Pos(cx, cy, 6.5) * Cylinder(radius=5.5, height=4)
try:
    base = fillet(base.edges().filter_by(Axis.Z), radius=10)
except Exception as e:
    print("fillet skipped", e)

shell = Pos(0, 0, 66) * Cylinder(radius=56, height=116)           # z8..124
shell = shell - Pos(0, 0, 16) * Cylinder(radius=32.4, height=18)  # handle pocket z7..25
shell = shell - Pos(0, 0, 41) * Cylinder(radius=33, height=36)    # dia66 pass-through z23..59, handle dia64 must load through here
# taper bore follows measured housing profile +0.6mm radial clearance
for z0, z1, r0, r1 in [(55, 62, 33, 36.5), (62, 70, 36.5, 45.5),
                       (70, 78, 45.5, 48.5), (78, 84, 48.5, 48.8)]:
    shell = shell - Pos(0, 0, (z0 + z1) / 2) * Cone(
        bottom_radius=r0, top_radius=r1, height=z1 - z0)
shell = shell - Pos(0, 0, 97) * Cylinder(radius=48.8, height=30)  # collar bore z82..112
shell = shell - Pos(0, 0, 120) * Cone(bottom_radius=47, top_radius=53,
                                      height=8)                   # funnel z116..124
# snap lip ID94 z112..116
lip = Pos(0, 0, 114) * Cylinder(radius=56, height=4)
lip = lip - Pos(0, 0, 114) * Cylinder(radius=47, height=6)
shell = shell.fuse(lip)
shell = shell - Pos(0, 0, 114) * Cylinder(radius=47, height=4.2)
# split seam front full height
shell = shell - Pos(0, -50, 66) * Box(10, 24, 118)
# clamp tabs + M6 bolt at z100
for sx in (-16, 16):
    shell = shell.fuse(Pos(sx, -58, 100) * Box(20, 16, 28))
shell = shell - Pos(0, -58, 100) * Rot(0, 90, 0) * Cylinder(
    radius=3.3, height=60)
shell = shell - Pos(-24, -58, 100) * Rot(0, 90, 0) * Cylinder(
    radius=5.5, height=6)
shell = shell - Pos(24, -58, 100) * Rot(0, 90, 0) * Cylinder(
    radius=5.8, height=6)
# finger windows
for sx in (-30, 30):
    shell = shell - Pos(sx, -48, 45) * Box(22, 24, 34)

fixture = base.fuse(shell)
print("vol cm3", round(fixture.volume / 1000, 1),
      "solids", len(fixture.solids()))
print("bbox", fixture.bounding_box().min, fixture.bounding_box().max)
export_step(fixture, str(OUT / "fixture.step"))
export_stl(fixture, str(OUT / "fixture.stl"),
           tolerance=0.05, angular_tolerance=0.15)
