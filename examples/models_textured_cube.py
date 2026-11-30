"""raylib [models] example - textured cube

Ported from raylib/examples/models/models_textured_cube.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import rlgl

RESOURCES = Path(__file__).parent / "resources" / "models"

# The cube faces: normal, then 4 corners (sign of x, y, z of the corner and its texcoord)
FACES = [
    ((0.0, 0.0, 1.0), [((-1, -1, 1), (0, 0)), ((1, -1, 1), (1, 0)), ((1, 1, 1), (1, 1)), ((-1, 1, 1), (0, 1))]),        # Front
    ((0.0, 0.0, -1.0), [((-1, -1, -1), (1, 0)), ((-1, 1, -1), (1, 1)), ((1, 1, -1), (0, 1)), ((1, -1, -1), (0, 0))]),    # Back
    ((0.0, 1.0, 0.0), [((-1, 1, -1), (0, 1)), ((-1, 1, 1), (0, 0)), ((1, 1, 1), (1, 0)), ((1, 1, -1), (1, 1))]),         # Top
    ((0.0, -1.0, 0.0), [((-1, -1, -1), (1, 1)), ((1, -1, -1), (0, 1)), ((1, -1, 1), (0, 0)), ((-1, -1, 1), (1, 0))]),    # Bottom
    ((1.0, 0.0, 0.0), [((1, -1, -1), (1, 0)), ((1, 1, -1), (1, 1)), ((1, 1, 1), (0, 1)), ((1, -1, 1), (0, 0))]),         # Right
    ((-1.0, 0.0, 0.0), [((-1, -1, -1), (0, 0)), ((-1, -1, 1), (1, 0)), ((-1, 1, 1), (1, 1)), ((-1, 1, -1), (0, 1))]),    # Left
]


def draw_cube_vertices(texture, position, width, height, length, color, texcoord):
    x, y, z = position

    # Set desired texture to be enabled while drawing following vertex data
    rlgl.set_texture(texture.id)

    rlgl.begin(rlgl.RL_QUADS)
    rlgl.color4ub(color.r, color.g, color.b, color.a)
    for normal, corners in FACES:
        rlgl.normal3f(*normal)
        for (cx, cy, cz), corner_texcoord in corners:
            rlgl.tex_coord2f(*texcoord(*corner_texcoord))
            rlgl.vertex3f(x + cx * width / 2, y + cy * height / 2, z + cz * length / 2)
    rlgl.end()

    rlgl.set_texture(0)


def draw_cube_texture(texture, position, width, height, length, color):
    """Draw cube textured (position is the center)"""
    draw_cube_vertices(texture, position, width, height, length, color, lambda u, v: (u, v))


def draw_cube_texture_rec(texture, source, position, width, height, length, color):
    """Draw cube with a region of a texture applied to all faces"""
    sx, sy, sw, sh = source
    # The normalized texture coordinates of the source rectangle: from (tex.width, tex.height)
    # coordinates to [0.0, 1.0], v=0 of a face at the bottom of the rectangle
    u0, u1 = sx / texture.width, (sx + sw) / texture.width
    v0, v1 = sy / texture.height, (sy + sh) / texture.height
    draw_cube_vertices(texture, position, width, height, length, color,
                       lambda u, v: (u1 if u else u0, v0 if v else v1))


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - textured cube")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(0.0, 10.0, 10.0),
    target=(0.0, 0.0, 0.0),
    up=(0.0, 1.0, 0.0),
    fovy=45.0,
    projection=pr.CAMERA_PERSPECTIVE,
)

# Load texture to be applied to the cubes sides
texture = pr.load_texture(str(RESOURCES / "cubicmap_atlas.png"))

pr.set_target_fps(60)


def frame(dt):
    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    # Draw cube with an applied texture
    draw_cube_texture(texture, (-2.0, 2.0, 0.0), 2.0, 4.0, 2.0, pr.WHITE)

    # Draw cube with an applied texture, but only a defined rectangle piece of the texture
    draw_cube_texture_rec(texture, (0.0, texture.height / 2.0, texture.width / 2.0, texture.height / 2.0),
                          (2.0, 1.0, 0.0), 2.0, 2.0, 2.0, pr.WHITE)

    pr.draw_grid(10, 1.0)  # Draw a grid

    pr.end_mode_3d()

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
