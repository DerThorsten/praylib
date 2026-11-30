"""raylib [core] example - 3d camera first person

Ported from raylib/examples/core/core_3d_camera_first_person.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

MAX_COLUMNS = 20

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - 3d camera first person")

# Define the camera to look into our 3d world (position, target, up vector)
camera = pr.Camera(
    position=(0.0, 2.0, 4.0),
    target=(0.0, 2.0, 0.0),
    up=(0.0, 1.0, 0.0),
    fovy=60.0,
    projection=pr.CAMERA_PERSPECTIVE,
)
camera_mode = pr.CAMERA_FIRST_PERSON

# Generates some random columns
heights, positions, colors = [], [], []
for i in range(MAX_COLUMNS):
    h = float(pr.get_random_value(1, 12))
    heights.append(h)
    positions.append((float(pr.get_random_value(-15, 15)), h / 2.0, float(pr.get_random_value(-15, 15))))
    colors.append((pr.get_random_value(20, 255), pr.get_random_value(10, 55), 30, 255))

pr.disable_cursor()  # Limit cursor to relative movement inside the window (browser: after a click)
pr.set_target_fps(60)

MODE_NAMES = [
    (pr.CAMERA_FREE, "FREE"),
    (pr.CAMERA_FIRST_PERSON, "FIRST_PERSON"),
    (pr.CAMERA_THIRD_PERSON, "THIRD_PERSON"),
    (pr.CAMERA_ORBITAL, "ORBITAL"),
]
PROJECTION_NAMES = [(pr.CAMERA_PERSPECTIVE, "PERSPECTIVE"), (pr.CAMERA_ORTHOGRAPHIC, "ORTHOGRAPHIC")]


def name_of(value, names):
    return next((name for v, name in names if v == value), "CUSTOM")


def frame(dt):
    global camera_mode

    # Switch camera mode
    for key, mode in ((pr.KEY_ONE, pr.CAMERA_FREE), (pr.KEY_TWO, pr.CAMERA_FIRST_PERSON),
                      (pr.KEY_THREE, pr.CAMERA_THIRD_PERSON), (pr.KEY_FOUR, pr.CAMERA_ORBITAL)):
        if pr.is_key_pressed(key):
            camera_mode = mode
            camera.up = (0.0, 1.0, 0.0)  # Reset roll

    # Switch camera projection
    if pr.is_key_pressed(pr.KEY_P):
        if camera.projection == pr.CAMERA_PERSPECTIVE:
            # Create isometric view
            camera_mode = pr.CAMERA_THIRD_PERSON
            # Note: The target distance is related to the render distance in the orthographic projection
            camera.position = (0.0, 2.0, -100.0)
            camera.target = (0.0, 2.0, 0.0)
            camera.up = (0.0, 1.0, 0.0)
            camera.projection = pr.CAMERA_ORTHOGRAPHIC
            camera.fovy = 20.0  # near plane width in CAMERA_ORTHOGRAPHIC
            pr.camera_yaw(camera, -135 * pr.DEG2RAD, True)
            pr.camera_pitch(camera, -45 * pr.DEG2RAD, True, True, False)
        elif camera.projection == pr.CAMERA_ORTHOGRAPHIC:
            # Reset to default view
            camera_mode = pr.CAMERA_THIRD_PERSON
            camera.position = (0.0, 2.0, 10.0)
            camera.target = (0.0, 2.0, 0.0)
            camera.up = (0.0, 1.0, 0.0)
            camera.projection = pr.CAMERA_PERSPECTIVE
            camera.fovy = 60.0

    # Update camera computes movement internally depending on the camera mode
    pr.update_camera(camera, camera_mode)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_plane((0.0, 0.0, 0.0), (32.0, 32.0), pr.LIGHTGRAY)  # Draw ground
    pr.draw_cube((-16.0, 2.5, 0.0), 1.0, 5.0, 32.0, pr.BLUE)  # Draw a blue wall
    pr.draw_cube((16.0, 2.5, 0.0), 1.0, 5.0, 32.0, pr.LIME)  # Draw a green wall
    pr.draw_cube((0.0, 2.5, 16.0), 32.0, 5.0, 1.0, pr.GOLD)  # Draw a yellow wall

    # Draw some cubes around
    for pos, h, color in zip(positions, heights, colors):
        pr.draw_cube(pos, 2.0, h, 2.0, color)
        pr.draw_cube_wires(pos, 2.0, h, 2.0, pr.MAROON)

    # Draw player cube
    if camera_mode == pr.CAMERA_THIRD_PERSON:
        pr.draw_cube(camera.target, 0.5, 0.5, 0.5, pr.PURPLE)
        pr.draw_cube_wires(camera.target, 0.5, 0.5, 0.5, pr.DARKPURPLE)
    pr.end_mode_3d()

    # Draw info boxes
    pr.draw_rectangle(5, 5, 330, 100, pr.fade(pr.SKYBLUE, 0.5))
    pr.draw_rectangle_lines(5, 5, 330, 100, pr.BLUE)

    pr.draw_text("Camera controls:", 15, 15, 10, pr.BLACK)
    pr.draw_text("- Move keys: W, A, S, D, Space, Left-Ctrl", 15, 30, 10, pr.BLACK)
    pr.draw_text("- Look around: arrow keys or mouse", 15, 45, 10, pr.BLACK)
    pr.draw_text("- Camera mode keys: 1, 2, 3, 4", 15, 60, 10, pr.BLACK)
    pr.draw_text("- Zoom keys: num-plus, num-minus or mouse scroll", 15, 75, 10, pr.BLACK)
    pr.draw_text("- Camera projection key: P", 15, 90, 10, pr.BLACK)

    pr.draw_rectangle(600, 5, 195, 100, pr.fade(pr.SKYBLUE, 0.5))
    pr.draw_rectangle_lines(600, 5, 195, 100, pr.BLUE)

    p, t, u = camera.position, camera.target, camera.up
    pr.draw_text("Camera status:", 610, 15, 10, pr.BLACK)
    pr.draw_text(f"- Mode: {name_of(camera_mode, MODE_NAMES)}", 610, 30, 10, pr.BLACK)
    pr.draw_text(f"- Projection: {name_of(camera.projection, PROJECTION_NAMES)}", 610, 45, 10, pr.BLACK)
    pr.draw_text(f"- Position: ({p.x:06.3f}, {p.y:06.3f}, {p.z:06.3f})", 610, 60, 10, pr.BLACK)
    pr.draw_text(f"- Target: ({t.x:06.3f}, {t.y:06.3f}, {t.z:06.3f})", 610, 75, 10, pr.BLACK)
    pr.draw_text(f"- Up: ({u.x:06.3f}, {u.y:06.3f}, {u.z:06.3f})", 610, 90, 10, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
