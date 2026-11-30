"""raylib [core] example - input actions

Ported from raylib/examples/core/core_input_actions.c (original by Jett, zlib license).

Simple example for decoding input as actions, allowing remapping of input to different keys or gamepad buttons.
For example instead of using `is_key_down(KEY_LEFT)`, you can use `is_action_down(ACTION_LEFT)`
which can be reassigned to e.g. KEY_A and also assigned to a gamepad button. the action will trigger with
either gamepad or keys
"""
from enum import IntEnum

import praylib as pr


class Action(IntEnum):
    UP = 0
    DOWN = 1
    LEFT = 2
    RIGHT = 3
    FIRE = 4


gamepad_index = 0  # Gamepad default index
action_inputs = {}  # action -> (key, gamepad button)


def is_action_pressed(action):
    """Check action key/button pressed: combines key pressed and gamepad button pressed in one action"""
    key, button = action_inputs[action]
    return pr.is_key_pressed(key) or pr.is_gamepad_button_pressed(gamepad_index, button)


def is_action_released(action):
    """Check action key/button released: combines key released and gamepad button released in one action"""
    key, button = action_inputs[action]
    return pr.is_key_released(key) or pr.is_gamepad_button_released(gamepad_index, button)


def is_action_down(action):
    """Check action key/button down: combines key down and gamepad button down in one action"""
    key, button = action_inputs[action]
    return pr.is_key_down(key) or pr.is_gamepad_button_down(gamepad_index, button)


def set_actions_default():
    """Set the "default" keyset: WASD and gamepad buttons on the left side for movement"""
    action_inputs[Action.UP] = (pr.KEY_W, pr.GAMEPAD_BUTTON_LEFT_FACE_UP)
    action_inputs[Action.DOWN] = (pr.KEY_S, pr.GAMEPAD_BUTTON_LEFT_FACE_DOWN)
    action_inputs[Action.LEFT] = (pr.KEY_A, pr.GAMEPAD_BUTTON_LEFT_FACE_LEFT)
    action_inputs[Action.RIGHT] = (pr.KEY_D, pr.GAMEPAD_BUTTON_LEFT_FACE_RIGHT)
    action_inputs[Action.FIRE] = (pr.KEY_SPACE, pr.GAMEPAD_BUTTON_RIGHT_FACE_DOWN)


def set_actions_cursor():
    """Set the "alternate" keyset: cursor keys and gamepad buttons on the right side for movement"""
    action_inputs[Action.UP] = (pr.KEY_UP, pr.GAMEPAD_BUTTON_RIGHT_FACE_UP)
    action_inputs[Action.DOWN] = (pr.KEY_DOWN, pr.GAMEPAD_BUTTON_RIGHT_FACE_DOWN)
    action_inputs[Action.LEFT] = (pr.KEY_LEFT, pr.GAMEPAD_BUTTON_RIGHT_FACE_LEFT)
    action_inputs[Action.RIGHT] = (pr.KEY_RIGHT, pr.GAMEPAD_BUTTON_RIGHT_FACE_RIGHT)
    action_inputs[Action.FIRE] = (pr.KEY_SPACE, pr.GAMEPAD_BUTTON_LEFT_FACE_DOWN)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - input actions")

# Set default actions
action_set = 0
set_actions_default()
release_action = False

position = pr.Vector2(400.0, 200.0)
size = pr.Vector2(40.0, 40.0)

pr.set_target_fps(60)


def frame(dt):
    global gamepad_index, action_set, release_action
    # Update
    gamepad_index = 0  # Set gamepad being checked

    if is_action_down(Action.UP):
        position.y -= 2
    if is_action_down(Action.DOWN):
        position.y += 2
    if is_action_down(Action.LEFT):
        position.x -= 2
    if is_action_down(Action.RIGHT):
        position.x += 2
    if is_action_pressed(Action.FIRE):
        position.x = (SCREEN_WIDTH - size.x) / 2
        position.y = (SCREEN_HEIGHT - size.y) / 2

    # Register release action for one frame
    release_action = is_action_released(Action.FIRE)

    # Switch control scheme by pressing TAB
    if pr.is_key_pressed(pr.KEY_TAB):
        action_set = 1 - action_set
        if action_set == 0:
            set_actions_default()
        else:
            set_actions_cursor()

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.GRAY)

    pr.draw_rectangle_v(position, size, pr.BLUE if release_action else pr.RED)

    pr.draw_text("Current input set: WASD (default)" if action_set == 0 else "Current input set: Arrow keys",
                 10, 10, 20, pr.WHITE)
    pr.draw_text("Use TAB key to toggles Actions keyset", 10, 50, 20, pr.GREEN)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
