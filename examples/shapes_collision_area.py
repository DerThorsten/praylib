"""raylib [shapes] example - collision area

Ported from raylib/examples/shapes/shapes_collision_area.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - collision area")

# Box A: Moving box
box_a = pr.Rectangle(10, pr.get_screen_height() / 2.0 - 50, 200, 100)
box_a_speed_x = 4

# Box B: Mouse moved box
box_b = pr.Rectangle(pr.get_screen_width() / 2.0 - 30, pr.get_screen_height() / 2.0 - 30, 60, 60)

box_collision = pr.Rectangle()  # Collision rectangle

SCREEN_UPPER_LIMIT = 40  # Top menu limits

pause = False      # Movement pause
collision = False  # Collision detection

pr.set_target_fps(60)


def frame(dt):
    global box_a_speed_x, box_collision, pause, collision

    # Update
    # Move box if not paused
    if not pause:
        box_a.x += box_a_speed_x

    # Bounce box on x screen limits
    if box_a.x + box_a.width >= pr.get_screen_width() or box_a.x <= 0:
        box_a_speed_x *= -1

    # Update player-controlled-box (box02)
    box_b.x = pr.get_mouse_x() - box_b.width / 2
    box_b.y = pr.get_mouse_y() - box_b.height / 2

    # Make sure Box B does not go out of move area limits
    if box_b.x + box_b.width >= pr.get_screen_width():
        box_b.x = pr.get_screen_width() - box_b.width
    elif box_b.x <= 0:
        box_b.x = 0

    if box_b.y + box_b.height >= pr.get_screen_height():
        box_b.y = pr.get_screen_height() - box_b.height
    elif box_b.y <= SCREEN_UPPER_LIMIT:
        box_b.y = float(SCREEN_UPPER_LIMIT)

    # Check boxes collision
    collision = pr.check_collision_recs(box_a, box_b)

    # Get collision rectangle (only on collision)
    if collision:
        box_collision = pr.get_collision_rec(box_a, box_b)

    # Pause Box A movement
    if pr.is_key_pressed(pr.KEY_SPACE):
        pause = not pause

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_UPPER_LIMIT, pr.RED if collision else pr.BLACK)

    pr.draw_rectangle_rec(box_a, pr.GOLD)
    pr.draw_rectangle_rec(box_b, pr.BLUE)

    if collision:
        # Draw collision area
        pr.draw_rectangle_rec(box_collision, pr.LIME)

        # Draw collision message
        pr.draw_text("COLLISION!", pr.get_screen_width() // 2 - pr.measure_text("COLLISION!", 20) // 2,
                     SCREEN_UPPER_LIMIT // 2 - 10, 20, pr.BLACK)

        # Draw collision area
        area = int(box_collision.width) * int(box_collision.height)
        pr.draw_text(f"Collision Area: {area}", pr.get_screen_width() // 2 - 100, SCREEN_UPPER_LIMIT + 10, 20, pr.BLACK)

    # Draw help instructions
    pr.draw_text("Press SPACE to PAUSE/RESUME", 20, SCREEN_HEIGHT - 35, 20, pr.LIGHTGRAY)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
