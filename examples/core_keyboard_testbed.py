"""raylib [core] example - keyboard testbed

Ported from raylib/examples/core/core_keyboard_testbed.c (original by Ramon Santamaria, zlib license).

NOTE: raylib defined keys refer to ENG-US Keyboard layout, mapping to other layouts is up to the user
"""
import praylib as pr

KEY_REC_SPACING = 4  # Space in pixels between key rectangles

# Keyboard keycode as text (US keyboard)
# NOTE: Mapping for other keyboard layouts can be done here
KEY_TEXT = {
    pr.KEY_APOSTROPHE: "'", pr.KEY_COMMA: ",", pr.KEY_MINUS: "-", pr.KEY_PERIOD: ".", pr.KEY_SLASH: "/",
    pr.KEY_SEMICOLON: ";", pr.KEY_EQUAL: "=", pr.KEY_LEFT_BRACKET: "[", pr.KEY_BACKSLASH: "\\",
    pr.KEY_RIGHT_BRACKET: "]", pr.KEY_GRAVE: "`",
    pr.KEY_SPACE: "SPACE", pr.KEY_ESCAPE: "ESC", pr.KEY_ENTER: "ENTER", pr.KEY_TAB: "TAB",
    pr.KEY_BACKSPACE: "BACK", pr.KEY_INSERT: "INS", pr.KEY_DELETE: "DEL",
    pr.KEY_RIGHT: "RIGHT", pr.KEY_LEFT: "LEFT", pr.KEY_DOWN: "DOWN", pr.KEY_UP: "UP",
    pr.KEY_PAGE_UP: "PGUP", pr.KEY_PAGE_DOWN: "PGDOWN", pr.KEY_HOME: "HOME", pr.KEY_END: "END",
    pr.KEY_CAPS_LOCK: "CAPS", pr.KEY_SCROLL_LOCK: "LOCK", pr.KEY_NUM_LOCK: "NUMLOCK",
    pr.KEY_PRINT_SCREEN: "PRINTSCR", pr.KEY_PAUSE: "PAUSE",
    pr.KEY_LEFT_SHIFT: "LSHIFT", pr.KEY_LEFT_CONTROL: "LCTRL", pr.KEY_LEFT_ALT: "LALT", pr.KEY_LEFT_SUPER: "WIN",
    pr.KEY_RIGHT_SHIFT: "RSHIFT", pr.KEY_RIGHT_CONTROL: "RCTRL", pr.KEY_RIGHT_ALT: "ALTGR",
    pr.KEY_RIGHT_SUPER: "RSUPER", pr.KEY_KB_MENU: "KBMENU",
    pr.KEY_KP_DECIMAL: "KPDEC", pr.KEY_KP_DIVIDE: "KPDIV", pr.KEY_KP_MULTIPLY: "KPMUL",
    pr.KEY_KP_SUBTRACT: "KPSUB", pr.KEY_KP_ADD: "KPADD", pr.KEY_KP_ENTER: "KPENTER", pr.KEY_KP_EQUAL: "KPEQU",
    # A..Z, 0..9, F1..F12, KP0..KP9
    **{getattr(pr, f"KEY_{c}"): c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"},
    **{getattr(pr, f"KEY_{name}"): str(i) for i, name in enumerate(
        ["ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE"])},
    **{getattr(pr, f"KEY_F{i}"): f"F{i}" for i in range(1, 13)},
    **{getattr(pr, f"KEY_KP_{i}"): f"KP{i}" for i in range(10)},
}


def gui_keyboard_key(bounds, key):
    """Draw keyboard key"""
    if key == pr.KEY_NULL:
        pr.draw_rectangle_lines_ex(bounds, 2.0, pr.LIGHTGRAY)
    else:
        color = pr.MAROON if pr.is_key_down(key) else pr.DARKGRAY
        pr.draw_rectangle_lines_ex(bounds, 2.0, color)
        pr.draw_text(KEY_TEXT.get(key, ""), int(bounds.x + 4), int(bounds.y + 4), 10, color)

    if pr.check_collision_point_rec(pr.get_mouse_position(), bounds):
        pr.draw_rectangle_rec(bounds, pr.fade(pr.RED, 0.2))
        pr.draw_rectangle_lines_ex(bounds, 3.0, pr.RED)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - keyboard testbed")
pr.set_exit_key(pr.KEY_NULL)  # Avoid exit on KEY_ESCAPE

# Keyboard lines: (keys, key widths, key height), default key width: 45
# ESC, F1, F2, F3, F4, F5, F6, F7, F8, F9, F10, F11, F12, IMP, CLOSE
line01_keys = [pr.KEY_ESCAPE, pr.KEY_F1, pr.KEY_F2, pr.KEY_F3, pr.KEY_F4, pr.KEY_F5,
               pr.KEY_F6, pr.KEY_F7, pr.KEY_F8, pr.KEY_F9, pr.KEY_F10, pr.KEY_F11,
               pr.KEY_F12, pr.KEY_PRINT_SCREEN, pr.KEY_PAUSE]
line01_widths = [45] * 15
line01_widths[13] = 62  # PRINTSCREEN

# `, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, -, =, BACKSPACE, DEL
line02_keys = [pr.KEY_GRAVE, pr.KEY_ONE, pr.KEY_TWO, pr.KEY_THREE, pr.KEY_FOUR,
               pr.KEY_FIVE, pr.KEY_SIX, pr.KEY_SEVEN, pr.KEY_EIGHT, pr.KEY_NINE,
               pr.KEY_ZERO, pr.KEY_MINUS, pr.KEY_EQUAL, pr.KEY_BACKSPACE, pr.KEY_DELETE]
line02_widths = [45] * 15
line02_widths[0] = 25  # GRAVE
line02_widths[13] = 82  # BACKSPACE

# TAB, Q, W, E, R, T, Y, U, I, O, P, [, ], \, INS
line03_keys = [pr.KEY_TAB, pr.KEY_Q, pr.KEY_W, pr.KEY_E, pr.KEY_R, pr.KEY_T, pr.KEY_Y,
               pr.KEY_U, pr.KEY_I, pr.KEY_O, pr.KEY_P, pr.KEY_LEFT_BRACKET,
               pr.KEY_RIGHT_BRACKET, pr.KEY_BACKSLASH, pr.KEY_INSERT]
line03_widths = [45] * 15
line03_widths[0] = 50  # TAB
line03_widths[13] = 57  # BACKSLASH

# MAYUS, A, S, D, F, G, H, J, K, L, ;, ', ENTER, REPAG
line04_keys = [pr.KEY_CAPS_LOCK, pr.KEY_A, pr.KEY_S, pr.KEY_D, pr.KEY_F, pr.KEY_G,
               pr.KEY_H, pr.KEY_J, pr.KEY_K, pr.KEY_L, pr.KEY_SEMICOLON,
               pr.KEY_APOSTROPHE, pr.KEY_ENTER, pr.KEY_PAGE_UP]
line04_widths = [45] * 14
line04_widths[0] = 68  # CAPS
line04_widths[12] = 88  # ENTER

# LSHIFT, Z, X, C, V, B, N, M, ,, ., /, RSHIFT, UP, AVPAG
line05_keys = [pr.KEY_LEFT_SHIFT, pr.KEY_Z, pr.KEY_X, pr.KEY_C, pr.KEY_V, pr.KEY_B,
               pr.KEY_N, pr.KEY_M, pr.KEY_COMMA, pr.KEY_PERIOD,
               pr.KEY_SLASH, pr.KEY_RIGHT_SHIFT, pr.KEY_UP, pr.KEY_PAGE_DOWN]
line05_widths = [45] * 14
line05_widths[0] = 80  # LSHIFT
line05_widths[11] = 76  # RSHIFT

# LCTRL, WIN, LALT, SPACE, ALTGR, \, FN, RCTRL, LEFT, DOWN, RIGHT
line06_keys = [pr.KEY_LEFT_CONTROL, pr.KEY_LEFT_SUPER, pr.KEY_LEFT_ALT,
               pr.KEY_SPACE, pr.KEY_RIGHT_ALT, 162, pr.KEY_NULL,
               pr.KEY_RIGHT_CONTROL, pr.KEY_LEFT, pr.KEY_DOWN, pr.KEY_RIGHT]
line06_widths = [45] * 11
line06_widths[0] = 80  # LCTRL
line06_widths[3] = 208  # SPACE
line06_widths[7] = 60  # RCTRL

KEYBOARD_LINES = [
    (line01_keys, line01_widths, 30.0),
    (line02_keys, line02_widths, 38.0),
    (line03_keys, line03_widths, 38.0),
    (line04_keys, line04_widths, 38.0),
    (line05_keys, line05_widths, 38.0),
    (line06_keys, line06_widths, 38.0),
]

keyboard_offset = pr.Vector2(26, 80)

pr.set_target_fps(60)


def frame(dt):
    # Update
    key = pr.get_key_pressed()  # Get pressed keycode
    if key > 0:
        pr.trace_log(pr.LOG_INFO, f"KEYBOARD TESTBED: KEY PRESSED:    {key}")

    ch = pr.get_char_pressed()  # Get pressed char for text input, using OS mapping
    if ch > 0:
        pr.trace_log(pr.LOG_INFO, f"KEYBOARD TESTBED: CHAR PRESSED:   {chr(ch)} ({ch})")

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("KEYBOARD LAYOUT: ENG-US", 26, 38, 20, pr.LIGHTGRAY)

    y = keyboard_offset.y
    for keys, widths, height in KEYBOARD_LINES:
        rec_offset_x = 0
        for key, width in zip(keys, widths):
            gui_keyboard_key(pr.Rectangle(keyboard_offset.x + rec_offset_x, y, width, height), key)
            rec_offset_x += width + KEY_REC_SPACING
        y += height + KEY_REC_SPACING

    pr.end_drawing()


pr.set_main_loop_callback(frame)
