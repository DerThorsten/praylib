"""raylib [shapes] example - rectangle scaling

Ported from raylib/examples/shapes/shapes_rectangle_scaling.c (original by Vlad Adrian (@demizdor) and Ramon Santamaria (@raysan5), zlib license).
"""
import praylib as pr

MOUSE_SCALE_MARK_SIZE = 12

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - rectangle scaling")

rec = pr.Rectangle(100, 100, 200, 80)

mouse_scale_ready = False
mouse_scale_mode = False

pr.set_target_fps(60)


def frame(dt):
    global mouse_scale_ready, mouse_scale_mode

    # Update
    mouse_position = pr.get_mouse_position()

    mark = (rec.x + rec.width - MOUSE_SCALE_MARK_SIZE, rec.y + rec.height - MOUSE_SCALE_MARK_SIZE,
            MOUSE_SCALE_MARK_SIZE, MOUSE_SCALE_MARK_SIZE)
    if pr.check_collision_point_rec(mouse_position, mark):
        mouse_scale_ready = True
        if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
            mouse_scale_mode = True
    else:
        mouse_scale_ready = False

    if mouse_scale_mode:
        mouse_scale_ready = True

        rec.width = mouse_position.x - rec.x
        rec.height = mouse_position.y - rec.y

        # Check minimum rec size
        rec.width = max(rec.width, MOUSE_SCALE_MARK_SIZE)
        rec.height = max(rec.height, MOUSE_SCALE_MARK_SIZE)

        # Check maximum rec size
        rec.width = min(rec.width, pr.get_screen_width() - rec.x)
        rec.height = min(rec.height, pr.get_screen_height() - rec.y)

        if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
            mouse_scale_mode = False

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("Scale rectangle dragging from bottom-right corner!", 10, 10, 20, pr.GRAY)

    pr.draw_rectangle_rec(rec, pr.fade(pr.GREEN, 0.5))

    if mouse_scale_ready:
        pr.draw_rectangle_lines_ex(rec, 1, pr.RED)
        pr.draw_triangle((rec.x + rec.width - MOUSE_SCALE_MARK_SIZE, rec.y + rec.height),
                         (rec.x + rec.width, rec.y + rec.height),
                         (rec.x + rec.width, rec.y + rec.height - MOUSE_SCALE_MARK_SIZE), pr.RED)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
