"""Test plate in SolidCraft: 60x40x5 mm, R4 corner fillets, 8 mm center hole.

Needs solidcraft-cli on PATH (https://github.com/tangency-labs/solidcraft
releases) and:  pip install solidcraft
Run:  python build_plate.py
Writes plate.sc (editable timeline), plate.step, plate.stl, plate.png.
"""
import solidcraft as sc

with sc.session() as d:
    d.cmd.solid.box(length=60, width=40, height=5, body_name="Plate")
    d.cmd.solid.fillet(
        edges=[[0, 0, 2.5], [60, 0, 2.5], [0, 40, 2.5], [60, 40, 2.5]], radius=4
    )
    d.cmd.solid.hole(position=[30, 20, 5], diameter=8)
    print(d.changes())
    print(d.measure(summary=True))
    d.cmd.file.export(path="plate.step")
    d.cmd.file.export(path="plate.stl")
    d.screenshot(source="model", view="iso", width=960, height=600, path="plate.png")
    d.cmd.file.save(path="plate.sc")
print("wrote plate.sc, plate.step, plate.stl, plate.png")
