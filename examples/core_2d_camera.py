"""raylib [core] example - 2d camera

Ported from raylib/examples/core/core_2d_camera.c (original by Ramon Santamaria, zlib license).
"""
import math

import praylib as pr

MAX_BUILDINGS = 100

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - 2d camera")

player = pr.Rectangle(400, 280, 40, 40)
buildings = []
build_colors = []

spacing = 0
for i in range(MAX_BUILDINGS):
    width = float(pr.get_random_value(50, 200))
    height = float(pr.get_random_value(100, 800))
    buildings.append(pr.Rectangle(-6000.0 + spacing, SCREEN_HEIGHT - 130.0 - height, width, height))
    spacing += int(width)

    build_colors.append(pr.Color(pr.get_random_value(200, 240), pr.get_random_value(200, 240),
                                 pr.get_random_value(200, 250), 255))

camera = pr.Camera2D(
    target=(player.x + 20.0, player.y + 20.0),
    offset=(pr.get_render_width() / 2.0, pr.get_render_height() / 2.0),
    rotation=0.0,
    zoom=1.0,
)

pr.set_target_fps(60)


def frame(dt):
    # Update
    # Player movement
    if pr.is_key_down(pr.KEY_RIGHT):
        player.x += 2
    elif pr.is_key_down(pr.KEY_LEFT):
        player.x -= 2

    # Camera target follows player
    camera.target = (player.x + 20, player.y + 20)

    # Camera rotation controls
    if pr.is_key_down(pr.KEY_A):
        camera.rotation -= 1
    elif pr.is_key_down(pr.KEY_S):
        camera.rotation += 1

    # Limit camera rotation to 80 degrees (-40 to 40)
    camera.rotation = min(max(camera.rotation, -40), 40)

    # Camera zoom controls
    # Uses log scaling to provide consistent zoom speed
    camera.zoom = math.exp(math.log(camera.zoom) + pr.get_mouse_wheel_move() * 0.1)
    camera.zoom = min(max(camera.zoom, 0.1), 3.0)

    # Camera reset (zoom and rotation)
    if pr.is_key_pressed(pr.KEY_R):
        camera.zoom = 1.0
        camera.rotation = 0.0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_2d(camera)
    pr.draw_rectangle(-6000, 320, 13000, 8000, pr.DARKGRAY)

    for building, color in zip(buildings, build_colors):
        pr.draw_rectangle_rec(building, color)

    pr.draw_rectangle_rec(player, pr.RED)

    tx, ty = int(camera.target.x), int(camera.target.y)
    pr.draw_line(tx, -SCREEN_HEIGHT * 10, tx, SCREEN_HEIGHT * 10, pr.GREEN)
    pr.draw_line(-SCREEN_WIDTH * 10, ty, SCREEN_WIDTH * 10, ty, pr.GREEN)
    pr.end_mode_2d()

    pr.draw_text("SCREEN AREA", 640, 10, 20, pr.RED)

    pr.draw_rectangle(0, 0, SCREEN_WIDTH, 5, pr.RED)
    pr.draw_rectangle(0, 5, 5, SCREEN_HEIGHT - 10, pr.RED)
    pr.draw_rectangle(SCREEN_WIDTH - 5, 5, 5, SCREEN_HEIGHT - 10, pr.RED)
    pr.draw_rectangle(0, SCREEN_HEIGHT - 5, SCREEN_WIDTH, 5, pr.RED)

    pr.draw_rectangle(10, 10, 250, 113, pr.fade(pr.SKYBLUE, 0.5))
    pr.draw_rectangle_lines(10, 10, 250, 113, pr.BLUE)

    pr.draw_text("Free 2D camera controls:", 20, 20, 10, pr.BLACK)
    pr.draw_text("- Right/Left to move player", 40, 40, 10, pr.DARKGRAY)
    pr.draw_text("- Mouse Wheel to Zoom in-out", 40, 60, 10, pr.DARKGRAY)
    pr.draw_text("- A / S to Rotate", 40, 80, 10, pr.DARKGRAY)
    pr.draw_text("- R to reset Zoom and Rotation", 40, 100, 10, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
