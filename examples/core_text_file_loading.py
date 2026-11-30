"""raylib [core] example - text file loading

Ported from raylib/examples/core/core_text_file_loading.c (original by Aanjishnu Bhattacharyya, zlib license).

LoadFileText() / LoadTextLines() are not bound: python reads the file.
"""
from pathlib import Path

import praylib as pr
from praylib import raymath

RESOURCES = Path(__file__).parent / "resources" / "core"

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - text file loading")

# Setting up the camera
cam = pr.Camera2D(offset=(0, 0), target=(0, 0), rotation=0, zoom=1)

# Loading all the text lines from resources/text_file.txt
file_name = "resources/text_file.txt"
lines = (RESOURCES / "text_file.txt").read_text().splitlines()

# Stylistic choices
FONT_SIZE = 20
TEXT_TOP = 25 + FONT_SIZE  # Top of the screen from where the text is rendered
WRAP_WIDTH = SCREEN_WIDTH - 20


def wrap(line):
    """Wrap a line: replace the last space before the text crosses WRAP_WIDTH with a newline"""
    chars = list(line)
    last_space = 0  # Keeping track of last valid space to insert '\n'
    last_wrap_start = 0  # Keeping track of the start of this wrapped line
    for j in range(len(chars) + 1):
        if j == len(chars) or chars[j] == " ":
            # Checking if the text has crossed the wrapWidth, then going back and inserting a newline
            if pr.measure_text("".join(chars[last_wrap_start:j]), FONT_SIZE) > WRAP_WIDTH:
                chars[last_space] = "\n"
                # Since we added a newline the place of wrap changed so we update our lastWrapStart
                last_wrap_start = last_space + 1
            last_space = j  # Since we encountered a new space we update our last encountered space location
    return "".join(chars)


# Wrap the lines as needed
lines = [wrap(line) for line in lines]

# Each line's height (an empty line measures as a space), to move the cursor appropriately
line_heights = [int(pr.measure_text_ex(pr.get_font_default(), line or " ", FONT_SIZE, 2).y) for line in lines]

# Calculating the total height so that we can show a scrollbar
text_height = sum(int(pr.measure_text_ex(pr.get_font_default(), line, FONT_SIZE, 2).y) + 10 for line in lines)

# A simple scrollbar on the side to show how far we have read into the file
scroll_bar = pr.Rectangle(SCREEN_WIDTH - 5, 0, 5,
                          SCREEN_HEIGHT * 100.0 / (text_height - SCREEN_HEIGHT))  # Scrollbar height is just a percentage

pr.set_target_fps(60)


def frame(dt):
    # Update
    scroll = pr.get_mouse_wheel_move()
    target_y = cam.target.y - scroll * FONT_SIZE * 1.5  # Choosing an arbitrary speed for scroll

    target_y = max(target_y, 0)  # Snapping to 0 if we go too far back

    # Ensuring that the camera does not scroll past all text
    target_y = min(target_y, text_height - SCREEN_HEIGHT + TEXT_TOP)
    cam.target = (0, target_y)

    # Computing the position of the scrollBar depending on the percentage of text covered
    scroll_bar.y = raymath.lerp(TEXT_TOP, SCREEN_HEIGHT - scroll_bar.height,
                                (target_y - TEXT_TOP) / (text_height - SCREEN_HEIGHT))

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_2d(cam)
    # Going through all the read lines
    t = TEXT_TOP
    for line, height in zip(lines, line_heights):
        pr.draw_text(line, 10, t, FONT_SIZE, pr.RED)
        # Inserting extra space for real newlines, wrapped lines are rendered closer together
        t += height + 10
    pr.end_mode_2d()

    # Header displaying which file is being read currently
    pr.draw_rectangle(0, 0, SCREEN_WIDTH, TEXT_TOP - 10, pr.BEIGE)
    pr.draw_text(f"File: {file_name}", 10, 10, FONT_SIZE, pr.MAROON)

    pr.draw_rectangle_rec(scroll_bar, pr.MAROON)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
