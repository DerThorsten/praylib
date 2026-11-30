"""raylib [shapes] example - colors palette

Ported from raylib/examples/shapes/shapes_colors_palette.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - colors palette")

COLOR_NAMES = [
    "DARKGRAY", "MAROON", "ORANGE", "DARKGREEN", "DARKBLUE", "DARKPURPLE",
    "DARKBROWN", "GRAY", "RED", "GOLD", "LIME", "BLUE", "VIOLET", "BROWN",
    "LIGHTGRAY", "PINK", "YELLOW", "GREEN", "SKYBLUE", "PURPLE", "BEIGE"]
colors = [getattr(pr, name) for name in COLOR_NAMES]

# Fills colors_recs data (for every rectangle)
colors_recs = [
    pr.Rectangle(20.0 + 100.0 * (i % 7) + 10.0 * (i % 7),
                 80.0 + 100.0 * (i // 7) + 10.0 * (i / 7),
                 100.0, 100.0)
    for i in range(len(colors))
]

pr.set_target_fps(60)


def frame(dt):
    # Update
    mouse_point = pr.get_mouse_position()
    color_state = [pr.check_collision_point_rec(mouse_point, rec) for rec in colors_recs]  # True: mouse hover

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("raylib colors palette", 28, 42, 20, pr.BLACK)
    pr.draw_text("press SPACE to see all colors", pr.get_screen_width() - 180, pr.get_screen_height() - 40, 10, pr.GRAY)

    for rec, color, name, hover in zip(colors_recs, colors, COLOR_NAMES, color_state):  # Draw all rectangles
        pr.draw_rectangle_rec(rec, pr.fade(color, 0.6 if hover else 1.0))

        if pr.is_key_down(pr.KEY_SPACE) or hover:
            pr.draw_rectangle(int(rec.x), int(rec.y + rec.height - 26), int(rec.width), 20, pr.BLACK)
            pr.draw_rectangle_lines_ex(rec, 6, pr.fade(pr.BLACK, 0.3))
            pr.draw_text(name, int(rec.x + rec.width - pr.measure_text(name, 10) - 12),
                         int(rec.y + rec.height - 20), 10, color)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
