"""raylib [core] example - 2d camera mouse zoom

Ported from raylib/examples/core/core_2d_camera_mouse_zoom.c (original by Jeffery Myers, zlib license).
"""
import math

import praylib as pr
from praylib import rlgl

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - 2d camera mouse zoom")

camera = pr.Camera2D(zoom=1.0)

zoom_mode = 0  # 0-Mouse Wheel, 1-Mouse Move

pr.set_target_fps(60)


def zoom_to_mouse():
    # Get the world point that is under the mouse
    mouse_world_pos = pr.get_screen_to_world_2d(pr.get_mouse_position(), camera)

    # Set the offset to where the mouse is, mouse is scaled to viewport space, but offset is in unscaled pixels
    camera.offset = pr.get_mouse_position().multiply(pr.get_window_scale_dpi())

    # Set the target to match, so that the camera maps the world space point
    # under the cursor to the screen space point under the cursor at any zoom
    camera.target = mouse_world_pos


def frame(dt):
    global zoom_mode

    # Update
    if pr.is_key_pressed(pr.KEY_ONE):
        zoom_mode = 0
    elif pr.is_key_pressed(pr.KEY_TWO):
        zoom_mode = 1

    # Translate based on mouse left click
    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT):
        delta = pr.get_mouse_delta() * (-1.0 / camera.zoom)
        camera.target = camera.target + delta

    if zoom_mode == 0:
        # Zoom based on mouse wheel
        wheel = pr.get_mouse_wheel_move()
        if wheel != 0:
            zoom_to_mouse()

            # Zoom increment
            # Uses log scaling to provide consistent zoom speed
            scale = 0.2 * wheel
            camera.zoom = min(max(math.exp(math.log(camera.zoom) + scale), 0.125), 64.0)
    else:
        # Zoom based on mouse right click
        if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_RIGHT):
            zoom_to_mouse()

        if pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT):
            # Zoom increment
            # Uses log scaling to provide consistent zoom speed
            scale = 0.005 * pr.get_mouse_delta().x
            camera.zoom = min(max(math.exp(math.log(camera.zoom) + scale), 0.125), 64.0)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_2d(camera)
    # Draw the 3d grid, rotated 90 degrees and centered around 0,0
    # just so we have something in the XY plane
    rlgl.push_matrix()
    rlgl.translatef(0, 25 * 50, 0)
    rlgl.rotatef(90, 1, 0, 0)
    pr.draw_grid(100, 50)
    rlgl.pop_matrix()

    # Draw a reference circle
    pr.draw_circle(pr.get_screen_width() // 2, pr.get_screen_height() // 2, 50, pr.MAROON)
    pr.end_mode_2d()

    # Draw mouse reference
    mouse = pr.get_mouse_position()
    pr.draw_circle_v(mouse, 4, pr.DARKGRAY)
    pr.draw_text_ex(pr.get_font_default(), f"[{pr.get_mouse_x()}, {pr.get_mouse_y()}]",
                    mouse + pr.Vector2(-44, -24), 20, 2, pr.BLACK)

    pr.draw_text("[1][2] Select mouse zoom mode (Wheel or Move)", 20, 20, 20, pr.DARKGRAY)
    if zoom_mode == 0:
        pr.draw_text("Mouse left button drag to move, mouse wheel to zoom", 20, 50, 20, pr.DARKGRAY)
    else:
        pr.draw_text("Mouse left button drag to move, mouse press and move to zoom", 20, 50, 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
