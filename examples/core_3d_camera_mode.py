"""raylib [core] example - 3d camera mode

Ported from raylib/examples/core/core_3d_camera_mode.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - 3d camera mode")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(0.0, 10.0, 10.0),  # Camera position
    target=(0.0, 0.0, 0.0),      # Camera looking at point
    up=(0.0, 1.0, 0.0),          # Camera up vector (rotation towards target)
    fovy=45.0,                   # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,  # Camera mode type
)

cube_position = pr.Vector3(0.0, 0.0, 0.0)

pr.set_target_fps(60)


def frame(dt):
    # Update
    # TODO: Update your variables here

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_cube(cube_position, 2.0, 2.0, 2.0, pr.RED)
    pr.draw_cube_wires(cube_position, 2.0, 2.0, 2.0, pr.MAROON)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_text("Welcome to the third dimension!", 10, 40, 20, pr.DARKGRAY)
    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
