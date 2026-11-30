"""raylib [textures] example - polygon drawing

Ported from raylib/examples/textures/textures_polygon_drawing.c
(original by Chris Camacho and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import raymath as rm
from praylib import rlgl

RESOURCES = Path(__file__).parent / "resources" / "textures"


def draw_texture_poly(texture, center, points, texcoords, tint):
    """Draw textured polygon, defined by vertex and texture coordinates.

    NOTE: Polygon center must have straight line path to all points
    without crossing perimeter, points must be in anticlockwise order
    """
    rlgl.set_texture(texture.id)
    rlgl.begin(rlgl.RL_TRIANGLES)

    rlgl.color4ub(tint.r, tint.g, tint.b, tint.a)

    for i in range(len(points) - 1):
        rlgl.tex_coord2f(0.5, 0.5)
        rlgl.vertex2f(center.x, center.y)

        rlgl.tex_coord2f(texcoords[i].x, texcoords[i].y)
        rlgl.vertex2f(points[i].x + center.x, points[i].y + center.y)

        rlgl.tex_coord2f(texcoords[i + 1].x, texcoords[i + 1].y)
        rlgl.vertex2f(points[i + 1].x + center.x, points[i + 1].y + center.y)
    rlgl.end()

    rlgl.set_texture(0)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - polygon drawing")

# Define texture coordinates to map our texture to poly
texcoords = [pr.Vector2(x, y) for x, y in [
    (0.75, 0.0), (0.25, 0.0), (0.0, 0.5), (0.0, 0.75), (0.25, 1.0), (0.375, 0.875),
    (0.625, 0.875), (0.75, 1.0), (1.0, 0.75), (1.0, 0.5),
    (0.75, 0.0),  # Close the poly
]]

# Define the base poly vertices from the UV's
# NOTE: They can be specified in any other way
points = [pr.Vector2((t.x - 0.5) * 256, (t.y - 0.5) * 256) for t in texcoords]

# Load texture to be mapped to poly
texture = pr.load_texture(str(RESOURCES / "cat.png"))

angle = 0.0  # Rotation angle (in degrees)

pr.set_target_fps(60)


def frame(dt):
    global angle

    # Update points rotation with an angle transform
    # NOTE: Base points position are not modified
    angle += 1
    positions = [rm.vector2_rotate(p, angle * pr.DEG2RAD) for p in points]

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("textured polygon", 20, 20, 20, pr.DARKGRAY)

    draw_texture_poly(texture, pr.Vector2(pr.get_screen_width() / 2, pr.get_screen_height() / 2),
                      positions, texcoords, pr.WHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
