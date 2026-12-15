# Chopper blade fixture

Holds the gray chopper part by its blade end, stem/step exposed, for
thread and detent testing on a robot arm. Bolts to the adapter with
4x M6 on a 50x50mm pattern (counterbores open in the cavity floor,
M6x32 gives about 8mm thread engagement). Bolt the fixture down
first, then drop the part in. No clamp.

- Body: 100mm diameter cylinder, 62mm tall, PLA print, pocket up.
- Cavity: single silhouette pocket, filled top-view silhouette of the
  part + 2.2mm clearance, flange seats on the pocket floor at z=54mm,
  8mm below the top face. Blade slot top is widened to the skirt profile
  + 1.2mm clearance so the raised feature z50-54 fits inside the pocket.
  Blade tips hover 1.5mm above the slot floor.
- Core: W-shaped slots for the blade walls, 0.4mm clearance per side.
  Part clocked 20 degrees so bolt counterbores clear the blade walls.
- Counterbores: 10.4mm dia. Min wall (counterbore to slot) about 0.93mm,
  the geometry limit for a single piece since the bolt pattern falls
  inside the part footprint. No overhangs: every feature is a vertical
  extrusion, print pocket-up with low infill.

view_fixture.py opens chopper_fixture.step in OCP CAD Viewer.
build_fixture.py is the generating script (needs the chopper STEP
exports solid0.stl / solid1.stl alongside, paths at the top).
