"""raylib [core] example - 3d camera split screen

Ported from raylib/examples/core/core_3d_camera_split_screen.c (original by Jeffery Myers, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - 3d camera split screen")

# Setup player 1 camera and screen
camera_player1 = pr.Camera(fovy=45.0, up=(0, 1.0, 0), target=(0, 1.0, 0), position=(0, 1.0, -3.0))
screen_player1 = pr.load_render_texture(SCREEN_WIDTH // 2, SCREEN_HEIGHT)

# Setup player two camera and screen
camera_player2 = pr.Camera(fovy=45.0, up=(0, 1.0, 0), target=(0, 3.0, 0), position=(-3.0, 3.0, 0))
screen_player2 = pr.load_render_texture(SCREEN_WIDTH // 2, SCREEN_HEIGHT)

# Build a flipped rectangle the size of the split view to use for drawing later
split_screen_rect = pr.Rectangle(0.0, 0.0, screen_player1.texture.width, -screen_player1.texture.height)

# Grid data
COUNT = 5
SPACING = 4

pr.set_target_fps(60)


def draw_scene(camera, label, label_color):
    pr.clear_background(pr.SKYBLUE)

    pr.begin_mode_3d(camera)

    # Draw scene: grid of cube trees on a plane to make a "world"
    pr.draw_plane((0, 0, 0), (50, 50), pr.BEIGE)  # Simple world plane

    for x in range(-COUNT * SPACING, COUNT * SPACING + 1, SPACING):
        for z in range(-COUNT * SPACING, COUNT * SPACING + 1, SPACING):
            pr.draw_cube((x, 1.5, z), 1, 1, 1, pr.LIME)
            pr.draw_cube((x, 0.5, z), 0.25, 1, 0.25, pr.BROWN)

    # Draw a cube at each player's position
    pr.draw_cube(camera_player1.position, 1, 1, 1, pr.RED)
    pr.draw_cube(camera_player2.position, 1, 1, 1, pr.BLUE)

    pr.end_mode_3d()

    pr.draw_rectangle(0, 0, pr.get_screen_width() // 2, 40, pr.fade(pr.RAYWHITE, 0.8))
    pr.draw_text(label, 10, 10, 20, label_color)


def frame(dt):
    # Update
    # If anyone moves this frame, how far will they move based on the time since the last frame
    # this moves things at 10 world units per second, regardless of the actual FPS
    offset_this_frame = 10.0 * pr.get_frame_time()

    # Move Player1 forward and backwards (no turning)
    if pr.is_key_down(pr.KEY_W):
        camera_player1.position.z += offset_this_frame
        camera_player1.target.z += offset_this_frame
    elif pr.is_key_down(pr.KEY_S):
        camera_player1.position.z -= offset_this_frame
        camera_player1.target.z -= offset_this_frame

    # Move Player2 forward and backwards (no turning)
    if pr.is_key_down(pr.KEY_UP):
        camera_player2.position.x += offset_this_frame
        camera_player2.target.x += offset_this_frame
    elif pr.is_key_down(pr.KEY_DOWN):
        camera_player2.position.x -= offset_this_frame
        camera_player2.target.x -= offset_this_frame

    # Draw
    # Draw Player1 view to the render texture
    pr.begin_texture_mode(screen_player1)
    draw_scene(camera_player1, "PLAYER1: W/S to move", pr.MAROON)
    pr.end_texture_mode()

    # Draw Player2 view to the render texture
    pr.begin_texture_mode(screen_player2)
    draw_scene(camera_player2, "PLAYER2: UP/DOWN to move", pr.DARKBLUE)
    pr.end_texture_mode()

    # Draw both views render textures to the screen side by side
    pr.begin_drawing()
    pr.clear_background(pr.BLACK)
    pr.draw_texture_rec(screen_player1.texture, split_screen_rect, (0, 0), pr.WHITE)
    pr.draw_texture_rec(screen_player2.texture, split_screen_rect, (SCREEN_WIDTH / 2.0, 0), pr.WHITE)
    pr.draw_rectangle(pr.get_screen_width() // 2 - 2, 0, 4, pr.get_screen_height(), pr.LIGHTGRAY)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
