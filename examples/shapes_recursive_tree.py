"""raylib [shapes] example - recursive tree

Ported from raylib/examples/shapes/shapes_recursive_tree.c (original by Jopestpe (@jopestpe), zlib license).
"""
import math

import praylib as pr
from praylib import gui

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - recursive tree")

start = pr.Vector2(SCREEN_WIDTH / 2.0 - 125.0, SCREEN_HEIGHT)
angle = 40.0
thick = 1.0
tree_depth = 10.0
branch_decay = 0.66
length = 120.0
bezier = False

pr.set_target_fps(60)


def frame(dt):
    global angle, thick, tree_depth, branch_decay, length, bezier

    # Update
    theta = angle * pr.DEG2RAD
    max_branches = int(2 ** math.floor(tree_depth))

    # A branch is (start, end, angle, length)
    initial_end = (start.x + length * math.sin(0.0), start.y - length * math.cos(0.0))
    branches = [(start, initial_end, 0.0, length)]

    i = 0
    while i < len(branches):
        _, branch_end, branch_angle, branch_length = branches[i]
        i += 1
        if branch_length < 2:
            continue

        next_length = branch_length * branch_decay

        if len(branches) < max_branches and next_length >= 2:
            bx, by = branch_end
            for a in (branch_angle + theta, branch_angle - theta):
                end = (bx + next_length * math.sin(a), by - next_length * math.cos(a))
                branches.append((branch_end, end, a, next_length))

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for branch_start, branch_end, _, branch_length in branches:
        if branch_length >= 2:
            if bezier:
                pr.draw_line_bezier(branch_start, branch_end, thick, pr.RED)
            else:
                pr.draw_line_ex(branch_start, branch_end, thick, pr.RED)

    pr.draw_line(580, 0, 580, pr.get_screen_height(), (218, 218, 218, 255))
    pr.draw_rectangle(580, 0, pr.get_screen_width(), pr.get_screen_height(), (232, 232, 232, 255))

    # Draw GUI controls
    _, angle = gui.slider_bar((640, 40, 120, 20), "Angle", f"{angle:.0f}", angle, 0, 180)
    _, length = gui.slider_bar((640, 70, 120, 20), "Length", f"{length:.0f}", length, 12.0, 240.0)
    _, branch_decay = gui.slider_bar((640, 100, 120, 20), "Decay", f"{branch_decay:.2f}", branch_decay, 0.1, 0.78)
    _, tree_depth = gui.slider_bar((640, 130, 120, 20), "Depth", f"{tree_depth:.0f}", tree_depth, 1.0, 10.0)
    _, thick = gui.slider_bar((640, 160, 120, 20), "Thick", f"{thick:.0f}", thick, 1, 8)
    _, bezier = gui.check_box((640, 190, 20, 20), "Bezier", bezier)

    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
