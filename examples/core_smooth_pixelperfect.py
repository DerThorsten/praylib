"""raylib [core] example - smooth pixelperfect

Ported from raylib/examples/core/core_smooth_pixelperfect.c
(original by Giancamillo Alessandroni and Ramon Santamaria, zlib license).
"""
import math

import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
VIRTUAL_SCREEN_WIDTH, VIRTUAL_SCREEN_HEIGHT = 160, 90
VIRTUAL_RATIO = SCREEN_WIDTH / VIRTUAL_SCREEN_WIDTH

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - smooth pixelperfect")

world_space_camera = pr.Camera2D(zoom=1.0)  # Game world camera
screen_space_camera = pr.Camera2D(zoom=1.0)  # Smoothing camera

# Load render texture to draw all our objects
target = pr.load_render_texture(VIRTUAL_SCREEN_WIDTH, VIRTUAL_SCREEN_HEIGHT)

rec01 = pr.Rectangle(70.0, 35.0, 20.0, 20.0)
rec02 = pr.Rectangle(90.0, 55.0, 30.0, 10.0)
rec03 = pr.Rectangle(80.0, 65.0, 15.0, 25.0)

# The target's height is flipped (in the source Rectangle), due to OpenGL reasons
source_rec = pr.Rectangle(0.0, 0.0, target.texture.width, -target.texture.height)
DEST_REC = pr.Rectangle((SCREEN_WIDTH - SCREEN_WIDTH / 1.25) / 2.0, (SCREEN_HEIGHT - SCREEN_HEIGHT / 1.25) / 2.0,
                        SCREEN_WIDTH / 1.25, SCREEN_HEIGHT / 1.25)
DEST_REC_OVERSCAN = pr.Rectangle(-VIRTUAL_RATIO, -VIRTUAL_RATIO,
                                 SCREEN_WIDTH + VIRTUAL_RATIO * 2, SCREEN_HEIGHT + VIRTUAL_RATIO * 2)
origin = pr.Vector2(0.0, 0.0)

rotation = 0.0
smooth_on = True
overscan = False

pr.set_target_fps(60)


def frame(dt):
    global rotation, smooth_on, overscan
    # Update
    rotation += 60.0 * pr.get_frame_time()  # Rotate the rectangles, 60 degrees per second

    # Make the camera move to demonstrate the effect
    camera_x = math.sin(pr.get_time()) * 50.0 - 10.0
    camera_y = math.cos(pr.get_time()) * 30.0

    # Round worldSpace coordinates, keep decimals into screenSpace coordinates
    world_x, world_y = math.trunc(camera_x), math.trunc(camera_y)
    world_space_camera.target = (world_x, world_y)
    screen_space_camera.target = ((camera_x - world_x) * VIRTUAL_RATIO, (camera_y - world_y) * VIRTUAL_RATIO)

    if pr.is_key_pressed(pr.KEY_S):
        smooth_on = not smooth_on
    if pr.is_key_pressed(pr.KEY_O):
        overscan = not overscan

    dest_rec = DEST_REC_OVERSCAN if overscan else DEST_REC

    # Draw
    pr.begin_texture_mode(target)
    pr.clear_background(pr.RAYWHITE)
    pr.begin_mode_2d(world_space_camera)
    pr.draw_rectangle_pro(rec01, origin, rotation, pr.BLACK)
    pr.draw_rectangle_pro(rec02, origin, -rotation, pr.RED)
    pr.draw_rectangle_pro(rec03, origin, rotation + 45.0, pr.BLUE)
    pr.end_mode_2d()
    pr.end_texture_mode()

    pr.begin_drawing()
    pr.clear_background(pr.LIGHTGRAY)

    if smooth_on:
        pr.begin_mode_2d(screen_space_camera)
        pr.draw_texture_pro(target.texture, source_rec, dest_rec, origin, 0.0, pr.WHITE)
        pr.end_mode_2d()
    else:
        pr.draw_texture_pro(target.texture, source_rec, dest_rec, origin, 0.0, pr.WHITE)

    pr.draw_text(f"Screen resolution: {SCREEN_WIDTH}x{SCREEN_HEIGHT}", 10, 10, 20, pr.DARKBLUE)
    pr.draw_text(f"World resolution: {VIRTUAL_SCREEN_WIDTH}x{VIRTUAL_SCREEN_HEIGHT}", 10, 40, 20, pr.DARKGREEN)
    pr.draw_text(f"Smooth: {'ON' if smooth_on else 'OFF'}", 10, SCREEN_HEIGHT - 60, 20, pr.RED)
    pr.draw_text(f"Overscan: {'ON' if overscan else 'OFF'}", 10, SCREEN_HEIGHT - 30, 20, pr.RED)
    pr.draw_fps(pr.get_screen_width() - 95, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
