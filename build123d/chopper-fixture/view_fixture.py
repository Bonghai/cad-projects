"""Open the chopper fixture in OCP CAD Viewer.
Run with the viewer pane open first (Ctrl+Shift+P, OCP CAD Viewer: Open Viewer).
"""
from build123d import import_step
from ocp_vscode import show

fixture = import_step("chopper_fixture.step")
print(f"volume {fixture.volume/1000:.1f} cm3")
show(fixture)
