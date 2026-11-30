import pathlib
import sys

# the in-place build (pixi run build) lives in src/module
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "src" / "module"))
