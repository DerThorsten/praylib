"""raylib [textures] example - framebuffer rendering

Ported from raylib/examples/textures/textures_framebuffer_rendering.c (original by Jack Boakes, zlib license).
"""
import praylib as pr
from praylib import raymath as rm


def draw_camera_prism(camera, aspect, color):
    length = rm.vector3_distance(camera.position, camera.target)
    # Define the 4 corners of the camera's prism plane sliced at the target in Normalized Device Coordinates
    plane_ndc = [
        (-1.0, -1.0, 1.0),  # Bottom Left
        (1.0, -1.0, 1.0),  # Bottom Right
        (1.0, 1.0, 1.0),  # Top Right
        (-1.0, 1.0, 1.0),  # Top Left
    ]

    # Build the matrices
    view = pr.get_camera_matrix(camera)
    proj = rm.matrix_perspective(camera.fovy * pr.DEG2RAD, aspect, 0.05, length)
    # Combine view and projection so we can reverse the full camera transform
    view_proj = rm.matrix_multiply(view, proj)
    # Invert the view-projection matrix to unproject points from NDC space back into world space
    m = rm.matrix_invert(view_proj)

    # Transform the 4 plane corners from NDC into world space
    corners = []
    for x, y, z in plane_ndc:
        # Multiply NDC position by the inverse view-projection matrix
        # This produces a homogeneous (x, y, z, w) position in world space
        vx = m.m0 * x + m.m4 * y + m.m8 * z + m.m12
        vy = m.m1 * x + m.m5 * y + m.m9 * z + m.m13
        vz = m.m2 * x + m.m6 * y + m.m10 * z + m.m14
        vw = m.m3 * x + m.m7 * y + m.m11 * z + m.m15

        corners.append(pr.Vector3(vx / vw, vy / vw, vz / vw))

    # Draw the far plane sliced at the target
    for i in range(4):
        pr.draw_line_3d(corners[i], corners[(i + 1) % 4], color)

    # Draw the prism lines from the far plane to the camera position
    for corner in corners:
        pr.draw_line_3d(camera.position, corner, color)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
SPLIT_WIDTH = SCREEN_WIDTH // 2
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - framebuffer rendering")

# Camera to look at the 3D world
subject_camera = pr.Camera3D(position=(5, 5, 5), target=(0, 0, 0), up=(0, 1, 0), fovy=45,
                             projection=pr.CAMERA_PERSPECTIVE)

# Camera to observe the subject camera and 3D world
observer_camera = pr.Camera3D(position=(10, 10, 10), target=(0, 0, 0), up=(0, 1, 0), fovy=45,
                              projection=pr.CAMERA_PERSPECTIVE)

# Set up render textures
observer_target = pr.load_render_texture(SPLIT_WIDTH, SCREEN_HEIGHT)
observer_source = pr.Rectangle(0, 0, observer_target.texture.width, -observer_target.texture.height)
observer_dest = pr.Rectangle(0, 0, SPLIT_WIDTH, SCREEN_HEIGHT)

subject_target = pr.load_render_texture(SPLIT_WIDTH, SCREEN_HEIGHT)
subject_source = pr.Rectangle(0, 0, subject_target.texture.width, -subject_target.texture.height)
subject_dest = pr.Rectangle(SPLIT_WIDTH, 0, SPLIT_WIDTH, SCREEN_HEIGHT)
texture_aspect_ratio = subject_target.texture.width / subject_target.texture.height

# Rectangles for cropping render texture
CAPTURE_SIZE = 128.0
crop_source = pr.Rectangle((subject_target.texture.width - CAPTURE_SIZE) / 2,
                           (subject_target.texture.height - CAPTURE_SIZE) / 2, CAPTURE_SIZE, -CAPTURE_SIZE)
crop_dest = pr.Rectangle(SPLIT_WIDTH + 20, 20, CAPTURE_SIZE, CAPTURE_SIZE)

pr.set_target_fps(60)
pr.disable_cursor()


def frame(dt):
    pr.update_camera(observer_camera, pr.CAMERA_FREE)
    pr.update_camera(subject_camera, pr.CAMERA_ORBITAL)

    if pr.is_key_pressed(pr.KEY_R):
        observer_camera.target = pr.Vector3(0, 0, 0)

    # Build LHS observer view texture
    pr.begin_texture_mode(observer_target)
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(observer_camera)
    pr.draw_grid(10, 1.0)
    pr.draw_cube((0, 0, 0), 2, 2, 2, pr.GOLD)
    pr.draw_cube_wires((0, 0, 0), 2, 2, 2, pr.PINK)
    draw_camera_prism(subject_camera, texture_aspect_ratio, pr.GREEN)
    pr.end_mode_3d()

    pr.draw_text("Observer View", 10, observer_target.texture.height - 30, 20, pr.BLACK)
    pr.draw_text("WASD + Mouse to Move", 10, 10, 20, pr.DARKGRAY)
    pr.draw_text("Scroll to Zoom", 10, 30, 20, pr.DARKGRAY)
    pr.draw_text("R to Reset Observer Target", 10, 50, 20, pr.DARKGRAY)

    pr.end_texture_mode()

    # Build RHS subject view texture
    pr.begin_texture_mode(subject_target)
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(subject_camera)
    pr.draw_cube((0, 0, 0), 2, 2, 2, pr.GOLD)
    pr.draw_cube_wires((0, 0, 0), 2, 2, 2, pr.PINK)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_rectangle_lines(int((subject_target.texture.width - CAPTURE_SIZE) / 2),
                            int((subject_target.texture.height - CAPTURE_SIZE) / 2),
                            int(CAPTURE_SIZE), int(CAPTURE_SIZE), pr.GREEN)
    pr.draw_text("Subject View", 10, subject_target.texture.height - 30, 20, pr.BLACK)

    pr.end_texture_mode()

    pr.begin_drawing()
    pr.clear_background(pr.BLACK)

    # Draw observer texture LHS
    pr.draw_texture_pro(observer_target.texture, observer_source, observer_dest, (0, 0), 0, pr.WHITE)

    # Draw subject texture RHS
    pr.draw_texture_pro(subject_target.texture, subject_source, subject_dest, (0, 0), 0, pr.WHITE)

    # Draw the small crop overlay on top
    pr.draw_texture_pro(subject_target.texture, crop_source, crop_dest, (0, 0), 0, pr.WHITE)
    pr.draw_rectangle_lines_ex(crop_dest, 2, pr.BLACK)

    # Draw split screen divider line
    pr.draw_line(SPLIT_WIDTH, 0, SPLIT_WIDTH, SCREEN_HEIGHT, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
