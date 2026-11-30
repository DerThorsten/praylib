"""raylib [core] example - drop files

Ported from raylib/examples/core/core_drop_files.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

MAX_FILEPATH_RECORDED = 4096

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - drop files")

file_paths = []  # we register a maximum of MAX_FILEPATH_RECORDED file paths

pr.set_target_fps(60)


def frame(dt):
    # Update
    if pr.is_file_dropped():
        for path in pr.load_dropped_files():
            if len(file_paths) < MAX_FILEPATH_RECORDED - 1:
                file_paths.append(path)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if not file_paths:
        pr.draw_text("Drop your files to this window!", 100, 40, 20, pr.DARKGRAY)
    else:
        pr.draw_text("Dropped files:", 100, 40, 20, pr.DARKGRAY)
        for i, path in enumerate(file_paths):
            pr.draw_rectangle(0, 85 + 40 * i, SCREEN_WIDTH, 40, pr.fade(pr.LIGHTGRAY, 0.5 if i % 2 == 0 else 0.3))
            pr.draw_text(path, 120, 100 + 40 * i, 10, pr.GRAY)
        pr.draw_text("Drop new files...", 100, 110 + 40 * len(file_paths), 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
