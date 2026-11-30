"""raylib [core] example - input virtual controls

Ported from raylib/examples/core/core_input_virtual_controls.c (original by GreenSnakeLinux, zlib license).
"""
import praylib as pr

# PadButton
BUTTON_NONE = -1
BUTTON_UP, BUTTON_LEFT, BUTTON_RIGHT, BUTTON_DOWN = range(4)

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - input virtual controls")

pad_position = pr.Vector2(100, 350)
BUTTON_RADIUS = 30

button_positions = [
    pr.Vector2(pad_position.x, pad_position.y - BUTTON_RADIUS * 1.5),  # Up
    pr.Vector2(pad_position.x - BUTTON_RADIUS * 1.5, pad_position.y),  # Left
    pr.Vector2(pad_position.x + BUTTON_RADIUS * 1.5, pad_position.y),  # Right
    pr.Vector2(pad_position.x, pad_position.y + BUTTON_RADIUS * 1.5),  # Down
]

up, left, right, down = button_positions
arrow_tris = [
    [(up.x, up.y - 12), (up.x - 9, up.y + 9), (up.x + 9, up.y + 9)],                  # Up
    [(left.x + 9, left.y - 9), (left.x - 12, left.y), (left.x + 9, left.y + 9)],      # Left
    [(right.x + 12, right.y), (right.x - 9, right.y - 9), (right.x - 9, right.y + 9)],  # Right
    [(down.x - 9, down.y - 9), (down.x, down.y + 12), (down.x + 9, down.y - 9)],      # Down
]

button_label_colors = [
    pr.YELLOW,  # Up
    pr.BLUE,    # Left
    pr.RED,     # Right
    pr.GREEN,   # Down
]

player_position = pr.Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
PLAYER_SPEED = 75

pr.set_target_fps(60)


def frame(dt):
    # Update
    if pr.get_touch_point_count() > 0:
        input_position = pr.get_touch_position(0)  # Use touch position
    else:
        input_position = pr.get_mouse_position()  # Use mouse position

    # Reset pressed button to none
    pressed_button = BUTTON_NONE

    # Make sure user is pressing left mouse button if they're from desktop
    if pr.get_touch_point_count() > 0 or pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT):
        # Find nearest D-Pad button to the input position
        for i, pos in enumerate(button_positions):
            dist_x = abs(pos.x - input_position.x)
            dist_y = abs(pos.y - input_position.y)
            if dist_x + dist_y < BUTTON_RADIUS:
                pressed_button = i
                break

    # Move player according to pressed button
    step = PLAYER_SPEED * pr.get_frame_time()
    if pressed_button == BUTTON_UP:
        player_position.y -= step
    elif pressed_button == BUTTON_LEFT:
        player_position.x -= step
    elif pressed_button == BUTTON_RIGHT:
        player_position.x += step
    elif pressed_button == BUTTON_DOWN:
        player_position.y += step

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw world
    pr.draw_circle_v(player_position, 50, pr.MAROON)

    # Draw GUI
    for i, pos in enumerate(button_positions):
        pr.draw_circle_v(pos, BUTTON_RADIUS, pr.DARKGRAY if i == pressed_button else pr.BLACK)
        pr.draw_triangle(*arrow_tris[i], button_label_colors[i])

    pr.draw_text("move the player with D-Pad buttons", 10, 10, 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
