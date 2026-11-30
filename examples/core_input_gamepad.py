"""raylib [core] example - input gamepad

Ported from raylib/examples/core/core_input_gamepad.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "core"

# NOTE: Gamepad name ID depends on drivers and OS
XBOX_ALIASES = ("xbox", "x-box")
PS_ALIASES = ("playstation", "sony")

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)  # Set MSAA 4X hint before windows creation
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - input gamepad")

tex_ps3_pad = pr.load_texture(str(RESOURCES / "ps3.png"))
tex_xbox_pad = pr.load_texture(str(RESOURCES / "xbox.png"))

# Set axis deadzones
LEFT_STICK_DEADZONE_X = 0.1
LEFT_STICK_DEADZONE_Y = 0.1
RIGHT_STICK_DEADZONE_X = 0.1
RIGHT_STICK_DEADZONE_Y = 0.1
LEFT_TRIGGER_DEADZONE = -0.9
RIGHT_TRIGGER_DEADZONE = -0.9

vibrate_button = pr.Rectangle()

pr.set_target_fps(60)

gamepad = 0  # which gamepad to display


def deadzone(value, zone):
    return 0.0 if -zone < value < zone else value


def frame(dt):
    global gamepad, vibrate_button

    # Update
    if pr.is_key_pressed(pr.KEY_LEFT) and gamepad > 0:
        gamepad -= 1
    if pr.is_key_pressed(pr.KEY_RIGHT):
        gamepad += 1
    mouse_position = pr.get_mouse_position()

    vibrate_button = pr.Rectangle(10, 70.0 + 20 * pr.get_gamepad_axis_count(gamepad) + 20, 75, 24)
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT) and pr.check_collision_point_rec(mouse_position, vibrate_button):
        pr.set_gamepad_vibration(gamepad, 1.0, 1.0, 1.0)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if pr.is_gamepad_available(gamepad):
        name = pr.get_gamepad_name(gamepad)
        pr.draw_text(f"GP{gamepad}: {name}", 10, 10, 10, pr.BLACK)

        def down(button):
            return pr.is_gamepad_button_down(gamepad, button)

        # Get axis values, apply deadzones
        left_stick_x = deadzone(pr.get_gamepad_axis_movement(gamepad, pr.GAMEPAD_AXIS_LEFT_X), LEFT_STICK_DEADZONE_X)
        left_stick_y = deadzone(pr.get_gamepad_axis_movement(gamepad, pr.GAMEPAD_AXIS_LEFT_Y), LEFT_STICK_DEADZONE_Y)
        right_stick_x = deadzone(pr.get_gamepad_axis_movement(gamepad, pr.GAMEPAD_AXIS_RIGHT_X), RIGHT_STICK_DEADZONE_X)
        right_stick_y = deadzone(pr.get_gamepad_axis_movement(gamepad, pr.GAMEPAD_AXIS_RIGHT_Y), RIGHT_STICK_DEADZONE_Y)
        left_trigger = pr.get_gamepad_axis_movement(gamepad, pr.GAMEPAD_AXIS_LEFT_TRIGGER)
        right_trigger = pr.get_gamepad_axis_movement(gamepad, pr.GAMEPAD_AXIS_RIGHT_TRIGGER)
        if left_trigger < LEFT_TRIGGER_DEADZONE:
            left_trigger = -1.0
        if right_trigger < RIGHT_TRIGGER_DEADZONE:
            right_trigger = -1.0

        left_color = pr.RED if down(pr.GAMEPAD_BUTTON_LEFT_THUMB) else pr.BLACK
        right_color = pr.RED if down(pr.GAMEPAD_BUTTON_RIGHT_THUMB) else pr.BLACK

        lower_name = name.lower()
        if any(alias in lower_name for alias in XBOX_ALIASES):
            pr.draw_texture(tex_xbox_pad, 0, 0, pr.DARKGRAY)

            # Draw buttons: xbox home
            if down(pr.GAMEPAD_BUTTON_MIDDLE):
                pr.draw_circle(394, 89, 19, pr.RED)

            # Draw buttons: basic
            if down(pr.GAMEPAD_BUTTON_MIDDLE_RIGHT):
                pr.draw_circle(436, 150, 9, pr.RED)
            if down(pr.GAMEPAD_BUTTON_MIDDLE_LEFT):
                pr.draw_circle(352, 150, 9, pr.RED)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_LEFT):
                pr.draw_circle(501, 151, 15, pr.BLUE)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_DOWN):
                pr.draw_circle(536, 187, 15, pr.LIME)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_RIGHT):
                pr.draw_circle(572, 151, 15, pr.MAROON)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_UP):
                pr.draw_circle(536, 115, 15, pr.GOLD)

            # Draw buttons: d-pad
            pr.draw_rectangle(317, 202, 19, 71, pr.BLACK)
            pr.draw_rectangle(293, 228, 69, 19, pr.BLACK)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_UP):
                pr.draw_rectangle(317, 202, 19, 26, pr.RED)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_DOWN):
                pr.draw_rectangle(317, 202 + 45, 19, 26, pr.RED)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_LEFT):
                pr.draw_rectangle(292, 228, 25, 19, pr.RED)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_RIGHT):
                pr.draw_rectangle(292 + 44, 228, 26, 19, pr.RED)

            # Draw buttons: left-right back
            if down(pr.GAMEPAD_BUTTON_LEFT_TRIGGER_1):
                pr.draw_circle(259, 61, 20, pr.RED)
            if down(pr.GAMEPAD_BUTTON_RIGHT_TRIGGER_1):
                pr.draw_circle(536, 61, 20, pr.RED)

            # Draw axis: left joystick
            pr.draw_circle(259, 152, 39, pr.BLACK)
            pr.draw_circle(259, 152, 34, pr.LIGHTGRAY)
            pr.draw_circle(259 + int(left_stick_x * 20), 152 + int(left_stick_y * 20), 25, left_color)

            # Draw axis: right joystick
            pr.draw_circle(461, 237, 38, pr.BLACK)
            pr.draw_circle(461, 237, 33, pr.LIGHTGRAY)
            pr.draw_circle(461 + int(right_stick_x * 20), 237 + int(right_stick_y * 20), 25, right_color)

            # Draw axis: left-right triggers
            pr.draw_rectangle(170, 30, 15, 70, pr.GRAY)
            pr.draw_rectangle(604, 30, 15, 70, pr.GRAY)
            pr.draw_rectangle(170, 30, 15, int(((1 + left_trigger) / 2) * 70), pr.RED)
            pr.draw_rectangle(604, 30, 15, int(((1 + right_trigger) / 2) * 70), pr.RED)

        elif any(alias in lower_name for alias in PS_ALIASES):
            pr.draw_texture(tex_ps3_pad, 0, 0, pr.DARKGRAY)

            # Draw buttons: ps
            if down(pr.GAMEPAD_BUTTON_MIDDLE):
                pr.draw_circle(396, 222, 13, pr.RED)

            # Draw buttons: basic
            if down(pr.GAMEPAD_BUTTON_MIDDLE_LEFT):
                pr.draw_rectangle(328, 170, 32, 13, pr.RED)
            if down(pr.GAMEPAD_BUTTON_MIDDLE_RIGHT):
                pr.draw_triangle((436, 168), (436, 185), (464, 177), pr.RED)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_UP):
                pr.draw_circle(557, 144, 13, pr.LIME)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_RIGHT):
                pr.draw_circle(586, 173, 13, pr.RED)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_DOWN):
                pr.draw_circle(557, 203, 13, pr.VIOLET)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_LEFT):
                pr.draw_circle(527, 173, 13, pr.PINK)

            # Draw buttons: d-pad
            pr.draw_rectangle(225, 132, 24, 84, pr.BLACK)
            pr.draw_rectangle(195, 161, 84, 25, pr.BLACK)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_UP):
                pr.draw_rectangle(225, 132, 24, 29, pr.RED)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_DOWN):
                pr.draw_rectangle(225, 132 + 54, 24, 30, pr.RED)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_LEFT):
                pr.draw_rectangle(195, 161, 30, 25, pr.RED)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_RIGHT):
                pr.draw_rectangle(195 + 54, 161, 30, 25, pr.RED)

            # Draw buttons: left-right back buttons
            if down(pr.GAMEPAD_BUTTON_LEFT_TRIGGER_1):
                pr.draw_circle(239, 82, 20, pr.RED)
            if down(pr.GAMEPAD_BUTTON_RIGHT_TRIGGER_1):
                pr.draw_circle(557, 82, 20, pr.RED)

            # Draw axis: left joystick
            pr.draw_circle(319, 255, 35, pr.BLACK)
            pr.draw_circle(319, 255, 31, pr.LIGHTGRAY)
            pr.draw_circle(319 + int(left_stick_x * 20), 255 + int(left_stick_y * 20), 25, left_color)

            # Draw axis: right joystick
            pr.draw_circle(475, 255, 35, pr.BLACK)
            pr.draw_circle(475, 255, 31, pr.LIGHTGRAY)
            pr.draw_circle(475 + int(right_stick_x * 20), 255 + int(right_stick_y * 20), 25, right_color)

            # Draw axis: left-right triggers
            pr.draw_rectangle(169, 48, 15, 70, pr.GRAY)
            pr.draw_rectangle(611, 48, 15, 70, pr.GRAY)
            pr.draw_rectangle(169, 48, 15, int(((1 + left_trigger) / 2) * 70), pr.RED)
            pr.draw_rectangle(611, 48, 15, int(((1 + right_trigger) / 2) * 70), pr.RED)

        else:
            # Draw background: generic
            pr.draw_rectangle_rounded((175, 110, 460, 220), 0.3, 16, pr.DARKGRAY)

            # Draw buttons: basic
            for x, y, r in ((365, 170, 12), (405, 170, 12), (445, 170, 12),
                            (516, 191, 17), (551, 227, 17), (587, 191, 17), (551, 155, 17)):
                pr.draw_circle(x, y, r, pr.RAYWHITE)
            if down(pr.GAMEPAD_BUTTON_MIDDLE_LEFT):
                pr.draw_circle(365, 170, 10, pr.RED)
            if down(pr.GAMEPAD_BUTTON_MIDDLE):
                pr.draw_circle(405, 170, 10, pr.GREEN)
            if down(pr.GAMEPAD_BUTTON_MIDDLE_RIGHT):
                pr.draw_circle(445, 170, 10, pr.BLUE)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_LEFT):
                pr.draw_circle(516, 191, 15, pr.GOLD)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_DOWN):
                pr.draw_circle(551, 227, 15, pr.BLUE)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_RIGHT):
                pr.draw_circle(587, 191, 15, pr.GREEN)
            if down(pr.GAMEPAD_BUTTON_RIGHT_FACE_UP):
                pr.draw_circle(551, 155, 15, pr.RED)

            # Draw buttons: d-pad
            pr.draw_rectangle(245, 145, 28, 88, pr.RAYWHITE)
            pr.draw_rectangle(215, 174, 88, 29, pr.RAYWHITE)
            pr.draw_rectangle(247, 147, 24, 84, pr.BLACK)
            pr.draw_rectangle(217, 176, 84, 25, pr.BLACK)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_UP):
                pr.draw_rectangle(247, 147, 24, 29, pr.RED)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_DOWN):
                pr.draw_rectangle(247, 147 + 54, 24, 30, pr.RED)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_LEFT):
                pr.draw_rectangle(217, 176, 30, 25, pr.RED)
            if down(pr.GAMEPAD_BUTTON_LEFT_FACE_RIGHT):
                pr.draw_rectangle(217 + 54, 176, 30, 25, pr.RED)

            # Draw buttons: left-right back
            pr.draw_rectangle_rounded((215, 98, 100, 10), 0.5, 16, pr.DARKGRAY)
            pr.draw_rectangle_rounded((495, 98, 100, 10), 0.5, 16, pr.DARKGRAY)
            if down(pr.GAMEPAD_BUTTON_LEFT_TRIGGER_1):
                pr.draw_rectangle_rounded((215, 98, 100, 10), 0.5, 16, pr.RED)
            if down(pr.GAMEPAD_BUTTON_RIGHT_TRIGGER_1):
                pr.draw_rectangle_rounded((495, 98, 100, 10), 0.5, 16, pr.RED)

            # Draw axis: left joystick
            pr.draw_circle(345, 260, 40, pr.BLACK)
            pr.draw_circle(345, 260, 35, pr.LIGHTGRAY)
            pr.draw_circle(345 + int(left_stick_x * 20), 260 + int(left_stick_y * 20), 25, left_color)

            # Draw axis: right joystick
            pr.draw_circle(465, 260, 40, pr.BLACK)
            pr.draw_circle(465, 260, 35, pr.LIGHTGRAY)
            pr.draw_circle(465 + int(right_stick_x * 20), 260 + int(right_stick_y * 20), 25, right_color)

            # Draw axis: left-right triggers
            pr.draw_rectangle(151, 110, 15, 70, pr.GRAY)
            pr.draw_rectangle(644, 110, 15, 70, pr.GRAY)
            pr.draw_rectangle(151, 110, 15, int(((1 + left_trigger) / 2) * 70), pr.RED)
            pr.draw_rectangle(644, 110, 15, int(((1 + right_trigger) / 2) * 70), pr.RED)

        axis_count = pr.get_gamepad_axis_count(gamepad)
        pr.draw_text(f"DETECTED AXIS [{axis_count}]:", 10, 50, 10, pr.MAROON)
        for i in range(axis_count):
            pr.draw_text(f"AXIS {i}: {pr.get_gamepad_axis_movement(gamepad, i):.2f}",
                         20, 70 + 20 * i, 10, pr.DARKGRAY)

        # Draw vibrate button
        pr.draw_rectangle_rec(vibrate_button, pr.SKYBLUE)
        pr.draw_text("VIBRATE", int(vibrate_button.x + 14), int(vibrate_button.y + 1), 10, pr.DARKGRAY)

        pressed = pr.get_gamepad_button_pressed()
        if pressed != pr.GAMEPAD_BUTTON_UNKNOWN:
            pr.draw_text(f"DETECTED BUTTON: {pressed}", 10, 430, 10, pr.RED)
        else:
            pr.draw_text("DETECTED BUTTON: NONE", 10, 430, 10, pr.GRAY)
    else:
        pr.draw_text(f"GP{gamepad}: NOT DETECTED", 10, 10, 10, pr.GRAY)
        pr.draw_texture(tex_xbox_pad, 0, 0, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
