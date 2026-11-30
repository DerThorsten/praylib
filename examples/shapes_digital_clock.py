"""raylib [shapes] example - digital clock

Ported from raylib/examples/shapes/shapes_digital_clock.c (original by Hamza RAHAL (@hmz-rhl), zlib license).
"""
import math
import time
from dataclasses import dataclass

import praylib as pr

CLOCK_ANALOG = 0
CLOCK_DIGITAL = 1


@dataclass
class ClockHand:
    value: int = 0          # Time value
    angle: float = 0.0      # Hand angle
    length: int = 0         # Hand length
    thickness: int = 0      # Hand thickness
    color: pr.Color = None  # Hand color


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - digital clock")

clock_mode = CLOCK_DIGITAL

# Initialize clock (includes visual info for analog clock)
second = ClockHand(angle=45, length=140, thickness=3, color=pr.MAROON)
minute = ClockHand(angle=10, length=130, thickness=7, color=pr.DARKGRAY)
hour = ClockHand(angle=0, length=100, thickness=7, color=pr.BLACK)

pr.set_target_fps(60)


def update_clock():
    t = time.localtime()

    # Updating time data
    second.value = t.tm_sec
    minute.value = t.tm_min
    hour.value = t.tm_hour

    hour.angle = (t.tm_hour % 12) * 180.0 / 6.0
    hour.angle += (t.tm_min % 60) * 30 / 60.0
    hour.angle -= 90

    minute.angle = (t.tm_min % 60) * 6.0
    minute.angle += (t.tm_sec % 60) * 6 / 60.0
    minute.angle -= 90

    second.angle = (t.tm_sec % 60) * 6.0
    second.angle -= 90


def draw_clock_analog(position):
    """position refers to the center position"""
    px, py = position
    # Draw clock base
    pr.draw_circle_v(position, second.length + 40.0, pr.LIGHTGRAY)
    pr.draw_circle_v(position, 12.0, pr.GRAY)

    # Draw clock minutes/seconds lines
    for i in range(60):
        a = (6.0 * i - 90.0) * pr.DEG2RAD
        r0 = second.length + (10 if i % 5 else 6)
        r1 = second.length + 20
        pr.draw_line_ex((px + r0 * math.cos(a), py + r0 * math.sin(a)),
                        (px + r1 * math.cos(a), py + r1 * math.sin(a)),
                        1.0 if i % 5 else 3.0, pr.DARKGRAY)

    # Draw hands: seconds, minutes, hours
    for hand in (second, minute, hour):
        pr.draw_rectangle_pro((px, py, hand.length, hand.thickness),
                              (0.0, hand.thickness / 2.0), hand.angle, hand.color)


def draw_clock_digital(position):
    """position refers to the top-left corner"""
    px, py = position
    off = pr.fade(pr.LIGHTGRAY, 0.3)
    dot = pr.RED if second.value % 2 else off

    # Draw clock using custom 7-segments display (made of shapes)
    draw_display_value((px, py), hour.value // 10, pr.RED, off)
    draw_display_value((px + 120, py), hour.value % 10, pr.RED, off)

    pr.draw_circle(int(px) + 240, int(py) + 70, 12, dot)
    pr.draw_circle(int(px) + 240, int(py) + 150, 12, dot)

    draw_display_value((px + 260, py), minute.value // 10, pr.RED, off)
    draw_display_value((px + 380, py), minute.value % 10, pr.RED, off)

    pr.draw_circle(int(px) + 500, int(py) + 70, 12, dot)
    pr.draw_circle(int(px) + 500, int(py) + 150, 12, dot)

    draw_display_value((px + 520, py), second.value // 10, pr.RED, off)
    draw_display_value((px + 640, py), second.value % 10, pr.RED, off)


# Segments to activate for each digit 0..9
DIGIT_SEGMENTS = [
    0b00111111, 0b00000110, 0b01011011, 0b01001111, 0b01100110,
    0b01101101, 0b01111101, 0b00000111, 0b01111111, 0b01101111,
]


def draw_display_value(position, value, color_on, color_off):
    """Draw 7-segment display with value"""
    if 0 <= value <= 9:
        draw_7s_display(position, DIGIT_SEGMENTS[value], color_on, color_off)


def draw_7s_display(position, segments, color_on, color_off):
    """Draw seven segments display, position refers to top-left corner of display"""
    px, py = position
    seg_len = 60
    seg_thick = 20
    offset_y_adjust = seg_thick * 0.3  # HACK: Adjust gap space between segment limits

    def color(bit):
        return color_on if segments & bit else color_off

    # Segment A
    draw_display_segment((px + seg_thick + seg_len / 2.0, py + seg_thick),
                         seg_len, seg_thick, False, color(0b00000001))
    # Segment B
    draw_display_segment((px + seg_thick + seg_len + seg_thick / 2.0, py + 2 * seg_thick + seg_len / 2.0 - offset_y_adjust),
                         seg_len, seg_thick, True, color(0b00000010))
    # Segment C
    draw_display_segment((px + seg_thick + seg_len + seg_thick / 2.0, py + 4 * seg_thick + seg_len + seg_len / 2.0 - 3 * offset_y_adjust),
                         seg_len, seg_thick, True, color(0b00000100))
    # Segment D
    draw_display_segment((px + seg_thick + seg_len / 2.0, py + 5 * seg_thick + 2 * seg_len - 4 * offset_y_adjust),
                         seg_len, seg_thick, False, color(0b00001000))
    # Segment E
    draw_display_segment((px + seg_thick / 2.0, py + 4 * seg_thick + seg_len + seg_len / 2.0 - 3 * offset_y_adjust),
                         seg_len, seg_thick, True, color(0b00010000))
    # Segment F
    draw_display_segment((px + seg_thick / 2.0, py + 2 * seg_thick + seg_len / 2.0 - offset_y_adjust),
                         seg_len, seg_thick, True, color(0b00100000))
    # Segment G
    draw_display_segment((px + seg_thick + seg_len / 2.0, py + 3 * seg_thick + seg_len - 2 * offset_y_adjust),
                         seg_len, seg_thick, False, color(0b01000000))


def draw_display_segment(center, length, thick, vertical, color):
    """Draw one 7-segment display segment, horizontal or vertical"""
    cx, cy = center
    if not vertical:
        # Horizontal segment points
        #      3___________________________5
        #     /                             \
        #    /1             x               6\
        #    \                               /
        #     \2___________________________4/
        points = [
            (cx - length / 2.0 - thick / 2.0, cy),  # Point 1
            (cx - length / 2.0, cy + thick / 2.0),  # Point 2
            (cx - length / 2.0, cy - thick / 2.0),  # Point 3
            (cx + length / 2.0, cy + thick / 2.0),  # Point 4
            (cx + length / 2.0, cy - thick / 2.0),  # Point 5
            (cx + length / 2.0 + thick / 2.0, cy),  # Point 6
        ]
    else:
        # Vertical segment points
        points = [
            (cx, cy - length / 2.0 - thick / 2.0),  # Point 1
            (cx - thick / 2.0, cy - length / 2.0),  # Point 2
            (cx + thick / 2.0, cy - length / 2.0),  # Point 3
            (cx - thick / 2.0, cy + length / 2.0),  # Point 4
            (cx + thick / 2.0, cy + length / 2.0),  # Point 5
            (cx, cy + length / 2.0 + thick / 2.0),  # Point 6
        ]
    pr.draw_triangle_strip(points, color)


def frame(dt):
    global clock_mode

    # Update
    if pr.is_key_pressed(pr.KEY_SPACE):
        # Toggle clock mode
        clock_mode = CLOCK_ANALOG if clock_mode == CLOCK_DIGITAL else CLOCK_DIGITAL

    update_clock()  # Update clock required data: value and angle

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw clock in selected mode
    if clock_mode == CLOCK_ANALOG:
        draw_clock_analog((400, 240))
    else:
        draw_clock_digital((30, 60))

        # Draw clock using default raylib font
        clock_time = f"{hour.value:02d}:{minute.value:02d}:{second.value:02d}"
        pr.draw_text(clock_time, pr.get_screen_width() // 2 - pr.measure_text(clock_time, 150) // 2, 300, 150, pr.BLACK)

    mode = "DIGITAL CLOCK" if clock_mode == CLOCK_DIGITAL else "ANALOGUE CLOCK"
    pr.draw_text(f"Press [SPACE] to switch clock mode: {mode}", 10, 10, 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
