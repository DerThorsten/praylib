"""raylib [text] example - inline styling

Ported from raylib/examples/text/text_inline_styling.c (original by Wagner Barongello and Ramon Santamaria, zlib license).
"""
import string

import praylib as pr

HEX_DIGITS = set(string.hexdigits)


def parse_style(text, i):
    """Parse a style tag starting at text[i] == '['

    Returns (kind, hex color text, index after the tag), kind is 'r', 'c', 'b' or None (no tag).
    """
    if i + 2 < len(text) and text[i + 1] == "r" and text[i + 2] == "]":
        return "r", "", i + 3  # Skip "[r]"
    if i + 1 < len(text) and text[i + 1] in "cb":
        j = i + 2  # Skip "[c" or "[b" to start parsing color
        while j < len(text) and text[j] != "]" and text[j] in HEX_DIGITS:
            j += 1
        return text[i + 1], text[i + 2:j], j + 1  # Skip color value retrieved and ']'
    return None, "", i


def draw_text_styled(font, text, position, font_size, spacing, color):
    """Draw text using inline styling

    PARAM: color is the default text color, background color is BLANK by default
    NOTE: Using input color as the base alpha multiplied to inline styles
    """
    # Text inline styling strategy used: [ ] delimiters for format
    # - Define foreground color:      [cRRGGBBAA]
    # - Define background color:      [bRRGGBBAA]
    # - Reset formating:              [r]
    # Example: [bAA00AAFF][cFF0000FF]red text on gray background[r] normal text
    if font.texture.id == 0:
        font = pr.get_font_default()

    col_front = color
    col_back = pr.BLANK
    back_rec_padding = 4  # Background rectangle padding

    text_offset_y = 0.0
    text_offset_x = 0.0
    text_line_spacing = 0.0
    scale_factor = font_size / font.base_size

    i = 0
    while i < len(text):
        ch = text[i]

        if ch == "\n":
            text_offset_y += font_size + text_line_spacing
            text_offset_x = 0.0
        else:
            if ch == "[":  # Process pipe styling
                kind, hex_text, end = parse_style(text, i)
                if kind == "r":  # Reset styling
                    col_front = color
                    col_back = pr.BLANK
                    i = end
                    continue  # Do not draw characters
                if kind is not None:
                    # Convert hex color text into actual Color
                    col = pr.get_color(int(hex_text or "0", 16))
                    if kind == "c":
                        col_front = col
                    else:
                        col_back = col
                    i = end
                    continue  # Do not draw characters

            codepoint = ord(ch)
            glyph = pr.get_glyph_info(font, codepoint)
            if glyph.advance_x == 0:
                increase_x = pr.get_glyph_atlas_rec(font, codepoint).width * scale_factor + spacing
            else:
                increase_x = glyph.advance_x * scale_factor + spacing

            # Draw background rectangle color (if required)
            if col_back.a > 0:
                pr.draw_rectangle_rec((position.x + text_offset_x, position.y + text_offset_y - back_rec_padding,
                                       increase_x, font_size + 2 * back_rec_padding), col_back)

            if ch not in " \t":
                pr.draw_text_codepoint(font, codepoint, (position.x + text_offset_x, position.y + text_offset_y),
                                       font_size, col_front)

            text_offset_x += increase_x

        i += 1


def measure_text_styled(font, text, font_size, spacing):
    """Measure inline styled text

    NOTE: Measuring styled text requires skipping styling data
    WARNING: Not considering line breaks
    """
    if font.texture.id == 0 or not text:
        return pr.Vector2(0, 0)  # Security check

    text_width = 0.0
    text_height = font_size
    scale_factor = font_size / font.base_size
    valid_codepoint_counter = 0

    i = 0
    while i < len(text):
        ch = text[i]

        if ch == "[":  # Ignore pipe inline styling
            kind, _, end = parse_style(text, i)
            if kind is not None:
                i = end
                continue  # Do not measure characters
        elif ch != "\n":
            glyph = pr.get_glyph_info(font, ord(ch))
            if glyph.advance_x > 0:
                text_width += glyph.advance_x
            else:
                text_width += pr.get_glyph_atlas_rec(font, ord(ch)).width + glyph.offset_x

            valid_codepoint_counter += 1

        i += 1

    return pr.Vector2(text_width * scale_factor + (valid_codepoint_counter - 1) * spacing, text_height)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - inline styling")

text_size = pr.Vector2(0, 0)  # Measure text box for provided font and text
col_random = pr.Color(255, 0, 0, 255)  # Random color used on text
frame_counter = 0  # Used to generate a new random color every certain frames

pr.set_target_fps(60)


def frame(dt):
    global text_size, frame_counter

    frame_counter += 1

    if frame_counter % 20 == 0:
        col_random.r = pr.get_random_value(0, 255)
        col_random.g = pr.get_random_value(0, 255)
        col_random.b = pr.get_random_value(0, 255)
        col_random.a = 255

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Text inline styling strategy used: [ ] delimiters for format
    # - Define foreground color:      [cRRGGBBAA]
    # - Define background color:      [bRRGGBBAA]
    # - Reset formating:              [r]
    # Colors defined with [cRRGGBBAA] or [bRRGGBBAA] are multiplied by the base color alpha
    # This allows global transparency control while keeping per-section styling (ex. text fade effects)
    # Example: [bAA00AAFF][cFF0000FF]red text on gray background[r] normal text
    font = pr.get_font_default()

    draw_text_styled(font, "This changes the [cFF0000FF]foreground color[r] of provided text!!!",
                     pr.Vector2(100, 80), 20.0, 2.0, pr.BLACK)

    draw_text_styled(font, "This changes the [bFF00FFFF]background color[r] of provided text!!!",
                     pr.Vector2(100, 120), 20.0, 2.0, pr.BLACK)

    draw_text_styled(font, "This changes the [c00ff00ff][bff0000ff]foreground and background colors[r]!!!",
                     pr.Vector2(100, 160), 20.0, 2.0, pr.BLACK)

    draw_text_styled(font, "This changes the [c00ff00ff]alpha[r] relative [cffffffff][b000000ff]from source[r] [cff000088]color[r]!!!",
                     pr.Vector2(100, 200), 20.0, 2.0, pr.Color(0, 0, 0, 100))

    text = f"Let's be [c{col_random.r:02x}{col_random.g:02x}{col_random.b:02x}FF]CREATIVE[r] !!!"
    draw_text_styled(font, text, pr.Vector2(100, 240), 40.0, 2.0, pr.BLACK)

    text_size = measure_text_styled(font, text, 40.0, 2.0)
    pr.draw_rectangle_lines(100, 240, int(text_size.x), int(text_size.y), pr.GREEN)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
