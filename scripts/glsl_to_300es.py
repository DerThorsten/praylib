"""Turn GLSL 330 shaders into GLSL ES 3.00 ones for the browser (WebGL2):

    python scripts/glsl_to_300es.py examples/resources/shaders/shaders/glsl330/fog.fs ...

writes .../glsl300es/<name> next to each .../glsl330/<name>. Mechanical only:
the #version line, a default precision, no uniform initializers (not allowed in
GLSL ES; their value is lost: set it from the program instead). What GLSL ES is
stricter about beyond that (no implicit int -> float, e.g. `2*PI`, ...) shows as a
compile error in raylib's log: fix it in the glsl300es file.
"""

import re
import sys
from pathlib import Path


def convert(text):
    text, n = re.subn(r"^#version\s+330(\s+core)?\s*$", "#version 300 es\nprecision highp float;", text, count=1, flags=re.M)
    if not n:
        raise SystemExit("no '#version 330' line")
    lost = re.findall(r"^\s*uniform\s+[\w\s]+?\s+(\w+)\s*=", text, flags=re.M)
    text = re.sub(r"^(\s*uniform\s+[\w\s]+?\s+\w+)\s*=[^;]*;", r"\1;", text, flags=re.M)
    return text, lost


def main():
    for source in map(Path, sys.argv[1:]):
        if source.parent.name != "glsl330":
            raise SystemExit(f"{source}: not in a glsl330 folder")
        target = source.parent.parent / "glsl300es" / source.name
        text, lost = convert(source.read_text())
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        print(f"{target}" + (f"  (uniform initializers removed: {', '.join(lost)})" if lost else ""))


if __name__ == "__main__":
    main()
