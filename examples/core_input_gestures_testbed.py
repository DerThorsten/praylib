"""raylib [core] example - input gestures testbed

Ported from raylib/examples/core/core_input_gestures_testbed.c (original by ubkp (@ubkp), zlib license).
"""
import math

import praylib as pr

GESTURE_LOG_SIZE = 20

GESTURE_NAMES = {
    0: "None", 1: "Tap", 2: "Double Tap", 4: "Hold", 8: "Drag",
    16: "Swipe Right", 32: "Swipe Left", 64: "Swipe Up", 128: "Swipe Down",
    256: "Pinch In", 512: "Pinch Out",
}
GESTURE_COLORS = {
    0: pr.BLACK, 1: pr.BLUE, 2: pr.SKYBLUE, 4: pr.BLACK, 8: pr.LIME,
    16: pr.RED, 32: pr.RED, 64: pr.RED, 128: pr.RED, 256: pr.VIOLET, 512: pr.ORANGE,
}


def get_gesture_name(gesture):
    return GESTURE_NAMES.get(gesture, "Unknown")


def get_gesture_color(gesture):
    return GESTURE_COLORS.get(gesture, pr.BLACK)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - input gestures testbed")

message_position = pr.Vector2(160, 7)

# Last gesture variables definitions
last_gesture = 0
last_gesture_position = pr.Vector2(165, 130)

# Gesture log variables definitions
# NOTE: The gesture log uses an array (as an inverted circular queue) to store the performed gestures
gesture_log = [""] * GESTURE_LOG_SIZE
# NOTE: The index for the inverted circular queue (moving from last to first direction, then looping around)
gesture_log_index = 0
previous_gesture = 0

# Log mode values:
# - 0 shows repeated events
# - 1 hides repeated events
# - 2 shows repeated events but hide hold events
# - 3 hides repeated events and hide hold events
log_mode = 1

gesture_color = pr.Color(0, 0, 0, 255)
log_button1 = pr.Rectangle(53, 7, 48, 26)
log_button2 = pr.Rectangle(108, 7, 36, 26)
gesture_log_position = pr.Vector2(10, 10)

# Protractor variables definitions
ANGLE_LENGTH = 90.0
current_angle_degrees = 0.0
final_vector = pr.Vector2(0.0, 0.0)
protractor_position = pr.Vector2(266.0, 315.0)

pr.set_target_fps(60)


def frame(dt):
    global last_gesture, gesture_log_index, previous_gesture, log_mode
    global gesture_color, current_angle_degrees, final_vector

    # Update
    # Handle common gestures data
    current_gesture = pr.get_gesture_detected()
    current_drag_degrees = pr.get_gesture_drag_angle()
    current_pitch_degrees = pr.get_gesture_pinch_angle()
    touch_count = pr.get_touch_point_count()

    # Handle last gesture
    if current_gesture != 0 and current_gesture != 4 and current_gesture != previous_gesture:
        last_gesture = current_gesture  # Filter the meaningful gestures (1, 2, 8 to 512) for the display

    # Handle gesture log
    if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
        if pr.check_collision_point_rec(pr.get_mouse_position(), log_button1):
            log_mode = {3: 2, 2: 3, 1: 0}.get(log_mode, 1)
        elif pr.check_collision_point_rec(pr.get_mouse_position(), log_button2):
            log_mode = {3: 1, 2: 0, 1: 3}.get(log_mode, 2)

    fill_log = False  # Gate variable to be used to allow or not the gesture log to be filled
    if current_gesture != 0:
        if log_mode == 3:  # 3 hides repeated events and hide hold events
            fill_log = (current_gesture != 4 and current_gesture != previous_gesture) or current_gesture < 3
        elif log_mode == 2:  # 2 shows repeated events but hide hold events
            fill_log = current_gesture != 4
        elif log_mode == 1:  # 1 hides repeated events
            fill_log = current_gesture != previous_gesture
        else:  # 0 shows repeated events
            fill_log = True

    if fill_log:  # If one of the conditions from log_mode was met, fill the gesture log
        previous_gesture = current_gesture
        gesture_color = get_gesture_color(current_gesture)
        if gesture_log_index <= 0:
            gesture_log_index = GESTURE_LOG_SIZE
        gesture_log_index -= 1

        # Copy the gesture respective name to the gesture log array
        gesture_log[gesture_log_index] = get_gesture_name(current_gesture)

    # Handle protractor
    if current_gesture > 255:  # Pinch In and Pinch Out
        current_angle_degrees = current_pitch_degrees
    elif current_gesture > 15:  # Swipe Right, Swipe Left, Swipe Up and Swipe Down
        current_angle_degrees = current_drag_degrees
    elif current_gesture > 0:  # Tap, Doubletap, Hold and Grab
        current_angle_degrees = 0.0

    current_angle_radians = (current_angle_degrees + 90.0) * math.pi / 180  # Convert the current angle to Radians
    # Calculate the final vector for display
    final_vector = pr.Vector2(ANGLE_LENGTH * math.sin(current_angle_radians) + protractor_position.x,
                              ANGLE_LENGTH * math.cos(current_angle_radians) + protractor_position.y)

    # Handle touch and mouse pointer points
    touch_positions = []
    mouse_position = pr.Vector2(0, 0)
    if current_gesture != pr.GESTURE_NONE:
        if touch_count != 0:
            touch_positions = [pr.get_touch_position(i) for i in range(touch_count)]  # Fill the touch positions
        else:
            mouse_position = pr.get_mouse_position()

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw common elements
    mx, my = int(message_position.x), int(message_position.y)
    pr.draw_text("*", mx + 5, my + 5, 10, pr.BLACK)
    pr.draw_text("Example optimized for Web/HTML5\non Smartphones with Touch Screen.", mx + 15, my + 5, 10, pr.BLACK)
    pr.draw_text("*", mx + 5, my + 35, 10, pr.BLACK)
    pr.draw_text("While running on Desktop Web Browsers,\ninspect and turn on Touch Emulation.", mx + 15, my + 35, 10, pr.BLACK)

    # Draw last gesture
    lx, ly = last_gesture_position.x, last_gesture_position.y
    ilx, ily = int(lx), int(ly)

    def lit(gesture, color):
        return color if last_gesture == gesture else pr.LIGHTGRAY

    pr.draw_text("Last gesture", ilx + 33, ily - 47, 20, pr.BLACK)
    pr.draw_text("Swipe         Tap       Pinch  Touch", ilx + 17, ily - 18, 10, pr.BLACK)
    pr.draw_rectangle(ilx + 20, ily, 20, 20, lit(pr.GESTURE_SWIPE_UP, pr.RED))
    pr.draw_rectangle(ilx, ily + 20, 20, 20, lit(pr.GESTURE_SWIPE_LEFT, pr.RED))
    pr.draw_rectangle(ilx + 40, ily + 20, 20, 20, lit(pr.GESTURE_SWIPE_RIGHT, pr.RED))
    pr.draw_rectangle(ilx + 20, ily + 40, 20, 20, lit(pr.GESTURE_SWIPE_DOWN, pr.RED))
    pr.draw_circle(ilx + 80, ily + 16, 10, lit(pr.GESTURE_TAP, pr.BLUE))
    pr.draw_ring((lx + 103, ly + 16), 6.0, 11.0, 0.0, 360.0, 0, lit(pr.GESTURE_DRAG, pr.LIME))
    pr.draw_circle(ilx + 80, ily + 43, 10, lit(pr.GESTURE_DOUBLETAP, pr.SKYBLUE))
    pr.draw_circle(ilx + 103, ily + 43, 10, lit(pr.GESTURE_DOUBLETAP, pr.SKYBLUE))
    pr.draw_triangle((lx + 122, ly + 16), (lx + 137, ly + 26), (lx + 137, ly + 6), lit(pr.GESTURE_PINCH_OUT, pr.ORANGE))
    pr.draw_triangle((lx + 147, ly + 6), (lx + 147, ly + 26), (lx + 162, ly + 16), lit(pr.GESTURE_PINCH_OUT, pr.ORANGE))
    pr.draw_triangle((lx + 125, ly + 33), (lx + 125, ly + 53), (lx + 140, ly + 43), lit(pr.GESTURE_PINCH_IN, pr.VIOLET))
    pr.draw_triangle((lx + 144, ly + 43), (lx + 159, ly + 53), (lx + 159, ly + 33), lit(pr.GESTURE_PINCH_IN, pr.VIOLET))
    for i in range(4):
        pr.draw_circle(ilx + 180, ily + 7 + i * 15, 5, pr.LIGHTGRAY if touch_count <= i else gesture_color)

    # Draw gesture log
    gx, gy = int(gesture_log_position.x), int(gesture_log_position.y)
    pr.draw_text("Log", gx, gy, 20, pr.BLACK)

    # Loop in both directions to print the gesture log array in the inverted order
    # (and looping around if the index started somewhere in the middle)
    for i in range(GESTURE_LOG_SIZE):
        ii = (gesture_log_index + i) % GESTURE_LOG_SIZE
        pr.draw_text(gesture_log[ii], gx, gy + 410 - i * 20, 20, gesture_color if i == 0 else pr.LIGHTGRAY)

    log_button1_color, log_button2_color = {
        3: (pr.MAROON, pr.MAROON),
        2: (pr.GRAY, pr.MAROON),
        1: (pr.MAROON, pr.GRAY),
    }.get(log_mode, (pr.GRAY, pr.GRAY))
    bx, by = int(log_button1.x), int(log_button1.y)
    pr.draw_rectangle_rec(log_button1, log_button1_color)
    pr.draw_text("Hide", bx + 7, by + 3, 10, pr.WHITE)
    pr.draw_text("Repeat", bx + 7, by + 13, 10, pr.WHITE)
    pr.draw_rectangle_rec(log_button2, log_button2_color)
    pr.draw_text("Hide", bx + 62, by + 3, 10, pr.WHITE)
    pr.draw_text("Hold", bx + 62, by + 13, 10, pr.WHITE)

    # Draw protractor
    px, py = protractor_position.x, protractor_position.y
    ipx, ipy = int(px), int(py)
    pr.draw_text("Angle", ipx + 55, ipy + 76, 10, pr.BLACK)
    angle_string = f"{current_angle_degrees:f}"
    angle_string_trim = angle_string[:angle_string.find(".") + 3]
    pr.draw_text(angle_string_trim, ipx + 55, ipy + 92, 20, gesture_color)
    pr.draw_circle_v(protractor_position, 80.0, pr.WHITE)
    pr.draw_line_ex((px - 90, py), (px + 90, py), 3.0, pr.LIGHTGRAY)
    pr.draw_line_ex((px, py - 90), (px, py + 90), 3.0, pr.LIGHTGRAY)
    pr.draw_line_ex((px - 80, py - 45), (px + 80, py + 45), 3.0, pr.GREEN)
    pr.draw_line_ex((px - 80, py + 45), (px + 80, py - 45), 3.0, pr.GREEN)
    pr.draw_text("0", ipx + 96, ipy - 9, 20, pr.BLACK)
    pr.draw_text("30", ipx + 74, ipy - 68, 20, pr.BLACK)
    pr.draw_text("90", ipx - 11, ipy - 110, 20, pr.BLACK)
    pr.draw_text("150", ipx - 100, ipy - 68, 20, pr.BLACK)
    pr.draw_text("180", ipx - 124, ipy - 9, 20, pr.BLACK)
    pr.draw_text("210", ipx - 100, ipy + 50, 20, pr.BLACK)
    pr.draw_text("270", ipx - 18, ipy + 92, 20, pr.BLACK)
    pr.draw_text("330", ipx + 72, ipy + 50, 20, pr.BLACK)
    if current_angle_degrees != 0.0:
        pr.draw_line_ex(protractor_position, final_vector, 3.0, gesture_color)

    # Draw touch and mouse pointer points
    if current_gesture != pr.GESTURE_NONE:
        if touch_count != 0:
            for pos in touch_positions:
                pr.draw_circle_v(pos, 50.0, pr.fade(gesture_color, 0.5))
                pr.draw_circle_v(pos, 5.0, gesture_color)

            if touch_count == 2:
                pr.draw_line_ex(touch_positions[0], touch_positions[1],
                                8.0 if current_gesture == 512 else 12.0, gesture_color)
        else:
            pr.draw_circle_v(mouse_position, 35.0, pr.fade(gesture_color, 0.5))
            pr.draw_circle_v(mouse_position, 5.0, gesture_color)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
