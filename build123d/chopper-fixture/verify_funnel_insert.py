"""Independent measurement/fit verification of funnel_insert.stl against
the existing fixture mesh and the gray chopper part meshes.
Does not reuse the build script's profile math."""
import math, numpy as np, trimesh
from shapely.geometry import Point
from shapely.ops import unary_union

CLOCK, AX, AZ = 20.0, -1.32, 0.40

def load(p): return trimesh.load(p)
im = load("chopper/fixture/funnel_insert.stl")          # local z 0..10
fm = load("chopper/fixture/chopper_fixture.stl")        # fixture coords
def part_mesh(p):
    m = load(p); v = m.vertices.copy(); th = math.radians(CLOCK)
    X, Y, Z = v[:,0]-AX, -(v[:,2]-AZ), v[:,1]+(54.0-92.26)
    v[:,0] = X*math.cos(th)-Y*math.sin(th)
    v[:,1] = X*math.sin(th)+Y*math.cos(th)
    v[:,2] = Z; m.vertices = v; return m
blade = part_mesh("chopper/solid1.stl")                 # seated position
rim = part_mesh("chopper/solid0.stl")

print("== basic measurements ==")
for name, m in [("insert", im), ("fixture", fm), ("blade seated", blade), ("rim seated", rim)]:
    print(f"{name}: watertight={m.is_watertight} vol={m.volume/1000:.2f}cm3 "
          f"bbox min={np.round(m.bounds[0],2)} max={np.round(m.bounds[1],2)}")

def material_polygon(mesh, z):
    """Section material polygon: polygonize the section lines, keep
    faces whose representative point lies inside the mesh."""
    from shapely.geometry import LineString
    from shapely.ops import polygonize
    sec = mesh.section(plane_origin=[0,0,z], plane_normal=[0,0,1])
    lines = []
    for ent in sec.entities:
        pts = sec.vertices[ent.points][:, :2]
        if len(pts) >= 2:
            lines.append(LineString(pts))
    faces = list(polygonize(unary_union(lines)))
    kept = []
    for f in faces:
        rp = f.representative_point()
        if mesh.contains(np.array([[rp.x, rp.y, z]]))[0]:
            kept.append(f)
    return unary_union(kept)

print("\n== section clearances (measured from meshes) ==")
blade_prof = material_polygon(blade, 20.0)
print(f"blade profile area {blade_prof.area:.1f} mm2 bounds {np.round(blade_prof.bounds,1)}")
fix41 = material_polygon(fm, 41.0)
for lz in [0.4, 2.0, 5.0, 8.0, 9.9]:
    ins = material_polygon(im, lz)
    # blade clearance: min distance blade boundary -> insert material
    d_blade = blade_prof.distance(ins)
    # outer clearance: insert material -> fixture material at same height
    d_outer = ins.distance(fix41)
    print(f"insert local z={lz:4.1f} (fixture z={36+lz:.1f}): area={ins.area:6.0f}mm2 "
          f"min blade clearance={d_blade:.2f}mm  min outer gap to fixture={d_outer:.2f}mm")
# narrow slot below z36: blade clearance in existing fixture
fix20 = material_polygon(fm, 20.0)
print(f"existing narrow slot (z20): min blade clearance={blade_prof.distance(fix20):.2f}mm")
# channel constancy: fixture material area at several heights
for z in [37, 41, 45, 50, 53]:
    print(f"fixture material section area z={z}: {material_polygon(fm, float(z)).area:.0f} mm2")

def interference(a, b):
    r = trimesh.boolean.intersection([a, b], engine="manifold")
    return 0.0 if r is None or r.is_empty else r.volume

print("\n== insert placement fit ==")
base = im.copy(); base.apply_translation([0,0,36])
print(f"nominal seated insert vs fixture: {interference(base, fm):.4f} mm3")
print(f"nominal seated insert vs blade:   {interference(base, blade):.4f} mm3")
for dz in [2, 4, 8, 12, 16]:
    m = im.copy(); m.apply_translation([0,0,36+dz])
    print(f"drop-in path insert raised +{dz}mm vs fixture: {interference(m, fm):.4f} mm3")
for dx, dy in [(0.1,0),(0.2,0),(0.25,0),(0.3,0),(0,0.2),(0,0.3),(0.15,0.15)]:
    m = im.copy(); m.apply_translation([dx,dy,36])
    print(f"insert shifted ({dx},{dy}) vs fixture: {interference(m, fm):.3f} mm3")
for deg in [0.2, 0.4, 0.6]:
    m = im.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [0,0,1]))
    m.apply_translation([0,0,36])
    print(f"insert rotated {deg}deg vs fixture: {interference(m, fm):.3f} mm3")

print("\n== blade capture during insertion (blade vs insert+fixture) ==")
# tip height = 5.5 + dz. Offset blade laterally, check interference.
for tip_z in [46, 44, 41, 38, 36.5]:
    dz = tip_z - 5.5
    row = []
    for dx in [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]:
        b = blade.copy(); b.apply_translation([dx, 0, dz])
        row.append(f"dx{dx}:{interference(b, base)+interference(b, fm):.1f}")
    print(f"blade tip z={tip_z}: " + " ".join(row) + "  (mm3)")
for tip_z in [46, 41]:
    dz = tip_z - 5.5
    row = []
    for dy in [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]:
        b = blade.copy(); b.apply_translation([0, dy, dz])
        row.append(f"dy{dy}:{interference(b, base)+interference(b, fm):.1f}")
    print(f"blade tip z={tip_z}: " + " ".join(row) + "  (mm3)")
for deg in [0.5, 1, 2, 3, 4, 5]:
    b = blade.copy()
    b.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [0,0,1]))
    b.apply_translation([0, 0, 46-5.5])
    print(f"blade clocked {deg}deg, tip at mouth z46: "
          f"{interference(b, base)+interference(b, fm):.1f} mm3")

print("\n== bolt wells ==")
for bx, by in [(25,25),(25,-25),(-25,25),(-25,-25)]:
    head = trimesh.creation.cylinder(radius=5.0, height=28, sections=48)
    head.apply_translation([bx,by,38])
    print(f"head path ({bx},{by}): vs insert {interference(head, base):.3f} mm3, "
          f"vs fixture {interference(head, fm):.3f} mm3 (head seat contact expected 0)")

print("\n== STEP cross-check ==")
from build123d import import_step
for p in ["chopper/fixture/funnel_insert.step", "chopper/fixture/chopper_fixture.step"]:
    obj = import_step(p)
    bb = obj.bounding_box()
    print(f"{p}: solids={len(obj.solids())} vol={obj.volume/1000:.2f}cm3 "
          f"bbox min={tuple(round(v,2) for v in bb.min)} max={tuple(round(v,2) for v in bb.max)}")
obj = import_step("/home/hatch/workspace/user/files/2026.02.24_Chopper__with_Shaft_Modification.STEP")
for i, s in enumerate(obj.solids()):
    bb = s.bounding_box()
    print(f"part solid{i}: vol={s.volume/1000:.2f}cm3 bbox min={tuple(round(v,2) for v in bb.min)} "
          f"max={tuple(round(v,2) for v in bb.max)}")
