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

## Funnel insert (drop-in locating guide)

Separate W-shaped guide sleeve that drops into the existing printed
fixture so the blade is easier to insert, no fixture reprint. Sits on
the cavity floor at z=36mm, top at z=46mm (4mm below the seated skirt
bottom). The narrow slot below z=36 is untouched. Inner clearance
tapers from 0.4mm per side at the bottom (matching the slot) to a
measured median 2.25mm at the top flare, camming the blade tips into
alignment over 10mm of travel. Outer profile is the cavity channel
outline shrunk 0.25mm per side (measured minimum gap 0.16mm, snug)
with a bottom lead-in taper. Bolt wells keep M6 socket-head access to
the counterbores. Loose insert, no retention feature. Print flat side
down, no support. Volume 11.5 cm3.

build_funnel_insert.py generates funnel_insert.step/.stl next to the
script (STEP is large, about 16MB, from the 0.25mm stacked-profile
construction, so it is not committed; regenerate from the script).
It needs build123d only: the 40 layer profiles are precomputed and
embedded in the script, no shapely or trimesh.
verify_funnel_insert.py independently checks fit against the fixture
and part meshes: zero interference seated, drop-in path clear,
capture range about +-2mm lateral and +-1 degree clocking. It needs
trimesh and manifold3d plus the part/fixture meshes, which are not
in the repo.
