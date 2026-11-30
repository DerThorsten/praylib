"""raylib [core] example - directory files

Ported from raylib/examples/core/core_directory_files.c (original by Hugo ARNAL, zlib license).
"""
import praylib as pr
from praylib import gui

FILE_FILTER = "DIRS*;.png;.c"

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - directory files")

directory = pr.get_working_directory()

# Load file-paths on current working directory
# NOTE: load_directory_files() loads files and directories by default,
# use load_directory_files_ex() for custom filters and recursive directories loading
files = pr.load_directory_files_ex(directory, FILE_FILTER, False)

btn_back_pressed = False

list_scroll_index = 0
list_item_active = -1
list_item_focused = -1

pr.set_target_fps(60)


def frame(dt):
    global directory, files, btn_back_pressed, list_scroll_index, list_item_active, list_item_focused
    # Update
    if btn_back_pressed:
        directory = pr.get_prev_directory_path(directory)
        files = pr.load_directory_files_ex(directory, FILE_FILTER, False)
        list_scroll_index, list_item_active, list_item_focused = 0, -1, -1

    if 0 <= list_item_active < len(files) and pr.directory_exists(files[list_item_active]):
        directory = files[list_item_active]
        files = pr.load_directory_files_ex(directory, FILE_FILTER, False)
        list_scroll_index, list_item_active, list_item_focused = 0, -1, -1

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    btn_back_pressed = gui.button((40.0, 10.0, 48, 28), "<")

    gui.set_style(gui.DEFAULT, gui.TEXT_SIZE, gui.get_font().base_size * 2)
    gui.label((40 + 48 + 10, 10, 700, 28), directory)
    gui.set_style(gui.DEFAULT, gui.TEXT_SIZE, gui.get_font().base_size)

    gui.set_style(gui.LISTVIEW, gui.TEXT_ALIGNMENT, gui.TEXT_ALIGN_LEFT)
    gui.set_style(gui.LISTVIEW, gui.TEXT_PADDING, 40)
    _, list_scroll_index, list_item_active, list_item_focused = gui.list_view_ex(
        (0, 50, pr.get_screen_width(), pr.get_screen_height() - 50),
        files, list_scroll_index, list_item_active, list_item_focused)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
