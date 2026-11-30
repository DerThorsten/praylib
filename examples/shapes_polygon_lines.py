"""raylib [shapes] example - polygon lines

Ported from raylib/examples/shapes/shapes_polygon_lines.c (original by Matthew Roush (@MatthewRoush), zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - polygon lines")

thick = 2
rotation = 0.0

pr.set_target_fps(60)


def frame(dt):
    global thick, rotation

    # Update
    if pr.is_key_pressed(pr.KEY_UP):
        thick += 1
    if pr.is_key_pressed(pr.KEY_DOWN):
        thick -= 1

    thick = min(max(thick, 1), 60)

    rotation += (360.0 / 10.0) * pr.get_frame_time()

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text(f"thick = {thick}", 10, 280, 20, pr.LIME)

    # The square and circle outlines in the top left should match
    # The fist pair of outlines are drawn using `DrawRectangleLinesEx()` and `DrawCircleLinesEx()`
    # The second pair are drawn using `DrawPolyLinesEx()` with parameters that should visually match the first pair

    pr.draw_text("These should look identical!", 10, 10, 20, pr.MAROON)

    # Outline pair 1
    pr.draw_rectangle(10, 40, 50, 50, pr.LIGHTGRAY)
    pr.draw_rectangle_lines_ex((10, 40, 50, 50), thick, pr.RED)

    pr.draw_circle(95, 65, 25, pr.LIGHTGRAY)
    pr.draw_circle_lines_ex((95, 65), 25, thick, pr.RED)

    pr.draw_text("DrawRectangleLinesEx() and DrawCircleLinesEx()", 130, 60, 10, pr.BLACK)

    # Outline pair 2
    pr.draw_poly((35, 125), 4, 35.355, 45, pr.LIGHTGRAY)
    pr.draw_poly_lines_ex((35, 125), 4, 35.355, 45, thick, pr.RED)

    pr.draw_poly((95, 125), 36, 25, 0, pr.LIGHTGRAY)
    pr.draw_poly_lines_ex((95, 125), 36, 25, 0, thick, pr.RED)

    pr.draw_text("DrawPolyLinesEx()", 130, 120, 10, pr.BLACK)

    # Some other shapes, all of these outlines should have the same looking thickness
    for sides, center in [(3, (290, 220)), (4, (430, 220)), (5, (570, 220)), (6, (710, 220)),
                          (7, (290, 360)), (8, (430, 360)), (9, (570, 360)), (10, (710, 360))]:
        pr.draw_poly(center, sides, 60, rotation, pr.LIGHTGRAY)
        pr.draw_poly_lines_ex(center, sides, 60, rotation, thick, pr.BLUE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
