"""raylib [text] example - 3d drawing

Ported from raylib/examples/text/text_3d_drawing.c (original by Vlad Adrian, zlib license).

NOTE: Draw a 2D text in 3D space, each letter is drawn in a quad (or 2 quads if backface is set)
where the texture coodinates of each quad map to the texture coordinates of the glyphs
inside the font texture

A more efficient approach, i believe, would be to render the text in a render texture and
map that texture to a plane and render that, or maybe a shader but my method allows more
flexibility...for example to change position of each letter individually to make somethink
like a wavy text effect

Special thanks to:
     @Nighten for the DrawTextStyle() code https://github.com/NightenDushi/Raylib_DrawTextStyle
     Chris Camacho (codifies - http://bedroomcoders.co.uk/) for the alpha discard shader
"""
import math
from dataclasses import dataclass
from pathlib import Path

import praylib as pr
from praylib import rlgl

RESOURCES = Path(__file__).parent / "resources" / "text"
GLSL_VERSION = "300es" if pr.is_web() else "330"

LETTER_BOUNDRY_SIZE = 0.25
TEXT_MAX_LAYERS = 32
LETTER_BOUNDRY_COLOR = pr.VIOLET

SHOW_LETTER_BOUNDRY = False
SHOW_TEXT_BOUNDRY = False


# Configuration structure for waving the text
@dataclass
class WaveTextConfig:
    wave_range: tuple
    wave_speed: tuple
    wave_offset: tuple


@dataclass
class GlyphMetrics:
    """What the drawing needs of a font, read once (font.glyphs / font.recs build python lists)"""
    font: pr.Font
    offsets: list  # (offset_x, offset_y) per glyph
    recs: list     # (x, y, width, height) per glyph
    advances: list  # advance_x per glyph

    @classmethod
    def of(cls, font):
        return cls(font, [(g.offset_x, g.offset_y) for g in font.glyphs],
                   [(r.x, r.y, r.width, r.height) for r in font.recs],
                   [g.advance_x for g in font.glyphs])


def draw_text_codepoint_3d(fm, codepoint, position, font_size, backface, tint):
    """Draw a codepoint in 3D space"""
    font = fm.font
    # Character index position in sprite font
    # NOTE: In case a codepoint is not available in the font, index returned points to '?'
    index = pr.get_glyph_index(font, codepoint)
    scale = font_size / font.base_size
    pad = font.glyph_padding
    offset_x, offset_y = fm.offsets[index]
    rx, ry, rw, rh = fm.recs[index]

    # Character destination rectangle on screen
    # NOTE: We consider chars_padding on drawing
    px = position[0] + (offset_x - pad) * scale
    py = position[1]
    pz = position[2] + (offset_y - pad) * scale

    # Character source rectangle from font texture atlas
    # NOTE: We consider chars padding when drawing, it could be required for outline/glow shader effects
    src_x, src_y, src_w, src_h = rx - pad, ry - pad, rw + 2.0 * pad, rh + 2.0 * pad

    width = (rw + 2.0 * pad) * scale
    height = (rh + 2.0 * pad) * scale

    texture = font.texture
    if texture.id > 0:
        x = y = z = 0.0

        # normalized texture coordinates of the glyph inside the font texture (0.0 -> 1.0)
        tx = src_x / texture.width
        ty = src_y / texture.height
        tw = (src_x + src_w) / texture.width
        th = (src_y + src_h) / texture.height

        if SHOW_LETTER_BOUNDRY:
            pr.draw_cube_wires_v((px + width / 2, py, pz + height / 2), (width, LETTER_BOUNDRY_SIZE, height),
                                 LETTER_BOUNDRY_COLOR)

        rlgl.check_render_batch_limit(4 + 4 * backface)
        rlgl.set_texture(texture.id)

        rlgl.push_matrix()
        rlgl.translatef(px, py, pz)

        rlgl.begin(rlgl.RL_QUADS)
        rlgl.color4ub(tint.r, tint.g, tint.b, tint.a)

        # Front Face
        rlgl.normal3f(0.0, 1.0, 0.0)                                 # Normal Pointing Up
        rlgl.tex_coord2f(tx, ty); rlgl.vertex3f(x, y, z)             # Top Left Of The Texture and Quad
        rlgl.tex_coord2f(tx, th); rlgl.vertex3f(x, y, z + height)    # Bottom Left Of The Texture and Quad
        rlgl.tex_coord2f(tw, th); rlgl.vertex3f(x + width, y, z + height)  # Bottom Right Of The Texture and Quad
        rlgl.tex_coord2f(tw, ty); rlgl.vertex3f(x + width, y, z)     # Top Right Of The Texture and Quad

        if backface:
            # Back Face
            rlgl.normal3f(0.0, -1.0, 0.0)                                  # Normal Pointing Down
            rlgl.tex_coord2f(tx, ty); rlgl.vertex3f(x, y, z)               # Top Right Of The Texture and Quad
            rlgl.tex_coord2f(tw, ty); rlgl.vertex3f(x + width, y, z)       # Top Left Of The Texture and Quad
            rlgl.tex_coord2f(tw, th); rlgl.vertex3f(x + width, y, z + height)  # Bottom Left Of The Texture and Quad
            rlgl.tex_coord2f(tx, th); rlgl.vertex3f(x, y, z + height)      # Bottom Right Of The Texture and Quad
        rlgl.end()
        rlgl.pop_matrix()

        rlgl.set_texture(0)


def glyph_advance(fm, index, scale):
    rec_width = fm.recs[index][2]
    advance = fm.advances[index]
    return (rec_width if advance == 0 else advance) * scale


def draw_text_3d(fm, text, position, font_size, font_spacing, line_spacing, backface, tint):
    """Draw a 2D text in 3D space"""
    text_offset_y = 0.0  # Offset between lines (on line break '\n')
    text_offset_x = 0.0  # Offset X to next character to draw

    scale = font_size / fm.font.base_size

    for ch in text:
        codepoint = ord(ch)
        index = pr.get_glyph_index(fm.font, codepoint)

        if ch == "\n":
            # NOTE: Fixed line spacing of 1.5 line-height
            # TODO: Support custom line spacing defined by user
            text_offset_y += font_size + line_spacing
            text_offset_x = 0.0
        else:
            if ch not in " \t":
                draw_text_codepoint_3d(fm, codepoint, (position[0] + text_offset_x, position[1], position[2] + text_offset_y),
                                       font_size, backface, tint)

            text_offset_x += glyph_advance(fm, index, scale) + font_spacing


def draw_text_wave_3d(fm, text, position, font_size, font_spacing, line_spacing, backface, config, time, tint):
    """Draw a 2D text in 3D space and wave the parts that start with `~~` and end with `~~`

    This is a modified version of the original code by @Nighten found here https://github.com/NightenDushi/Raylib_DrawTextStyle
    """
    text_offset_y = 0.0  # Offset between lines (on line break '\n')
    text_offset_x = 0.0  # Offset X to next character to draw

    scale = font_size / fm.font.base_size

    wave = False

    i = k = 0
    while i < len(text):
        ch = text[i]
        codepoint = ord(ch)
        index = pr.get_glyph_index(fm.font, codepoint)

        if ch == "\n":
            # NOTE: Fixed line spacing of 1.5 line-height
            # TODO: Support custom line spacing defined by user
            text_offset_y += font_size + line_spacing
            text_offset_x = 0.0
            k = 0
        elif ch == "~":
            if text[i + 1:i + 2] == "~":
                i += 1
                wave = not wave
        else:
            if ch not in " \t":
                x, y, z = position
                if wave:  # Apply the wave effect
                    x += math.sin(time * config.wave_speed[0] - k * config.wave_offset[0]) * config.wave_range[0]
                    y += math.sin(time * config.wave_speed[1] - k * config.wave_offset[1]) * config.wave_range[1]
                    z += math.sin(time * config.wave_speed[2] - k * config.wave_offset[2]) * config.wave_range[2]

                draw_text_codepoint_3d(fm, codepoint, (x + text_offset_x, y, z + text_offset_y), font_size, backface, tint)

            text_offset_x += glyph_advance(fm, index, scale) + font_spacing

        i += 1
        k += 1


def measure_text_wave_3d(fm, text, font_size, font_spacing, line_spacing):
    """Measure a text in 3D ignoring the `~~` chars"""
    temp_len = 0       # Used to count longer text line num chars
    len_counter = 0

    temp_text_width = 0.0  # Used to count longer text line width

    scale = font_size / fm.font.base_size
    text_height = scale
    text_width = 0.0

    i = 0
    while i < len(text):
        ch = text[i]
        index = pr.get_glyph_index(fm.font, ord(ch))

        if ch != "\n":
            if ch == "~" and text[i + 1:i + 2] == "~":
                i += 1
            else:
                len_counter += 1
                if fm.advances[index] != 0:
                    text_width += fm.advances[index] * scale
                else:
                    text_width += (fm.recs[index][2] + fm.offsets[index][0]) * scale
        else:
            temp_text_width = max(temp_text_width, text_width)
            len_counter = 0
            text_width = 0.0
            text_height += font_size + line_spacing

        temp_len = max(temp_len, len_counter)
        i += 1

    temp_text_width = max(temp_text_width, text_width)

    # Adds chars spacing to measure
    return pr.Vector3(temp_text_width + (temp_len - 1) * font_spacing, 0.25, text_height)


def generate_random_color(s, v):
    """Generates a nice color with a random hue"""
    PHI = 0.618033988749895  # Golden ratio conjugate
    h = float(pr.get_random_value(0, 360))
    h = math.fmod(h + h * PHI, 360.0)
    return pr.color_from_hsv(h, s, v)


def make_camera(spin):
    return pr.Camera3D(position=(-10.0, 15.0, -10.0) if spin else (10.0, 10.0, -10.0),  # Camera position
                       target=(0.0, 0.0, 0.0),     # Camera looking at point
                       up=(0.0, 1.0, 0.0),         # Camera up vector (rotation towards target)
                       fovy=45.0,                  # Camera field-of-view Y
                       projection=pr.CAMERA_PERSPECTIVE)  # Camera projection type


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT | pr.FLAG_VSYNC_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - 3d drawing")

spin = True         # Spin the camera?
multicolor = False  # Multicolor mode

# Define the camera to look into our 3d world
camera = make_camera(spin)
camera_mode = pr.CAMERA_ORBITAL

cube_position = pr.Vector3(0.0, 1.0, 0.0)
cube_size = pr.Vector3(2.0, 2.0, 2.0)

# Use the default font
default_font = GlyphMetrics.of(pr.get_font_default())
font = default_font
font_size = 0.8
font_spacing = 0.05
line_spacing = -0.1

# Set the text (using markdown!)
text = "Hello ~~World~~ in 3D!"
MAX_TEXT_LENGTH = 63
layers = 1
layer_distance = 0.01

wcfg = WaveTextConfig(wave_range=(0.45, 0.45, 0.45), wave_speed=(3.0, 3.0, 0.5), wave_offset=(0.35, 0.35, 0.35))

time = 0.0

# Setup a light and dark color
light = pr.MAROON
dark = pr.RED

# Load the alpha discard shader
alpha_discard = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/alpha_discard.fs"))

# Array filled with multiple random colors (when multicolor mode is set)
multi = [pr.BLANK] * TEXT_MAX_LAYERS

pr.disable_cursor()  # Limit cursor to relative movement inside the window

pr.set_target_fps(60)


def frame(dt):
    global SHOW_LETTER_BOUNDRY, SHOW_TEXT_BOUNDRY, spin, multicolor, camera, camera_mode, font, font_size
    global font_spacing, line_spacing, text, layers, layer_distance, time, light, dark, multi

    pr.update_camera(camera, camera_mode)

    # Handle font files dropped
    if pr.is_file_dropped():
        dropped_files = pr.load_dropped_files()

        # NOTE: We only support first ttf file dropped
        if pr.is_file_extension(dropped_files[0], ".ttf"):
            font = GlyphMetrics.of(pr.load_font_ex(dropped_files[0], int(font_size)))
        elif pr.is_file_extension(dropped_files[0], ".fnt"):
            font = GlyphMetrics.of(pr.load_font(dropped_files[0]))
            font_size = float(font.font.base_size)

    # Handle Events
    if pr.is_key_pressed(pr.KEY_F1):
        SHOW_LETTER_BOUNDRY = not SHOW_LETTER_BOUNDRY
    if pr.is_key_pressed(pr.KEY_F2):
        SHOW_TEXT_BOUNDRY = not SHOW_TEXT_BOUNDRY
    if pr.is_key_pressed(pr.KEY_F3):
        # Handle camera change
        spin = not spin
        # we need to reset the camera when changing modes
        camera = make_camera(spin)
        camera_mode = pr.CAMERA_ORBITAL if spin else pr.CAMERA_FREE

    # Handle clicking the cube
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        ray = pr.get_screen_to_world_ray(pr.get_mouse_position(), camera)

        # Check collision between ray and box
        half = cube_size * 0.5
        collision = pr.get_ray_collision_box(ray, pr.BoundingBox(min=cube_position - half, max=cube_position + half))
        if collision.hit:
            # Generate new random colors
            light = generate_random_color(0.5, 0.78)
            dark = generate_random_color(0.4, 0.58)

    # Handle text layers changes
    if pr.is_key_pressed(pr.KEY_HOME):
        if layers > 1:
            layers -= 1
    elif pr.is_key_pressed(pr.KEY_END):
        if layers < TEXT_MAX_LAYERS:
            layers += 1

    # Handle text changes
    if pr.is_key_pressed(pr.KEY_LEFT):
        font_size -= 0.5
    elif pr.is_key_pressed(pr.KEY_RIGHT):
        font_size += 0.5
    elif pr.is_key_pressed(pr.KEY_UP):
        font_spacing -= 0.1
    elif pr.is_key_pressed(pr.KEY_DOWN):
        font_spacing += 0.1
    elif pr.is_key_pressed(pr.KEY_PAGE_UP):
        line_spacing -= 0.1
    elif pr.is_key_pressed(pr.KEY_PAGE_DOWN):
        line_spacing += 0.1
    elif pr.is_key_down(pr.KEY_INSERT):
        layer_distance -= 0.001
    elif pr.is_key_down(pr.KEY_DELETE):
        layer_distance += 0.001
    elif pr.is_key_pressed(pr.KEY_TAB):
        multicolor = not multicolor  # Enable /disable multicolor mode

        if multicolor:
            # Fill color array with random colors
            multi = []
            for _ in range(TEXT_MAX_LAYERS):
                color = generate_random_color(0.5, 0.8)
                color.a = pr.get_random_value(0, 255)
                multi.append(color)

    # Handle text input
    ch = pr.get_char_pressed()
    if pr.is_key_pressed(pr.KEY_BACKSPACE):
        # Remove last char
        text = text[:-1]
    elif pr.is_key_pressed(pr.KEY_ENTER):
        # handle newline
        if len(text) < MAX_TEXT_LENGTH:
            text += "\n"
    elif ch > 0 and len(text) < MAX_TEXT_LENGTH:
        # append only printable chars
        text += chr(ch)

    # Measure 3D text so we can center it
    tbox = measure_text_wave_3d(font, text, font_size, font_spacing, line_spacing)

    quads = 0         # Reset quad counter
    time += pr.get_frame_time()  # Update timer needed by `draw_text_wave_3d()`

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_cube_v(cube_position, cube_size, dark)
    pr.draw_cube_wires(cube_position, 2.1, 2.1, 2.1, light)

    pr.draw_grid(10, 2.0)

    # Use a shader to handle the depth buffer issue with transparent textures
    # NOTE: more info at https://bedroomcoders.co.uk/posts/198
    pr.begin_shader_mode(alpha_discard)

    # Draw the 3D text above the red cube
    rlgl.push_matrix()
    rlgl.rotatef(90.0, 1.0, 0.0, 0.0)
    rlgl.rotatef(90.0, 0.0, 0.0, -1.0)

    for i in range(layers):
        clr = multi[i] if multicolor else light
        draw_text_wave_3d(font, text, (-tbox.x / 2.0, layer_distance * i, -4.5), font_size, font_spacing, line_spacing,
                          True, wcfg, time, clr)

    # Draw the text boundry if set
    if SHOW_TEXT_BOUNDRY:
        pr.draw_cube_wires_v((0.0, 0.0, -4.5 + tbox.z / 2), tbox, dark)
    rlgl.pop_matrix()

    # Don't draw the letter boundries for the 3D text below
    slb = SHOW_LETTER_BOUNDRY
    SHOW_LETTER_BOUNDRY = False

    # Draw 3D options (use default font)
    rlgl.push_matrix()
    rlgl.rotatef(180.0, 0.0, 1.0, 0.0)
    options = [
        (f"< SIZE: {font_size:2.1f} >", pr.BLUE),
        (f"< SPACING: {font_spacing:2.1f} >", pr.BLUE),
        (f"< LINE: {line_spacing:2.1f} >", pr.BLUE),
        (f"< LBOX: {'ON' if slb else 'OFF':>3} >", pr.RED),
        (f"< TBOX: {'ON' if SHOW_TEXT_BOUNDRY else 'OFF':>3} >", pr.RED),
        (f"< LAYER DISTANCE: {layer_distance:.3f} >", pr.DARKPURPLE),
    ]
    z = 2.0
    for opt, color in options:
        quads += len(opt)
        m = pr.measure_text_ex(default_font.font, opt, 0.8, 0.1)
        draw_text_3d(default_font, opt, (-m.x / 2.0, 0.01, z), 0.8, 0.1, 0.0, False, color)
        z += 0.5 + m.y
    rlgl.pop_matrix()

    # Draw 3D info text (use default font)
    infos = [
        ("All the text displayed here is in 3D", 1.0, 1.5),
        ("press [Left]/[Right] to change the font size", 0.6, 0.5),
        ("press [Up]/[Down] to change the font spacing", 0.6, 0.5),
        ("press [PgUp]/[PgDown] to change the line spacing", 0.6, 0.5),
        ("press [F1] to toggle the letter boundry", 0.6, 0.5),
        ("press [F2] to toggle the text boundry", 0.6, 0.5),
    ]
    z = 2.0
    for opt, size, gap in infos:
        quads += len(opt)
        m = pr.measure_text_ex(default_font.font, opt, size, 0.05)
        draw_text_3d(default_font, opt, (-m.x / 2.0, 0.01, z), size, 0.05, 0.0, False, pr.DARKBLUE)
        z += gap + m.y

    SHOW_LETTER_BOUNDRY = slb
    pr.end_shader_mode()

    pr.end_mode_3d()

    # Draw 2D info text & stats
    pr.draw_text("Drag & drop a font file to change the font!\nType something, see what happens!\n\n"
                 "Press [F3] to toggle the camera", 10, 35, 10, pr.BLACK)

    quads += len(text) * 2 * layers
    lines = [
        (f"{layers:2} layer(s) | {'ORBITAL' if spin else 'FREE'} camera | {quads:4} quads ({quads * 4:4} verts)", pr.DARKGREEN),
        ("[Home]/[End] to add/remove 3D text layers", pr.DARKGRAY),
        ("[Insert]/[Delete] to increase/decrease distance between layers", pr.DARKGRAY),
        ("click the [CUBE] for a random color", pr.DARKGRAY),
        ("[Tab] to toggle multicolor mode", pr.DARKGRAY),
    ]
    for n, (tmp, color) in enumerate(lines):
        width = pr.measure_text(tmp, 10)
        pr.draw_text(tmp, SCREEN_WIDTH - 20 - width, 10 + 15 * n, 10, color)

    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
