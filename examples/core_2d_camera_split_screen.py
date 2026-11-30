"""raylib [core] example - 2d camera split screen

Ported from raylib/examples/core/core_2d_camera_split_screen.c
(original by Gabriel dos Santos Sanches, zlib license).
"""
import praylib as pr

PLAYER_SIZE = 40

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 440
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - 2d camera split screen")

player1 = pr.Rectangle(200, 200, PLAYER_SIZE, PLAYER_SIZE)
player2 = pr.Rectangle(250, 200, PLAYER_SIZE, PLAYER_SIZE)

offset = pr.Vector2(200.0, 200.0).multiply(pr.get_window_scale_dpi())
camera1 = pr.Camera2D(target=(player1.x, player1.y), offset=offset, rotation=0.0, zoom=1.0)
camera2 = pr.Camera2D(target=(player2.x, player2.y), offset=offset, rotation=0.0, zoom=1.0)

screen_camera1 = pr.load_render_texture(SCREEN_WIDTH // 2, SCREEN_HEIGHT)
screen_camera2 = pr.load_render_texture(SCREEN_WIDTH // 2, SCREEN_HEIGHT)

# Build a flipped rectangle the size of the split view to use for drawing later
split_screen_rect = pr.Rectangle(0.0, 0.0, screen_camera1.texture.width, -screen_camera1.texture.height)

pr.set_target_fps(60)


def draw_scene(camera, label, label_color):
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_2d(camera)
    # Draw full scene with the given camera
    for i in range(SCREEN_WIDTH // PLAYER_SIZE + 1):
        pr.draw_line_v((PLAYER_SIZE * i, 0), (PLAYER_SIZE * i, SCREEN_HEIGHT), pr.LIGHTGRAY)
    for i in range(SCREEN_HEIGHT // PLAYER_SIZE + 1):
        pr.draw_line_v((0, PLAYER_SIZE * i), (SCREEN_WIDTH, PLAYER_SIZE * i), pr.LIGHTGRAY)
    for i in range(SCREEN_WIDTH // PLAYER_SIZE):
        for j in range(SCREEN_HEIGHT // PLAYER_SIZE):
            pr.draw_text(f"[{i},{j}]", 10 + PLAYER_SIZE * i, 15 + PLAYER_SIZE * j, 10, pr.LIGHTGRAY)
    pr.draw_rectangle_rec(player1, pr.RED)
    pr.draw_rectangle_rec(player2, pr.BLUE)
    pr.end_mode_2d()

    pr.draw_rectangle(0, 0, pr.get_screen_width() // 2, 30, pr.fade(pr.RAYWHITE, 0.6))
    pr.draw_text(label, 10, 10, 10, label_color)


def frame(dt):
    # Update
    if pr.is_key_down(pr.KEY_S):
        player1.y += 3.0
    elif pr.is_key_down(pr.KEY_W):
        player1.y -= 3.0
    if pr.is_key_down(pr.KEY_D):
        player1.x += 3.0
    elif pr.is_key_down(pr.KEY_A):
        player1.x -= 3.0

    if pr.is_key_down(pr.KEY_UP):
        player2.y -= 3.0
    elif pr.is_key_down(pr.KEY_DOWN):
        player2.y += 3.0
    if pr.is_key_down(pr.KEY_RIGHT):
        player2.x += 3.0
    elif pr.is_key_down(pr.KEY_LEFT):
        player2.x -= 3.0

    camera1.target = (player1.x, player1.y)
    camera2.target = (player2.x, player2.y)

    # Draw
    pr.begin_texture_mode(screen_camera1)
    draw_scene(camera1, "PLAYER1: W/S/A/D to move", pr.MAROON)
    pr.end_texture_mode()

    pr.begin_texture_mode(screen_camera2)
    draw_scene(camera2, "PLAYER2: UP/DOWN/LEFT/RIGHT to move", pr.DARKBLUE)
    pr.end_texture_mode()

    # Draw both views render textures to the screen side by side
    pr.begin_drawing()
    pr.clear_background(pr.BLACK)
    pr.draw_texture_rec(screen_camera1.texture, split_screen_rect, (0, 0), pr.WHITE)
    pr.draw_texture_rec(screen_camera2.texture, split_screen_rect, (SCREEN_WIDTH / 2.0, 0), pr.WHITE)
    pr.draw_rectangle(pr.get_screen_width() // 2 - 2, 0, 4, pr.get_screen_height(), pr.LIGHTGRAY)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
