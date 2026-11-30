"""raylib [core] example - 3d camera free

Ported from raylib/examples/core/core_3d_camera_free.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - 3d camera free")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(10.0, 10.0, 10.0),  # Camera position
    target=(0.0, 0.0, 0.0),       # Camera looking at point
    up=(0.0, 1.0, 0.0),           # Camera up vector (rotation towards target)
    fovy=45.0,                    # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,  # Camera projection type
)

cube_position = pr.Vector3(0.0, 0.0, 0.0)

pr.disable_cursor()  # Limit cursor to relative movement inside the window

pr.set_target_fps(60)


def frame(dt):
    # Update
    pr.update_camera(camera, pr.CAMERA_FREE)

    if pr.is_key_pressed(pr.KEY_Z):
        camera.target = (0.0, 0.0, 0.0)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_cube(cube_position, 2.0, 2.0, 2.0, pr.RED)
    pr.draw_cube_wires(cube_position, 2.0, 2.0, 2.0, pr.MAROON)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_rectangle(10, 10, 320, 93, pr.fade(pr.SKYBLUE, 0.5))
    pr.draw_rectangle_lines(10, 10, 320, 93, pr.BLUE)

    pr.draw_text("Free camera default controls:", 20, 20, 10, pr.BLACK)
    pr.draw_text("- Mouse Wheel to Zoom in-out", 40, 40, 10, pr.DARKGRAY)
    pr.draw_text("- Mouse Wheel Pressed to Pan", 40, 60, 10, pr.DARKGRAY)
    pr.draw_text("- Z to zoom to (0, 0, 0)", 40, 80, 10, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
