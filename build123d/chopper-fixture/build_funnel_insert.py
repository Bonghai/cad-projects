"""
Drop-in locating funnel insert for the existing chopper fixture.
Sits on the cavity floor at fixture z=36, top at fixture z=46.
The narrow blade slot below z=36 is untouched. The insert slot opens
from 0.4mm clearance at its bottom to 3.0mm at its top, capturing the
blade tips and camming them into alignment before they reach z=36.
Outer profile is the widened-cavity outline shrunk 0.25mm per side so
it drops into the printed fixture; bottom edge has a lead-in taper.
Bolt wells (10.7mm dia) keep counterbore access open.
Local coordinates: insert bottom z=0 (= fixture z=36), top z=10.
"""
from build123d import *
import math, numpy as np, trimesh
from shapely.geometry import Polygon as ShPoly, Point as ShPoint, LineString
from shapely.ops import unary_union, polygonize

CLOCK = 20.0
AX, AZ = -1.32, 0.40
SLOT_CLEAR = 0.4
INSERT_H = 10.0          # fixture z36 -> z46, skirt bottom seats at z50
OUTER_SHRINK = 0.25      # drop-in clearance per side
WELL_R = 5.35            # 10.7 dia, M6 socket head (10 dia) passes through

def model_to_fixture_xy(x, z):
    X, Y = x - AX, -(z - AZ)
    th = math.radians(CLOCK)
    return (X*math.cos(th) - Y*math.sin(th), X*math.sin(th) + Y*math.cos(th))

def section_polygons(stl_paths, y):
    lines = []
    for p in stl_paths:
        mesh = trimesh.load(p)
        sec = mesh.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
        if sec is None:
            continue
        for ent in sec.entities:
            pts = [model_to_fixture_xy(v[0], v[2]) for v in sec.vertices[ent.points]]
            if len(pts) >= 2:
                lines.append(LineString(pts))
    return unary_union(list(polygonize(unary_union(lines))))

blade_profile = section_polygons(["chopper/solid1.stl"], 65)
top_profile = unary_union([
    section_polygons(["chopper/solid0.stl", "chopper/solid1.stl"], y)
    for y in (88.6, 89.5, 90.5, 91.5, 92.0)])
# widened cavity outline (fixture z36-54), as built in v3
cavity = top_profile.buffer(1.2)
for bx, by in [(25,25),(25,-25),(-25,25),(-25,-25)]:
    cavity = cavity.union(ShPoint(bx, by).buffer(WELL_R))
outer = cavity.buffer(-OUTER_SHRINK).simplify(0.1)

# keep-out disks preserve 0.8mm wall between funnel slot and bolt wells
keepouts = unary_union([ShPoint(bx, by).buffer(WELL_R + 0.8)
                        for bx, by in [(25,25),(25,-25),(-25,25),(-25,-25)]])
def funnel_profile(clear):
    p = blade_profile.buffer(clear).difference(keepouts)
    # keep at least 1.2mm wall to the insert outer edge
    p = p.intersection(outer.buffer(-1.2))
    return p.simplify(0.05)

def resample_ring(coords, n=240):
    """Resample a closed ring to n points by arc length, starting at the
    point closest to the +x axis, so loft sections correspond."""
    pts = np.array(coords[:-1], dtype=float)
    # start index: max x, tie-break smallest |y|
    start = int(np.lexsort((np.abs(pts[:,1]), -pts[:,0]))[0])
    pts = np.roll(pts, -start, axis=0)
    closed = np.vstack([pts, pts[:1]])
    seg = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    targets = np.linspace(0, s[-1], n, endpoint=False)
    out = np.column_stack([np.interp(targets, s, closed[:,0]),
                           np.interp(targets, s, closed[:,1])])
    return [(float(x), float(y)) for x, y in out]

def loft_tool(profiles, n=240):
    """Ruled loft through (z, shapely polygon) profiles. Rings are
    resampled to n points and cyclically aligned to the previous ring
    so sections correspond without twisting."""
    from shapely.ops import orient
    rings = []
    for z, geom in profiles:
        geoms = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
        g = orient(max(geoms, key=lambda g: g.area), sign=1.0)
        ring = np.array(resample_ring(list(g.exterior.coords), n))
        if rings:
            prev = rings[-1][1]
            # best cyclic shift of ring against prev
            d = np.array([np.sum((np.roll(ring, -k, axis=0) - prev)**2)
                          for k in range(n)])
            ring = np.roll(ring, -int(np.argmin(d)), axis=0)
        rings.append((z, ring))
    with BuildPart() as bp:
        for z, ring in rings:
            with BuildSketch(Plane(origin=(0, 0, z))):
                with BuildLine():
                    Polyline(*[(float(x), float(y)) for x, y in ring], close=True)
                make_face()
        loft(ruled=True)
    return bp.part

def prism(geom, z0, z1):
    geoms = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
    solids = []
    for g in geoms:
        if g.area < 0.01:
            continue
        with BuildPart() as bp:
            with BuildSketch(Plane(origin=(0, 0, z0))):
                with BuildLine():
                    Polyline(*[(x, y) for x, y in g.exterior.coords[:-1]], close=True)
                make_face()
                for ring in g.interiors:
                    with BuildLine():
                        Polyline(*[(x, y) for x, y in ring.coords[:-1]], close=True)
                    make_face(mode=Mode.SUBTRACT)
            extrude(amount=z1 - z0)
        solids.append(bp.part)
    out = solids[0]
    for s in solids[1:]:
        out = out.fuse(s)
    return out

def clear_at(z):
    # 0.4 at bottom -> 2.0 at z=8 -> 3.0 flare at top z=10
    return SLOT_CLEAR + 0.2*z if z <= 8.0 else 2.0 + 0.5*(z - 8.0)

def shrink_at(z):
    # bottom lead-in taper so the insert itself drops in easily
    return 1.0 if z < 0.5 else 0.6 if z < 1.0 else OUTER_SHRINK

# Build as stacked 0.25mm profile layers (exact profiles, no loft
# resampling): each layer is cavity-void outline minus funnel slot
# minus bolt wells. Step ledge on the funnel wall is at most 0.125mm.
insert = None
LAYER = 0.25
z = 0.0
while z < INSERT_H - 1e-9:
    zm = z + LAYER/2
    prof = cavity.buffer(-shrink_at(zm)).simplify(0.1)
    prof = prof.difference(funnel_profile(clear_at(zm)))
    for bx, by in [(25,25),(25,-25),(-25,25),(-25,-25)]:
        prof = prof.difference(ShPoint(bx, by).buffer(WELL_R))
    layer = prism(prof.simplify(0.05), z, z + LAYER)
    insert = layer if insert is None else insert.fuse(layer)
    z += LAYER

print(f"insert volume {insert.volume/1000:.1f} cm3, solids {len(insert.solids())}")
bb = insert.bounding_box()
print(f"bbox min {tuple(round(v,1) for v in bb.min)} max {tuple(round(v,1) for v in bb.max)}")
export_step(insert, "chopper/fixture/funnel_insert.step")
export_stl(insert, "chopper/fixture/funnel_insert.stl",
           tolerance=0.05, angular_tolerance=0.2)

# --- verification against existing fixture and seated part ---
im = trimesh.load("chopper/fixture/funnel_insert.stl")
im.apply_translation([0, 0, 36.0])  # into fixture coordinates
fm = trimesh.load("chopper/fixture/chopper_fixture.stl")
inter = trimesh.boolean.intersection([im, fm], engine="manifold")
print(f"insert vs existing fixture interference: "
      f"{0.0 if inter is None or inter.is_empty else inter.volume:.4f} mm3")

def part_meshes():
    meshes = []
    th = math.radians(CLOCK)
    for p in ["chopper/solid0.stl", "chopper/solid1.stl"]:
        m = trimesh.load(p)
        v = m.vertices.copy()
        X, Y, Z = v[:,0] - AX, -(v[:,2] - AZ), v[:,1] + (54.0 - 92.26)
        v[:,0] = X*math.cos(th) - Y*math.sin(th)
        v[:,1] = X*math.sin(th) + Y*math.cos(th)
        v[:,2] = Z
        m.vertices = v
        meshes.append(m)
    return meshes

total = 0.0
for pm in part_meshes():
    if pm.bounds[0][2] >= 36 + INSERT_H:
        print(f"part solid min z {pm.bounds[0][2]:.1f} above insert top, no overlap")
        continue
    inter = trimesh.boolean.intersection([im, pm], engine="manifold")
    total += 0.0 if inter is None or inter.is_empty else inter.volume
print(f"insert vs seated part interference: {total:.4f} mm3")
# bolt head (10 dia) travel path through each well, z24 to z52
for bx, by in [(25,25),(25,-25),(-25,25),(-25,-25)]:
    head = trimesh.creation.cylinder(radius=5.0, height=28.0, sections=48)
    head.apply_translation([bx, by, 38.0])
    hi = trimesh.boolean.intersection([im, head], engine="manifold")
    print(f"bolt head path ({bx},{by}) vs insert: "
          f"{0.0 if hi is None or hi.is_empty else hi.volume:.4f} mm3")
print(f"insert top at fixture z={36+INSERT_H:.0f}, skirt bottom seats z=50, "
      f"clearance {50-(36+INSERT_H):.0f}mm")
