"""raylib [models] example - orthographic projection

Ported from raylib/examples/models/models_orthographic_projection.c
(original by Max Danielsson and Ramon Santamaria, zlib license).
"""
import praylib as pr

FOVY_PERSPECTIVE = 45.0
WIDTH_ORTHOGRAPHIC = 10.0

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - orthographic projection")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(0.0, 10.0, 10.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=FOVY_PERSPECTIVE, projection=pr.CAMERA_PERSPECTIVE)

pr.set_target_fps(60)


def frame(dt):
    # Update
    if pr.is_key_pressed(pr.KEY_SPACE):
        if camera.projection == pr.CAMERA_PERSPECTIVE:
            camera.fovy = WIDTH_ORTHOGRAPHIC
            camera.projection = pr.CAMERA_ORTHOGRAPHIC
        else:
            camera.fovy = FOVY_PERSPECTIVE
            camera.projection = pr.CAMERA_PERSPECTIVE

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    pr.draw_cube((-4.0, 0.0, 2.0), 2.0, 5.0, 2.0, pr.RED)
    pr.draw_cube_wires((-4.0, 0.0, 2.0), 2.0, 5.0, 2.0, pr.GOLD)
    pr.draw_cube_wires((-4.0, 0.0, -2.0), 3.0, 6.0, 2.0, pr.MAROON)

    pr.draw_sphere((-1.0, 0.0, -2.0), 1.0, pr.GREEN)
    pr.draw_sphere_wires((1.0, 0.0, 2.0), 2.0, 16, 16, pr.LIME)

    pr.draw_cylinder((4.0, 0.0, -2.0), 1.0, 2.0, 3.0, 4, pr.SKYBLUE)
    pr.draw_cylinder_wires((4.0, 0.0, -2.0), 1.0, 2.0, 3.0, 4, pr.DARKBLUE)
    pr.draw_cylinder_wires((4.5, -1.0, 2.0), 1.0, 1.0, 2.0, 6, pr.BROWN)

    pr.draw_cylinder((1.0, 0.0, -4.0), 0.0, 1.5, 3.0, 8, pr.GOLD)
    pr.draw_cylinder_wires((1.0, 0.0, -4.0), 0.0, 1.5, 3.0, 8, pr.PINK)

    pr.draw_grid(10, 1.0)  # Draw a grid

    pr.end_mode_3d()

    pr.draw_text("Press Spacebar to switch camera type", 10, pr.get_screen_height() - 30, 20, pr.DARKGRAY)

    if camera.projection == pr.CAMERA_ORTHOGRAPHIC:
        pr.draw_text("ORTHOGRAPHIC", 10, 40, 20, pr.BLACK)
    elif camera.projection == pr.CAMERA_PERSPECTIVE:
        pr.draw_text("PERSPECTIVE", 10, 40, 20, pr.BLACK)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
