"""raylib [core] example - 3d picking

Ported from raylib/examples/core/core_3d_picking.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - 3d picking")

# Define the camera to look into our 3d world
camera = pr.Camera(
    position=(10.0, 10.0, 10.0),
    target=(0.0, 0.0, 0.0),
    up=(0.0, 1.0, 0.0),
    fovy=45.0,
    projection=pr.CAMERA_PERSPECTIVE,
)

cube_position = pr.Vector3(0.0, 1.0, 0.0)
cube_size = pr.Vector3(2.0, 2.0, 2.0)

ray = pr.Ray()  # Picking line ray
collision = pr.RayCollision()  # Ray collision hit info

pr.set_target_fps(60)


def frame(dt):
    global ray, collision

    # Update
    if pr.is_cursor_hidden():
        pr.update_camera(camera, pr.CAMERA_FIRST_PERSON)

    # Toggle camera controls
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_RIGHT):
        if pr.is_cursor_hidden():
            pr.enable_cursor()
        else:
            pr.disable_cursor()

    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        if not collision.hit:
            ray = pr.get_screen_to_world_ray(pr.get_mouse_position(), camera)

            # Check collision between ray and box
            half = cube_size * 0.5
            collision = pr.get_ray_collision_box(
                ray, pr.BoundingBox(min=cube_position - half, max=cube_position + half))
        else:
            collision.hit = False

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    if collision.hit:
        pr.draw_cube(cube_position, cube_size.x, cube_size.y, cube_size.z, pr.RED)
        pr.draw_cube_wires(cube_position, cube_size.x, cube_size.y, cube_size.z, pr.MAROON)
        pr.draw_cube_wires(cube_position, cube_size.x + 0.2, cube_size.y + 0.2, cube_size.z + 0.2, pr.GREEN)
    else:
        pr.draw_cube(cube_position, cube_size.x, cube_size.y, cube_size.z, pr.GRAY)
        pr.draw_cube_wires(cube_position, cube_size.x, cube_size.y, cube_size.z, pr.DARKGRAY)

    pr.draw_ray(ray, pr.MAROON)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_text("Try clicking on the box with your mouse!", 240, 10, 20, pr.DARKGRAY)

    if collision.hit:
        pr.draw_text("BOX SELECTED", (SCREEN_WIDTH - pr.measure_text("BOX SELECTED", 30)) // 2,
                     int(SCREEN_HEIGHT * 0.1), 30, pr.GREEN)

    pr.draw_text("Right click mouse to toggle camera controls", 10, 430, 10, pr.GRAY)
    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
