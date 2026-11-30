"""raylib [textures] example - srcrec dstrec

Ported from raylib/examples/textures/textures_srcrec_dstrec.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - srcrec dstrec")

# NOTE: Textures MUST be loaded after Window initialization (OpenGL context is required)
scarfy = pr.load_texture(str(RESOURCES / "scarfy.png"))  # Texture loading

frame_width = scarfy.width // 6
frame_height = scarfy.height

# Source rectangle (part of the texture to use for drawing)
source_rec = pr.Rectangle(0, 0, frame_width, frame_height)

# Destination rectangle (screen rectangle where drawing part of texture)
dest_rec = pr.Rectangle(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, frame_width * 2, frame_height * 2)

# Origin of the texture (rotation/scale point), it's relative to destination rectangle size
origin = pr.Vector2(frame_width, frame_height)

rotation = 0

pr.set_target_fps(60)


def frame(dt):
    global rotation
    rotation += 1

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # NOTE: Using draw_texture_pro() we can easily rotate and scale the part of the texture we draw
    # source_rec defines the part of the texture we use for drawing
    # dest_rec defines the rectangle where our texture part will fit (scaling it to fit)
    # origin defines the point of the texture used as reference for rotation and scaling
    # rotation defines the texture rotation (using origin as rotation point)
    pr.draw_texture_pro(scarfy, source_rec, dest_rec, origin, rotation, pr.WHITE)

    pr.draw_line(int(dest_rec.x), 0, int(dest_rec.x), SCREEN_HEIGHT, pr.GRAY)
    pr.draw_line(0, int(dest_rec.y), SCREEN_WIDTH, int(dest_rec.y), pr.GRAY)

    pr.draw_text("(c) Scarfy sprite by Eiden Marsal", SCREEN_WIDTH - 200, SCREEN_HEIGHT - 20, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
