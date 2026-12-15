# cad

AI-assisted CAD experiments for Bryan, built with Bean. Single parts,
exact B-rep, low token cost. Two toolchains under test with the same
reference part so the outputs can be compared directly.

## Reference part

Plate, 60 x 40 x 5 mm, R4 corner fillets, 8 mm center hole.
Verified in both tools: bounding box 60 x 40 x 5 mm, volume 11,680 mm3,
5 cylindrical faces (4 fillets + 1 hole).

## build123d/plate

Code-CAD. The script is the design; there is no GUI timeline.

    pip install build123d
    cd build123d/plate
    python plate.py        # writes plate.step and plate.stl, prints checks

To view live in VS Code: install the OCP CAD Viewer extension and
`pip install ocp-vscode`, then uncomment the show() lines in plate.py.
Change a parameter at the top of the script and rerun to resize.

## solidcraft/plate

SolidCraft (https://solidcraft.io), parametric CAD with an editable
feature timeline, driven headless through its Python package.

    pip install solidcraft   # also needs solidcraft-cli on PATH
    cd solidcraft/plate
    python build_plate.py    # writes plate.sc, plate.step, plate.stl, plate.png

Open plate.sc in the SolidCraft desktop or browser app to edit the
timeline by hand. plate-commands.json is the design history extracted
as a replayable command script.

Note: plate.sc, the STLs, and the PNG renders are binary and are not
in this repo yet. They regenerate from the scripts above.

## Working together

Bean builds parts headless and pushes scripts plus STEP files here.
Bryan pulls, inspects or edits locally, commits, and pushes back.
One driver per part at a time; git cannot merge simultaneous edits
to the same .sc file.

Readable .sc diffs, one-time local setup:

    git config diff.solidcraft.textconv "solidcraft-cli textconv"

