"""Open the chopper fixture in OCP CAD Viewer.
Run with the viewer pane open first (Ctrl+Shift+P, OCP CAD Viewer: Open Viewer).
"""
from pathlib import Path
from build123d import import_step
from ocp_vscode import show

step_path = Path(__file__).parent / "chopper_fixture.step"
fixture = import_step(str(step_path))
print(f"volume {fixture.volume/1000:.1f} cm3")
show(fixture)
