"""raylib [core] example - input gestures

Ported from raylib/examples/core/core_input_gestures.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

MAX_GESTURE_STRINGS = 20

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - input gestures")

touch_position = pr.Vector2(0, 0)
touch_area = pr.Rectangle(220, 10, SCREEN_WIDTH - 230.0, SCREEN_HEIGHT - 20.0)

gesture_strings = []

current_gesture = pr.GESTURE_NONE
last_gesture = pr.GESTURE_NONE

GESTURE_NAMES = {
    pr.GESTURE_TAP: "GESTURE TAP",
    pr.GESTURE_DOUBLETAP: "GESTURE DOUBLETAP",
    pr.GESTURE_HOLD: "GESTURE HOLD",
    pr.GESTURE_DRAG: "GESTURE DRAG",
    pr.GESTURE_SWIPE_RIGHT: "GESTURE SWIPE RIGHT",
    pr.GESTURE_SWIPE_LEFT: "GESTURE SWIPE LEFT",
    pr.GESTURE_SWIPE_UP: "GESTURE SWIPE UP",
    pr.GESTURE_SWIPE_DOWN: "GESTURE SWIPE DOWN",
    pr.GESTURE_PINCH_IN: "GESTURE PINCH IN",
    pr.GESTURE_PINCH_OUT: "GESTURE PINCH OUT",
}

# pr.set_gestures_enabled(0b0000000000001001)  # Enable only some gestures to be detected

pr.set_target_fps(60)


def frame(dt):
    global touch_position, current_gesture, last_gesture, gesture_strings

    # Update
    last_gesture = current_gesture
    current_gesture = pr.get_gesture_detected()
    touch_position = pr.get_touch_position(0)

    if pr.check_collision_point_rec(touch_position, touch_area) and current_gesture != pr.GESTURE_NONE:
        if current_gesture != last_gesture:
            # Store gesture string
            gesture_strings.append(GESTURE_NAMES.get(current_gesture, ""))

            # Reset gestures strings
            if len(gesture_strings) >= MAX_GESTURE_STRINGS:
                gesture_strings = []

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_rectangle_rec(touch_area, pr.GRAY)
    pr.draw_rectangle(225, 15, SCREEN_WIDTH - 240, SCREEN_HEIGHT - 30, pr.RAYWHITE)

    pr.draw_text("GESTURES TEST AREA", SCREEN_WIDTH - 270, SCREEN_HEIGHT - 40, 20, pr.fade(pr.GRAY, 0.5))

    count = len(gesture_strings)
    for i, text in enumerate(gesture_strings):
        alpha = 0.5 if i % 2 == 0 else 0.3
        pr.draw_rectangle(10, 30 + 20 * i, 200, 20, pr.fade(pr.LIGHTGRAY, alpha))
        pr.draw_text(text, 35, 36 + 20 * i, 10, pr.DARKGRAY if i < count - 1 else pr.MAROON)

    pr.draw_rectangle_lines(10, 29, 200, SCREEN_HEIGHT - 50, pr.GRAY)
    pr.draw_text("DETECTED GESTURES", 50, 15, 10, pr.GRAY)

    if current_gesture != pr.GESTURE_NONE:
        pr.draw_circle_v(touch_position, 30, pr.MAROON)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
