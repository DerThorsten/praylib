"""raylib [shapes] example - basic shapes

Ported from raylib/examples/shapes/shapes_basic_shapes.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - basic shapes")

rotation = 0.0

pr.set_target_fps(60)


def frame(dt):
    global rotation

    # Update
    rotation += 0.2

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("some basic shapes available on raylib", 20, 20, 20, pr.DARKGRAY)

    # Circle shapes and lines
    pr.draw_circle(SCREEN_WIDTH // 5, 120, 35, pr.DARKBLUE)
    pr.draw_circle_gradient((SCREEN_WIDTH / 5.0, 220.0), 60, pr.GREEN, pr.SKYBLUE)
    pr.draw_circle_lines(SCREEN_WIDTH // 5, 340, 80, pr.DARKBLUE)
    pr.draw_ellipse(SCREEN_WIDTH // 5, 120, 25, 20, pr.YELLOW)
    pr.draw_ellipse_lines(SCREEN_WIDTH // 5, 120, 30, 25, pr.YELLOW)

    # Rectangle shapes and lines
    pr.draw_rectangle(SCREEN_WIDTH // 4 * 2 - 60, 100, 120, 60, pr.RED)
    pr.draw_rectangle_gradient_h(SCREEN_WIDTH // 4 * 2 - 90, 170, 180, 130, pr.MAROON, pr.GOLD)
    pr.draw_rectangle_lines(SCREEN_WIDTH // 4 * 2 - 40, 320, 80, 60, pr.ORANGE)  # NOTE: Uses QUADS internally, not lines

    # Triangle shapes and lines
    x = SCREEN_WIDTH / 4.0 * 3.0
    pr.draw_triangle((x, 80.0), (x - 60.0, 150.0), (x + 60.0, 150.0), pr.VIOLET)
    pr.draw_triangle_lines((x, 160.0), (x - 20.0, 230.0), (x + 20.0, 230.0), pr.DARKBLUE)

    # Polygon shapes and lines
    pr.draw_poly((x, 330), 6, 80, rotation, pr.BROWN)
    pr.draw_poly_lines((x, 330), 6, 90, rotation, pr.BROWN)
    pr.draw_poly_lines_ex((x, 330), 6, 85, rotation, 6, pr.BEIGE)

    # NOTE: We draw all LINES based shapes together to optimize internal drawing,
    # this way, all LINES are rendered in a single draw pass
    pr.draw_line(18, 42, SCREEN_WIDTH - 18, 42, pr.BLACK)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
