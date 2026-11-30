"""raylib [shapes] example - penrose tile

Ported from raylib/examples/shapes/shapes_penrose_tile.c (original by David Buzatto (@davidbuzatto), zlib license).
Based on: https://processing.org/examples/penrosetile.html
"""
import math

import praylib as pr

STR_MAX_SIZE = 10000


class PenroseLSystem:
    rules = {
        "W": "YF++ZF4-XF[-YF4-WF]++",
        "X": "+YF--ZF[3-WF--XF]+",
        "Y": "-WF++XF[+++YF++ZF]-",
        "Z": "--YF++++WF[+ZF++++XF]--XF",
    }

    def __init__(self, draw_length):
        self.steps = 0
        self.production = "[X]++[X]++[X]++[X]++[X]"
        self.draw_length = draw_length
        self.theta = 36.0  # Degrees

    def build_production_step(self):
        """Build next penrose step"""
        new_production = []
        for step in self.production:
            if step in self.rules:
                new_production.append(self.rules[step])
            elif step != "F":
                new_production.append(step)
        self.draw_length *= 0.5
        # The C version uses a fixed size buffer
        self.production = "".join(new_production)[:STR_MAX_SIZE - 1]

    def draw(self):
        """Draw penrose tile lines (animated: 12 more steps every frame)"""
        cx, cy = pr.get_screen_width() / 2.0, pr.get_screen_height() / 2.0

        x, y, angle = 0.0, 0.0, -90.0  # Turtle state
        stack = []
        repeats = 1
        self.steps = min(self.steps + 12, len(self.production))

        for step in self.production[:self.steps]:
            if step == "F":
                for _ in range(repeats):
                    rad = pr.DEG2RAD * angle
                    nx = x + self.draw_length * math.cos(rad)
                    ny = y + self.draw_length * math.sin(rad)
                    pr.draw_line_ex((x + cx, y + cy), (nx + cx, ny + cy), 2, pr.fade(pr.BLACK, 0.2))
                    x, y = nx, ny
                repeats = 1
            elif step == "+":
                angle += repeats * self.theta
                repeats = 1
            elif step == "-":
                angle -= repeats * self.theta
                repeats = 1
            elif step == "[":
                stack.append((x, y, angle))
            elif step == "]":
                x, y, angle = stack.pop() if stack else (0.0, 0.0, 0.0)
            elif step.isdigit():
                repeats = int(step)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - penrose tile")

draw_length = 460.0
min_generations = 0
max_generations = 4
generations = 0


def create_lsystem():
    ls = PenroseLSystem(draw_length * (generations / max_generations))
    for _ in range(generations):
        ls.build_production_step()
    return ls


# Initialize new penrose tile
ls = create_lsystem()

pr.set_target_fps(120)


def frame(dt):
    global generations, ls

    # Update
    rebuild = False
    if pr.is_key_pressed(pr.KEY_UP):
        if generations < max_generations:
            generations += 1
            rebuild = True
    elif pr.is_key_pressed(pr.KEY_DOWN):
        if generations > min_generations:
            generations -= 1
            if generations > 0:
                rebuild = True

    if rebuild:
        ls = create_lsystem()

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if generations > 0:
        ls.draw()

    pr.draw_text("penrose l-system", 10, 10, 20, pr.DARKGRAY)
    pr.draw_text("press up or down to change generations", 10, 30, 20, pr.DARKGRAY)
    pr.draw_text(f"generations: {generations}", 10, 50, 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
