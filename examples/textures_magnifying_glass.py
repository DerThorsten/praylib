"""raylib [textures] example - magnifying glass

Ported from raylib/examples/textures/textures_magnifying_glass.c (original by Luke Vaughan, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import raymath as rm
from praylib import rlgl

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - magnifying glass")

bunny = pr.load_texture(str(RESOURCES / "raybunny.png"))
parrots = pr.load_texture(str(RESOURCES / "parrots.png"))

# Use image draw to generate a mask texture instead of loading it from a file.
circle = pr.gen_image_color(256, 256, pr.BLANK)
pr.image_draw_circle(circle, 128, 128, 128, pr.WHITE)
mask = pr.load_texture_from_image(circle)  # Copy the mask image from RAM to VRAM
pr.unload_image(circle)  # Unload the image from RAM

magnified_world = pr.load_render_texture(256, 256)

# Set magnifying glass zoom
# Offset by half the size of the magnifying glass to counteract drawing the texture centered on the mouse position
camera = pr.Camera2D(zoom=2, offset=rm.vector2_multiply((128, 128), pr.get_window_scale_dpi()))

pr.set_target_fps(60)


def draw_world():
    pr.draw_texture(parrots, 144, 33, pr.WHITE)
    pr.draw_text("Use the magnifying glass to find hidden bunnies!", 154, 6, 20, pr.BLACK)


def frame(dt):
    m_pos = pr.get_mouse_position()
    camera.target = m_pos

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw the normal version of the world
    draw_world()

    # Render to a the magnifying glass
    pr.begin_texture_mode(magnified_world)
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_2d(camera)
    # Draw the same things in the magnified world as were in the normal version
    draw_world()

    # Draw bunnies only in the magnified world.
    # BLEND_MULTIPLIED lets them take on the color of the image below them.
    pr.begin_blend_mode(pr.BLEND_MULTIPLIED)
    pr.draw_texture(bunny, 250, 350, pr.WHITE)
    pr.draw_texture(bunny, 500, 100, pr.WHITE)
    pr.draw_texture(bunny, 420, 300, pr.WHITE)
    pr.draw_texture(bunny, 650, 10, pr.WHITE)
    pr.end_blend_mode()
    pr.end_mode_2d()

    # Mask the magnifying glass view texture to a circle
    # To make the mask affect only alpha, a CUSTOM blend mode is used with SEPARATE color/alpha functions:
    # discard the source rgb, keep the destination rgb, set the destination alpha to the source alpha
    pr.begin_blend_mode(pr.BLEND_CUSTOM_SEPARATE)
    rlgl.set_blend_factors_separate(rlgl.RL_ZERO, rlgl.RL_ONE, rlgl.RL_ONE, rlgl.RL_ZERO,
                                    rlgl.RL_FUNC_ADD, rlgl.RL_FUNC_ADD)
    pr.draw_texture(mask, 0, 0, pr.WHITE)
    pr.end_blend_mode()
    pr.end_texture_mode()

    # Draw magnified_world to screen, centered on cursor
    pr.draw_texture_rec(magnified_world.texture, (0, 0, 256, -256), (m_pos.x - 128, m_pos.y - 128), pr.WHITE)

    # Draw the outer ring of the magnifying glass
    pr.draw_ring(m_pos, 126, 130, 0, 360, 64, pr.BLACK)

    # Draw floating specular highlight on the glass
    rx = m_pos.x / 800
    ry = m_pos.y / 800
    pr.draw_circle(int(m_pos.x - 64 * rx) - 32, int(m_pos.y - 64 * ry) - 32, 4, pr.color_alpha(pr.WHITE, 0.5))

    pr.end_drawing()


pr.set_main_loop_callback(frame)
