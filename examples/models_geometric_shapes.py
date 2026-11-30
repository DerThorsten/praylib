"""raylib [models] example - geometric shapes

Ported from raylib/examples/models/models_geometric_shapes.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - geometric shapes")

# Define the camera to look into our 3d world
camera = pr.Camera(
    position=(0.0, 10.0, 10.0),
    target=(0.0, 0.0, 0.0),
    up=(0.0, 1.0, 0.0),
    fovy=45.0,
    projection=pr.CAMERA_PERSPECTIVE,
)

pr.set_target_fps(60)


def frame(dt):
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

    pr.draw_capsule((-3.0, 1.5, -4.0), (-4.0, -1.0, -4.0), 1.2, 8, 8, pr.VIOLET)
    pr.draw_capsule_wires((-3.0, 1.5, -4.0), (-4.0, -1.0, -4.0), 1.2, 8, 8, pr.PURPLE)

    pr.draw_grid(10, 1.0)  # Draw a grid

    pr.end_mode_3d()

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
