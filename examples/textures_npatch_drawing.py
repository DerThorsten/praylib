"""raylib [textures] example - npatch drawing

Ported from raylib/examples/textures/textures_npatch_drawing.c
(original by Jorge A. Gomes and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - npatch drawing")

# NOTE: Textures MUST be loaded after Window initialization (OpenGL context is required)
n_patch_texture = pr.load_texture(str(RESOURCES / "ninepatch_button.png"))

origin = pr.Vector2(0, 0)

# Position and size of the n-patches
dst_rec1 = pr.Rectangle(480, 160, 32, 32)
dst_rec2 = pr.Rectangle(160, 160, 32, 32)
dst_rec_h = pr.Rectangle(160, 93, 32, 32)
dst_rec_v = pr.Rectangle(92, 160, 32, 32)

# A 9-patch (NPATCH_NINE_PATCH) changes its sizes in both axis
nine_patch_info1 = pr.NPatchInfo((0, 0, 64, 64), 12, 40, 12, 12, pr.NPATCH_NINE_PATCH)
nine_patch_info2 = pr.NPatchInfo((0, 128, 64, 64), 16, 16, 16, 16, pr.NPATCH_NINE_PATCH)

# A horizontal 3-patch (NPATCH_THREE_PATCH_HORIZONTAL) changes its sizes along the x axis only
h3_patch_info = pr.NPatchInfo((0, 64, 64, 64), 8, 8, 8, 8, pr.NPATCH_THREE_PATCH_HORIZONTAL)

# A vertical 3-patch (NPATCH_THREE_PATCH_VERTICAL) changes its sizes along the y axis only
v3_patch_info = pr.NPatchInfo((0, 192, 64, 64), 6, 6, 6, 6, pr.NPATCH_THREE_PATCH_VERTICAL)

pr.set_target_fps(60)


def frame(dt):
    mouse_position = pr.get_mouse_position()

    # Resize the n-patches based on mouse position, with a minimum width and/or height
    dst_rec1.width = min(max(mouse_position.x - dst_rec1.x, 1), 300)
    dst_rec1.height = max(mouse_position.y - dst_rec1.y, 1)
    dst_rec2.width = min(max(mouse_position.x - dst_rec2.x, 1), 300)
    dst_rec2.height = max(mouse_position.y - dst_rec2.y, 1)
    dst_rec_h.width = max(mouse_position.x - dst_rec_h.x, 1)
    dst_rec_v.height = max(mouse_position.y - dst_rec_v.y, 1)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw the n-patches
    pr.draw_texture_n_patch(n_patch_texture, nine_patch_info2, dst_rec2, origin, 0.0, pr.WHITE)
    pr.draw_texture_n_patch(n_patch_texture, nine_patch_info1, dst_rec1, origin, 0.0, pr.WHITE)
    pr.draw_texture_n_patch(n_patch_texture, h3_patch_info, dst_rec_h, origin, 0.0, pr.WHITE)
    pr.draw_texture_n_patch(n_patch_texture, v3_patch_info, dst_rec_v, origin, 0.0, pr.WHITE)

    # Draw the source texture
    pr.draw_rectangle_lines(5, 88, 74, 266, pr.BLUE)
    pr.draw_texture(n_patch_texture, 10, 93, pr.WHITE)
    pr.draw_text("TEXTURE", 15, 360, 10, pr.DARKGRAY)

    pr.draw_text("Move the mouse to stretch or shrink the n-patches", 10, 20, 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
