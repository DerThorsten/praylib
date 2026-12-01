import pathlib
import sys

# the in-place build (pixi run build) lives in src/module. Without one there (e.g.
# cibuildwheel testing a wheel) the installed praylib is tested.
MODULE = pathlib.Path(__file__).parent.parent / "src" / "module"
if any((MODULE / "praylib").glob("_praylib*")):
    sys.path.insert(0, str(MODULE))
