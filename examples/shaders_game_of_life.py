"""raylib [shaders] example - game of life

Ported from raylib/examples/shaders/shaders_game_of_life.c (original by Jordi Santonja, zlib license).
"""
import math
from pathlib import Path

import numpy as np

import praylib as pr
from praylib import gui

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

# Interaction mode
MODE_RUN, MODE_PAUSE, MODE_DRAW = range(3)

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - game of life")

MENU_WIDTH = 100
WINDOW_WIDTH = SCREEN_WIDTH - MENU_WIDTH
WINDOW_HEIGHT = SCREEN_HEIGHT

WORLD_WIDTH, WORLD_HEIGHT = 2048, 2048

RANDOM_FILL = 15 / 101  # Random preset: probability of a living cell (GetRandomValue(0, 100) < 15)

WORLD_RECT_SOURCE = pr.Rectangle(0, 0, WORLD_WIDTH, -WORLD_HEIGHT)
WORLD_RECT_DEST = pr.Rectangle(0, 0, WORLD_WIDTH, WORLD_HEIGHT)
TEXTURE_ON_SCREEN = pr.Rectangle(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)

# Preset patterns: (name, image file or None for random, relative position in the world)
PRESET_PATTERNS = [
    ("Glider", "glider.png", (0.5, 0.5)),
    ("R-pentomino", "r_pentomino.png", (0.5, 0.5)),
    ("Acorn", "acorn.png", (0.5, 0.5)),
    ("Spaceships", "spaceships.png", (0.1, 0.5)),
    ("Still lifes", "still_lifes.png", (0.5, 0.5)),
    ("Oscillators", "oscillators.png", (0.5, 0.5)),
    ("Puffer train", "puffer_train.png", (0.1, 0.5)),
    ("Glider Gun", "glider_gun.png", (0.2, 0.2)),
    ("Breeder", "breeder.png", (0.1, 0.5)),
    ("Random", None, (0.5, 0.5)),
]

BLACK = np.array(tuple(pr.BLACK), dtype=np.uint8)
RAYWHITE = np.array(tuple(pr.RAYWHITE), dtype=np.uint8)


def load_pattern(file_name):
    """The RGBA pixels (h, w, 4) of a pattern image."""
    image = pr.load_image(str(RESOURCES / "game_of_life" / file_name))
    pixels = pr.load_image_colors(image)
    pr.unload_image(image)
    return pixels


zoom = 1
offset_x = (WORLD_WIDTH - WINDOW_WIDTH) / 2.0  # Centered on window
offset_y = (WORLD_HEIGHT - WINDOW_HEIGHT) / 2.0
frames_per_step = 1
frame_count = 0

preset = -1  # No button pressed for preset
mode = MODE_RUN
button_zoom_in = button_zoom_out = button_faster = button_slower = False

# Load shader
shdr_game_of_life = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/game_of_life.fs"))

# Set shader uniform size of the world
resolution_loc = pr.get_shader_location(shdr_game_of_life, "resolution")
pr.set_shader_value(shdr_game_of_life, resolution_loc, (WORLD_WIDTH, WORLD_HEIGHT), pr.SHADER_UNIFORM_VEC2)

# Two textures: the current world and the previous world, swapped every step
world1 = pr.load_render_texture(WORLD_WIDTH, WORLD_HEIGHT)
world2 = pr.load_render_texture(WORLD_WIDTH, WORLD_HEIGHT)
pr.begin_texture_mode(world2)
pr.clear_background(pr.RAYWHITE)
pr.end_texture_mode()

start_pattern = load_pattern("r_pentomino.png")
h, w = start_pattern.shape[:2]
pr.update_texture_rec(world2.texture, (WORLD_WIDTH / 2.0, WORLD_HEIGHT / 2.0, w, h), start_pattern)

current_world = world2
previous_world = world1

# Pixels (h, w, 4) to be used in DRAW mode, changed with mouse input
image_to_draw = None
previous_mouse_position = pr.Vector2(0, 0)
first_color = -1

pr.set_target_fps(60)


def frame(dt):
    global zoom, offset_x, offset_y, frames_per_step, frame_count, preset, mode
    global button_zoom_in, button_zoom_out, button_faster, button_slower
    global current_world, previous_world, image_to_draw, previous_mouse_position, first_color

    frame_count += 1

    # Change zoom: both by buttons or by mouse wheel
    mouse_wheel_move = pr.get_mouse_wheel_move()
    if button_zoom_in or (button_zoom_out and zoom > 1) or mouse_wheel_move != 0.0:
        image_to_draw = None  # Zoom change: the image to draw is recreated again

        center_x = offset_x + (WINDOW_WIDTH / 2.0) / zoom
        center_y = offset_y + (WINDOW_HEIGHT / 2.0) / zoom
        if button_zoom_in or mouse_wheel_move > 0.0:
            zoom *= 2
        if (button_zoom_out or mouse_wheel_move < 0.0) and zoom > 1:
            zoom //= 2
        offset_x = center_x - (WINDOW_WIDTH / 2.0) / zoom
        offset_y = center_y - (WINDOW_HEIGHT / 2.0) / zoom

    # Change speed: number of frames per step
    if button_faster and frames_per_step > 1:
        frames_per_step -= 1
    if button_slower:
        frames_per_step += 1

    # Mouse management
    mouse_position = pr.get_mouse_position()
    if mode in (MODE_RUN, MODE_PAUSE):
        image_to_draw = None  # No longer needed in these modes

        # Pan with mouse left button
        if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT) and mouse_position.x < WINDOW_WIDTH:
            offset_x -= (mouse_position.x - previous_mouse_position.x) / zoom
            offset_y -= (mouse_position.y - previous_mouse_position.y) / zoom
        previous_mouse_position = mouse_position
    else:  # MODE_DRAW
        offset_decimal_x = offset_x - math.floor(offset_x)
        offset_decimal_y = offset_y - math.floor(offset_y)
        size_in_world_x = math.ceil((WINDOW_WIDTH + offset_decimal_x * zoom) / zoom)
        size_in_world_y = math.ceil((WINDOW_HEIGHT + offset_decimal_y * zoom) / zoom)
        if offset_x + size_in_world_x >= WORLD_WIDTH:
            size_in_world_x = WORLD_WIDTH - math.floor(offset_x)
        if offset_y + size_in_world_y >= WORLD_HEIGHT:
            size_in_world_y = WORLD_HEIGHT - math.floor(offset_y)

        # Create image to draw if not created yet
        if image_to_draw is None:
            world_on_screen = pr.load_render_texture(size_in_world_x, size_in_world_y)
            pr.begin_texture_mode(world_on_screen)
            pr.draw_texture_pro(current_world.texture,
                                (math.floor(offset_x), math.floor(offset_y), size_in_world_x, -size_in_world_y),
                                (0, 0, size_in_world_x, size_in_world_y), (0, 0), 0.0, pr.WHITE)
            pr.end_texture_mode()
            image = pr.load_image_from_texture(world_on_screen.texture)
            image_to_draw = pr.load_image_colors(image)
            pr.unload_image(image)
            pr.unload_render_texture(world_on_screen)

        if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT) and mouse_position.x < WINDOW_WIDTH:
            mouse_x = int(mouse_position.x + offset_decimal_x * zoom) // zoom
            mouse_y = int(mouse_position.y + offset_decimal_y * zoom) // zoom
            mouse_x = min(mouse_x, size_in_world_x - 1)
            mouse_y = min(mouse_y, size_in_world_y - 1)
            prev_color = 0 if image_to_draw[mouse_y, mouse_x, 0] < 5 else 1
            if first_color == -1:
                first_color = prev_color

            image_to_draw[mouse_y, mouse_x] = BLACK if first_color else RAYWHITE

            if prev_color != first_color:
                pr.update_texture_rec(current_world.texture,
                                      (math.floor(offset_x), math.floor(offset_y), size_in_world_x, size_in_world_y),
                                      image_to_draw)
        else:
            first_color = -1

    # Load selected preset
    if preset >= 0:
        _, file_name, (pos_x, pos_y) = PRESET_PATTERNS[preset]
        if file_name is not None:  # Preset with pattern image to load
            pattern = load_pattern(file_name)
            pr.begin_texture_mode(current_world)
            pr.clear_background(pr.RAYWHITE)
            pr.end_texture_mode()

            h, w = pattern.shape[:2]
            pr.update_texture_rec(current_world.texture,
                                  (WORLD_WIDTH * pos_x - w / 2.0, WORLD_HEIGHT * pos_y - h / 2.0, w, h), pattern)
        else:  # Last preset: random values
            alive = np.random.random((WORLD_HEIGHT, WORLD_WIDTH, 1)) < RANDOM_FILL
            pr.update_texture_rec(current_world.texture, (0, 0, WORLD_WIDTH, WORLD_HEIGHT),
                                  np.where(alive, BLACK, RAYWHITE))

        mode = MODE_PAUSE
        offset_x = WORLD_WIDTH * pos_x - WINDOW_WIDTH / zoom / 2.0
        offset_y = WORLD_HEIGHT * pos_y - WINDOW_HEIGHT / zoom / 2.0

    # Check window draw inside world limits
    offset_x = min(max(offset_x, 0), WORLD_WIDTH - WINDOW_WIDTH / zoom)
    offset_y = min(max(offset_y, 0), WORLD_HEIGHT - WINDOW_HEIGHT / zoom)

    # Rectangle for drawing texture portion to screen
    texture_source_to_screen = (offset_x, offset_y, WINDOW_WIDTH / zoom, WINDOW_HEIGHT / zoom)

    # Draw to texture
    if mode == MODE_RUN and frame_count % frames_per_step == 0:
        # Swap worlds
        current_world, previous_world = previous_world, current_world

        pr.begin_texture_mode(current_world)
        pr.begin_shader_mode(shdr_game_of_life)
        pr.draw_texture_pro(previous_world.texture, WORLD_RECT_SOURCE, WORLD_RECT_DEST, (0, 0), 0.0, pr.RAYWHITE)
        pr.end_shader_mode()
        pr.end_texture_mode()

    # Draw to screen
    pr.begin_drawing()

    pr.draw_texture_pro(current_world.texture, texture_source_to_screen, TEXTURE_ON_SCREEN, (0, 0), 0.0, pr.WHITE)

    pr.draw_line(WINDOW_WIDTH, 0, WINDOW_WIDTH, SCREEN_HEIGHT, (218, 218, 218, 255))
    pr.draw_rectangle(WINDOW_WIDTH, 0, SCREEN_WIDTH - WINDOW_WIDTH, SCREEN_HEIGHT, (232, 232, 232, 255))

    pr.draw_text("Conway's", 704, 4, 20, pr.DARKBLUE)
    pr.draw_text(" game of", 704, 19, 20, pr.DARKBLUE)
    pr.draw_text("  life", 708, 34, 20, pr.DARKBLUE)
    pr.draw_text("in raylib", 757, 42, 6, pr.BLACK)

    pr.draw_text("Presets", 710, 58, 8, pr.GRAY)
    preset = -1
    for i, (name, _, _) in enumerate(PRESET_PATTERNS):
        if gui.button((710.0, 70.0 + 18 * i, 80.0, 16.0), name):
            preset = i

    _, mode = gui.toggle_group((710, 258, 80, 16), "Run\nPause\nDraw", mode)

    pr.draw_text(f"Zoom: {zoom}x", 710, 316, 8, pr.GRAY)
    button_zoom_in = gui.button((710, 328, 80, 16), "Zoom in")
    button_zoom_out = gui.button((710, 346, 80, 16), "Zoom out")

    pr.draw_text(f"Speed: {frames_per_step} frame{'s' if frames_per_step > 1 else ''}", 710, 370, 8, pr.GRAY)
    button_faster = gui.button((710, 382, 80, 16), "Faster")
    button_slower = gui.button((710, 400, 80, 16), "Slower")

    pr.draw_fps(712, 426)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
