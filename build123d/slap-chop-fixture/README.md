# Slap chop fixture

Vertical fixture for the slap chop assembly, plunger down and locked
(37mm stroke from STEP position), handle at bottom, cup removed.
Modeled after LargeJuicerBottle.STL: square plate, split cylindrical
shell, clamp tabs at the split.

One PLA print plus one M6 clamp bolt and nut, plus 4x M6 baseplate
bolts at (+/-50, +/-50) on the 25mm grid.

Install: drop assembly in through funnel mouth, push until snap lip
(ID94) clicks over red collar, tighten M6 clamp bolt through front
tabs at z=100. Removal: loosen bolt, pull tabs apart, lift out.

## Z stack (base bottom z=0)

- z=0..8 base plate, solid (shaft rod ends inside handle; STEP rod
  solid overlapping through handle is a modeling artifact)
- z=8..22 handle/flange dia64 in pocket dia64.8
- z=22..31 exposed shaft dia36
- z=31..55 red neck dia49, clearance bore dia52
- z=55..82 housing taper, bore follows measured profile
- z=82..112 red collar dia96.5, bore dia97.6, groove dia87 z90..100
- z=112.6 housing top face, snap lip ID94 z112..116
- z=116..124 funnel mouth

## Validation (Dec 16, 2026, against STEP solids)

- Fixture: 1 solid, watertight, 618 cm3, bbox 125 x 128.5 x 124mm.
- Boolean interference vs transformed STEP solids (green shaft,
  lock collar, shaft rod): 0.000 mm3 each.
- Radial clearance vs measured part profile: handle pocket 0.45mm
  min, collar bore 0.53mm min, neck clearance 8.5mm radial.
  Snap lip ID94 intentionally overlaps collar dia96.5 by 1.25mm
  radial, flexes over via split seam.
- Earlier concept stack was wrong (collar top z=94); real housing
  top is z=112.6. This version is rebuilt on measured geometry.

Run: `python build123d/slap-chop-fixture/build_fixture.py`
Writes fixture.step and fixture.stl next to the script.
Needs build123d only.
