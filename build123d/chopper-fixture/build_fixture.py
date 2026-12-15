"""
Chopper blade fixture v2: 2D-profile prism tools (fast booleans).
Holds gray chopper part by blade end, stem exposed, 4x M6 clearance
on 50x50 pattern to robot adapter. Part clocked 20 deg for bolt clearance.
"""
from build123d import *
import math, numpy as np, trimesh
from shapely.geometry import Polygon as ShPoly
from shapely.ops import unary_union

H = 62.0  # top face; flange seats on pocket step at z=54, inside the pocket
BODY_X, BODY_Y, CORNER_R = 98.0, 92.0, 8.0
CAVITY_DEPTH, CAVITY_CLEAR = 18.0, 3.0
SLOT_CLEAR, FUNNEL_CLEAR, FUNNEL_DEPTH = 0.4, 0.4, 4.0  # no funnel: it broke into counterbores
BOLT_DIA, CBORE_DIA, CBORE_DEPTH = 6.6, 10.4, 12.0
CLOCK = 20.0
RIM_Y = 92.26
AX, AZ = -1.32, 0.40

def model_to_fixture_xy(x, z):
    X, Y = x - AX, -(z - AZ)
    th = math.radians(CLOCK)
    return (X*math.cos(th) - Y*math.sin(th), X*math.sin(th) + Y*math.cos(th))

def section_polygons(stl_paths, y):
    from shapely.geometry import LineString
    from shapely.ops import polygonize
    lines = []
    for p in stl_paths:
        mesh = trimesh.load(p)
        sec = mesh.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
        if sec is None:
            continue
        for ent in sec.entities:
            pts3d = sec.vertices[ent.points]
            pts = [model_to_fixture_xy(v[0], v[2]) for v in pts3d]
            if len(pts) >= 2:
                lines.append(LineString(pts))
    polys = list(polygonize(unary_union(lines)))
    return unary_union(polys)

# blade wall profile (constant extrusion) and rim/flare profile near top
blade_profile = section_polygons(["chopper/solid1.stl"], 65)
top_profile = unary_union([
    section_polygons(["chopper/solid0.stl", "chopper/solid1.stl"], y)
    for y in (88.6, 89.5, 90.5, 91.5, 92.0)])
print(f"blade profile area {blade_profile.area:.1f} mm2, top profile area {top_profile.area:.1f} mm2")

def prism(shapely_geom, z0, z1):
    geoms = list(shapely_geom.geoms) if hasattr(shapely_geom, "geoms") else [shapely_geom]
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

body = Pos(0, 0, H/2) * Cylinder(radius=50.0, height=H)

core_top = 36.0  # cavity floor; counterbore floor z=24, slot top z=36
# silhouette cavity: filled top-view projection of the whole part
from shapely.geometry import Polygon as _ShPoly
_polys = []
for _path in ["chopper/solid0.stl", "chopper/solid1.stl"]:
    _m = trimesh.load(_path)
    if len(_m.faces) > 20000:
        _m = _m.simplify_quadric_decimation(percent=0.05)
    _v = _m.vertices
    _X, _Y = _v[:,0] - AX, -(_v[:,2] - AZ)
    _th = math.radians(CLOCK)
    _fx = _X*math.cos(_th) - _Y*math.sin(_th)
    _fy = _X*math.sin(_th) + _Y*math.cos(_th)
    _pts = list(zip(_fx, _fy))
    for _f in _m.faces:
        _p = _ShPoly([_pts[i] for i in _f])
        if _p.area > 0.01:
            _polys.append(_p)
_sil = unary_union(_polys)
_parts = list(_sil.geoms) if hasattr(_sil, "geoms") else [_sil]
silhouette = unary_union([_ShPoly(g.exterior) for g in _parts])
print(f"silhouette area {silhouette.area:.1f} mm2")
# single pocket, part drops in: silhouette pocket z54-62, flange seats on
# pocket floor at z=54; blade slot top widened z36-54 to the skirt profile
# so the raised feature z50-54 fits inside; blade base z=50 (46 above slot
# floor z=4), blade tips z=5.5 (1.5 above slot floor, never touch)
body = body - prism(silhouette.buffer(2.2).simplify(0.15), 54.0, H + 0.5)
from shapely.geometry import Point as _ShPoint
_lower = top_profile.buffer(1.2)
for _bx, _by in [(25,25),(25,-25),(-25,25),(-25,-25)]:
    _lower = _lower.union(_ShPoint(_bx, _by).buffer(CBORE_DIA/2 + 0.15))
body = body - prism(_lower.simplify(0.1), core_top, 54.0)
# slotted core + funnel
body = body - prism(blade_profile.buffer(SLOT_CLEAR), 4.0, core_top)
body = body - prism(blade_profile.buffer(FUNNEL_CLEAR), core_top - FUNNEL_DEPTH, core_top)
# bolt holes + counterbores
for bx, by in [(25,25),(25,-25),(-25,25),(-25,-25)]:
    body = body - Pos(bx, by, H/2) * Cylinder(radius=BOLT_DIA/2, height=H+2)
    # counterbore opens in cavity floor (core top), head recessed in core
    body = body - Pos(bx, by, core_top - CBORE_DEPTH/2) * Cylinder(
        radius=CBORE_DIA/2, height=CBORE_DEPTH)
fixture = body
print(f"fixture volume {fixture.volume/1000:.1f} cm3, solids {len(fixture.solids())}")
export_step(fixture, "chopper/fixture/chopper_fixture.step")
export_stl(fixture, "chopper/fixture/chopper_fixture.stl", tolerance=0.05, angular_tolerance=0.2)

# --- mesh verification vs actual part ---
def part_mesh():
    meshes = []
    th = math.radians(CLOCK)
    for p in ["chopper/solid0.stl", "chopper/solid1.stl"]:
        m = trimesh.load(p)
        v = m.vertices.copy()
        X, Y, Z = v[:,0] - AX, -(v[:,2] - AZ), v[:,1] + (54.0 - RIM_Y)
        v[:,0] = X*math.cos(th) - Y*math.sin(th)
        v[:,1] = X*math.sin(th) + Y*math.cos(th)
        v[:,2] = Z
        m.vertices = v
        meshes.append(m)
    return trimesh.util.concatenate(meshes)

pm = part_mesh()
fm = trimesh.load("chopper/fixture/chopper_fixture.stl")
inter = trimesh.boolean.intersection([pm, fm], engine="manifold")
print(f"part vs fixture interference (mesh): {0.0 if inter is None or inter.is_empty else inter.volume:.4f} mm3")
for bx, by in [(25,25),(25,-25),(-25,25),(-25,-25)]:
    head = trimesh.creation.cylinder(radius=5.0, height=6.0, sections=48)
    # counterbore floor is at core_top - CBORE_DEPTH (z=32); head seats on it
    head.apply_translation([bx, by, core_top - CBORE_DEPTH + 3])
    hi = trimesh.boolean.intersection([pm, head], engine="manifold")
    print(f"bolt head ({bx},{by}) vs part: {0.0 if hi is None or hi.is_empty else hi.volume:.4f} mm3")
print(f"part z range {pm.bounds[0][2]:.2f} .. {pm.bounds[1][2]:.2f}, fixture top {H}")
pm.export("chopper/fixture/gray_part_positioned.stl")
