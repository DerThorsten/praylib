"""raylib [shapes] example - hilbert curve

Ported from raylib/examples/shapes/shapes_hilbert_curve.c (original by Hamza RAHAL (@hmz-rhl), zlib license).
"""
import praylib as pr
from praylib import gui

# Hilbert points base pattern
HILBERT_POINTS = [(0, 0), (0, 1), (1, 1), (1, 0)]


def compute_hilbert_step(order, index):
    """Compute Hilbert path U positions"""
    x, y = HILBERT_POINTS[index & 3]

    for j in range(1, order):
        index >>= 2
        hilbert_index = index & 3
        n = 1 << j

        if hilbert_index == 0:
            x, y = y, x
        elif hilbert_index == 1:
            y += n
        elif hilbert_index == 2:
            x += n
            y += n
        else:
            x, y = 2 * n - 1 - y, n - 1 - x

    return x, y


def load_hilbert_path(order, size):
    """Load the whole Hilbert Path (including each U and their link)"""
    n = 1 << order
    length = size / n
    path = []
    for i in range(n * n):
        x, y = compute_hilbert_step(order, i)
        path.append((x * length + length / 2.0, y * length + length / 2.0))
    return path


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - hilbert curve")

order = 2
size = float(pr.get_screen_height())
hilbert_path = load_hilbert_path(order, size)

prev_order = order
prev_size = int(size)  # NOTE: Size from slider is float but for comparison we use int
counter = 0
thick = 2.0
animate = True

pr.set_target_fps(60)


def frame(dt):
    global order, size, hilbert_path, prev_order, prev_size, counter, thick, animate

    # Update
    # Check if order or size have changed to regenerate
    if prev_order != order or prev_size != int(size):
        hilbert_path = load_hilbert_path(order, size)
        counter = 0 if animate else len(hilbert_path)
        prev_order = order
        prev_size = int(size)

    stroke_count = len(hilbert_path)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if counter < stroke_count:
        # Draw Hilbert path animation, one stroke every frame
        last = counter
        counter += 1
    else:
        # Draw full Hilbert path
        last = stroke_count - 1

    for i in range(1, last + 1):
        pr.draw_line_ex(hilbert_path[i], hilbert_path[i - 1], thick,
                        pr.color_from_hsv(i / stroke_count * 360.0, 1.0, 1.0))

    # Draw UI using raygui
    _, animate = gui.check_box((450, 50, 20, 20), "ANIMATE GENERATION ON CHANGE", animate)
    _, order = gui.spinner((585, 100, 180, 30), "HILBERT CURVE ORDER:  ", order, 2, 8, False)
    _, thick = gui.slider((524, 150, 240, 24), "THICKNESS:  ", None, thick, 1.0, 10.0)
    _, size = gui.slider((524, 190, 240, 24), "TOTAL SIZE: ", None, size, 10.0, pr.get_screen_height() * 1.5)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
