"""raylib [textures] example - tiled drawing

Ported from raylib/examples/textures/textures_tiled_drawing.c
(original by Vlad Adrian and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
OPT_WIDTH = 220  # Max width for the options container
MARGIN_SIZE = 8  # Size for the margins
COLOR_SIZE = 16  # Size of the color select buttons


def draw_texture_tiled(texture, source, dest, origin, rotation, scale, tint):
    """Draw part of a texture (defined by a rectangle) with rotation and scale tiled into dest"""
    if texture.id <= 0 or scale <= 0:
        return  # Wanna see a infinite loop?!...just delete this line!
    if source.width == 0 or source.height == 0:
        return

    tile_width, tile_height = int(source.width * scale), int(source.height * scale)
    if dest.width < tile_width and dest.height < tile_height:
        # Can fit only one tile
        pr.draw_texture_pro(texture, (source.x, source.y, dest.width / tile_width * source.width,
                                      dest.height / tile_height * source.height),
                            (dest.x, dest.y, dest.width, dest.height), origin, rotation, tint)
    elif dest.width <= tile_width:
        # Tiled vertically (one column)
        dy = 0
        while dy + tile_height < dest.height:
            pr.draw_texture_pro(texture, (source.x, source.y, dest.width / tile_width * source.width, source.height),
                                (dest.x, dest.y + dy, dest.width, tile_height), origin, rotation, tint)
            dy += tile_height

        # Fit last tile
        if dy < dest.height:
            pr.draw_texture_pro(texture, (source.x, source.y, dest.width / tile_width * source.width,
                                          (dest.height - dy) / tile_height * source.height),
                                (dest.x, dest.y + dy, dest.width, dest.height - dy), origin, rotation, tint)
    elif dest.height <= tile_height:
        # Tiled horizontally (one row)
        dx = 0
        while dx + tile_width < dest.width:
            pr.draw_texture_pro(texture, (source.x, source.y, source.width, dest.height / tile_height * source.height),
                                (dest.x + dx, dest.y, tile_width, dest.height), origin, rotation, tint)
            dx += tile_width

        # Fit last tile
        if dx < dest.width:
            pr.draw_texture_pro(texture, (source.x, source.y, (dest.width - dx) / tile_width * source.width,
                                          dest.height / tile_height * source.height),
                                (dest.x + dx, dest.y, dest.width - dx, dest.height), origin, rotation, tint)
    else:
        # Tiled both horizontally and vertically (rows and columns)
        dx = 0
        while dx + tile_width < dest.width:
            dy = 0
            while dy + tile_height < dest.height:
                pr.draw_texture_pro(texture, source, (dest.x + dx, dest.y + dy, tile_width, tile_height),
                                    origin, rotation, tint)
                dy += tile_height

            if dy < dest.height:
                pr.draw_texture_pro(texture, (source.x, source.y, source.width,
                                              (dest.height - dy) / tile_height * source.height),
                                    (dest.x + dx, dest.y + dy, tile_width, dest.height - dy), origin, rotation, tint)
            dx += tile_width

        # Fit last column of tiles
        if dx < dest.width:
            dy = 0
            while dy + tile_height < dest.height:
                pr.draw_texture_pro(texture, (source.x, source.y, (dest.width - dx) / tile_width * source.width,
                                              source.height),
                                    (dest.x + dx, dest.y + dy, dest.width - dx, tile_height), origin, rotation, tint)
                dy += tile_height

            # Draw final tile in the bottom right corner
            if dy < dest.height:
                pr.draw_texture_pro(texture, (source.x, source.y, (dest.width - dx) / tile_width * source.width,
                                              (dest.height - dy) / tile_height * source.height),
                                    (dest.x + dx, dest.y + dy, dest.width - dx, dest.height - dy),
                                    origin, rotation, tint)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
if not pr.is_web():
    pr.set_config_flags(pr.FLAG_WINDOW_RESIZABLE)  # Make the window resizable
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - tiled drawing")

# NOTE: Textures MUST be loaded after Window initialization (OpenGL context is required)
tex_pattern = pr.load_texture(str(RESOURCES / "patterns.png"))
pr.set_texture_filter(tex_pattern, pr.TEXTURE_FILTER_BILINEAR)  # Makes the texture smoother when upscaled

# Coordinates for all patterns inside the texture
rec_pattern = [
    pr.Rectangle(3, 3, 66, 66),
    pr.Rectangle(75, 3, 100, 100),
    pr.Rectangle(3, 75, 66, 66),
    pr.Rectangle(7, 156, 50, 50),
    pr.Rectangle(85, 106, 90, 45),
    pr.Rectangle(75, 154, 100, 60),
]

# Setup colors
colors = [pr.BLACK, pr.MAROON, pr.ORANGE, pr.BLUE, pr.PURPLE, pr.BEIGE, pr.LIME, pr.RED, pr.DARKGRAY, pr.SKYBLUE]

# Calculate rectangle for each color
color_rec = []
x = y = 0
for i in range(len(colors)):
    color_rec.append(pr.Rectangle(2 + MARGIN_SIZE + x, 22 + 256 + MARGIN_SIZE + y, COLOR_SIZE * 2, COLOR_SIZE))
    if i == len(colors) // 2 - 1:
        x = 0
        y += COLOR_SIZE + MARGIN_SIZE
    else:
        x += COLOR_SIZE * 2 + MARGIN_SIZE

active_pattern, active_col = 0, 0
scale, rotation = 1.0, 0.0

pr.set_target_fps(60)


def frame(dt):
    global active_pattern, active_col, scale, rotation

    # Handle mouse
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        mouse = pr.get_mouse_position()

        # Check which pattern was clicked and set it as the active pattern
        for i, rec in enumerate(rec_pattern):
            if pr.check_collision_point_rec(mouse, (2 + MARGIN_SIZE + rec.x, 40 + MARGIN_SIZE + rec.y,
                                                    rec.width, rec.height)):
                active_pattern = i
                break

        # Check to see which color was clicked and set it as the active color
        for i, rec in enumerate(color_rec):
            if pr.check_collision_point_rec(mouse, rec):
                active_col = i
                break

    # Handle keys: change scale
    if pr.is_key_pressed(pr.KEY_UP):
        scale += 0.25
    if pr.is_key_pressed(pr.KEY_DOWN):
        scale -= 0.25
    if scale > 10:
        scale = 10.0
    elif scale <= 0:
        scale = 0.25

    # Handle keys: change rotation
    if pr.is_key_pressed(pr.KEY_LEFT):
        rotation -= 25
    if pr.is_key_pressed(pr.KEY_RIGHT):
        rotation += 25

    # Handle keys: reset
    if pr.is_key_pressed(pr.KEY_SPACE):
        rotation, scale = 0.0, 1.0

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw the tiled area
    draw_texture_tiled(tex_pattern, rec_pattern[active_pattern],
                       pr.Rectangle(OPT_WIDTH + MARGIN_SIZE, MARGIN_SIZE,
                                    pr.get_screen_width() - OPT_WIDTH - 2 * MARGIN_SIZE,
                                    pr.get_screen_height() - 2 * MARGIN_SIZE),
                       (0, 0), rotation, scale, colors[active_col])

    # Draw options
    pr.draw_rectangle(MARGIN_SIZE, MARGIN_SIZE, OPT_WIDTH - MARGIN_SIZE, pr.get_screen_height() - 2 * MARGIN_SIZE,
                      pr.color_alpha(pr.LIGHTGRAY, 0.5))

    pr.draw_text("Select Pattern", 2 + MARGIN_SIZE, 30 + MARGIN_SIZE, 10, pr.BLACK)
    pr.draw_texture(tex_pattern, 2 + MARGIN_SIZE, 40 + MARGIN_SIZE, pr.BLACK)
    rec = rec_pattern[active_pattern]
    pr.draw_rectangle(2 + MARGIN_SIZE + int(rec.x), 40 + MARGIN_SIZE + int(rec.y), int(rec.width), int(rec.height),
                      pr.color_alpha(pr.DARKBLUE, 0.3))

    pr.draw_text("Select Color", 2 + MARGIN_SIZE, 10 + 256 + MARGIN_SIZE, 10, pr.BLACK)
    for i, (rec, color) in enumerate(zip(color_rec, colors)):
        pr.draw_rectangle_rec(rec, color)
        if active_col == i:
            pr.draw_rectangle_lines_ex(rec, 3, pr.color_alpha(pr.WHITE, 0.5))

    pr.draw_text("Scale (UP/DOWN to change)", 2 + MARGIN_SIZE, 80 + 256 + MARGIN_SIZE, 10, pr.BLACK)
    pr.draw_text(f"{scale:.2f}x", 2 + MARGIN_SIZE, 92 + 256 + MARGIN_SIZE, 20, pr.BLACK)

    pr.draw_text("Rotation (LEFT/RIGHT to change)", 2 + MARGIN_SIZE, 122 + 256 + MARGIN_SIZE, 10, pr.BLACK)
    pr.draw_text(f"{rotation:.0f} degrees", 2 + MARGIN_SIZE, 134 + 256 + MARGIN_SIZE, 20, pr.BLACK)

    pr.draw_text("Press [SPACE] to reset", 2 + MARGIN_SIZE, 164 + 256 + MARGIN_SIZE, 10, pr.DARKBLUE)

    # Draw FPS
    pr.draw_text(f"{pr.get_fps()} FPS", 2 + MARGIN_SIZE, 2 + MARGIN_SIZE, 20, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
