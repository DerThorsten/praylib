"""raylib [core] example - world screen

Ported from raylib/examples/core/core_world_screen.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - world screen")

# Define the camera to look into our 3d world
camera = pr.Camera(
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
    pr.update_camera(camera, pr.CAMERA_THIRD_PERSON)

    # Calculate cube screen space position (with a little offset to be in top)
    cube_screen_position = pr.get_world_to_screen(
        (cube_position.x, cube_position.y + 2.5, cube_position.z), camera)
    sx, sy = int(cube_screen_position.x), int(cube_screen_position.y)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_cube(cube_position, 2.0, 2.0, 2.0, pr.RED)
    pr.draw_cube_wires(cube_position, 2.0, 2.0, 2.0, pr.MAROON)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_text("Enemy: 100/100", sx - pr.measure_text("Enemy: 100/100", 20) // 2, sy, 20, pr.BLACK)

    pr.draw_text(f"Cube position in screen space coordinates: [{sx}, {sy}]", 10, 10, 20, pr.LIME)
    pr.draw_text("Text 2d should be always on top of the cube", 10, 40, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
