"""raylib [text] example - rectangle bounds

Ported from raylib/examples/text/text_rectangle_bounds.c (original by Vlad Adrian and Ramon Santamaria, zlib license).
"""
import praylib as pr


def glyph_widths(font):
    """Advance of each glyph (rec width when the advance is 0), font.glyphs / font.recs read once."""
    return [g.advance_x if g.advance_x != 0 else r.width for g, r in zip(font.glyphs, font.recs)]


def draw_text_boxed(font, widths, text, rec, font_size, spacing, word_wrap, tint):
    """Draw text using font inside rectangle limits"""
    draw_text_boxed_selectable(font, widths, text, rec, font_size, spacing, word_wrap, tint, 0, 0, pr.WHITE, pr.WHITE)


def draw_text_boxed_selectable(font, widths, text, rec, font_size, spacing, word_wrap, tint,
                               select_start, select_length, select_tint, select_back_tint):
    """Draw text using font inside rectangle limits with support for text selection

    Works on the characters of a python str (the C version on the bytes of a UTF-8 string).
    """
    length = len(text)

    text_offset_y = 0.0  # Offset between lines (on line break '\n')
    text_offset_x = 0.0  # Offset X to next character to draw

    scale_factor = font_size / font.base_size  # Character rectangle scaling factor

    # Word/character wrapping mechanism variables
    MEASURE_STATE, DRAW_STATE = 0, 1
    state = MEASURE_STATE if word_wrap else DRAW_STATE

    start_line = -1  # Index where to begin drawing (where a line begins)
    end_line = -1    # Index where to stop drawing (where a line ends)
    lastk = -1       # Holds last value of the character position

    i = k = 0
    while i < length:
        # Get next codepoint and glyph index in font
        ch = text[i]
        codepoint = ord(ch)
        index = pr.get_glyph_index(font, codepoint)

        glyph_width = 0.0
        if ch != "\n":
            glyph_width = widths[index] * scale_factor
            if i + 1 < length:
                glyph_width += spacing

        # NOTE: When word_wrap is ON we first measure how much of the text we can draw before going outside of the rec container
        # We store this info in start_line and end_line, then we change states, draw the text between those two variables
        # and change states again and again recursively until the end of the text (or until we get outside of the container)
        # When word_wrap is OFF we don't need the measure state so we go to the drawing state immediately
        # and begin drawing on the next line before we can get outside the container
        if state == MEASURE_STATE:
            # TODO: There are multiple types of spaces in UNICODE, maybe it's a good idea to add support for more
            if ch in " \t\n":
                end_line = i

            if text_offset_x + glyph_width > rec.width:
                end_line = i if end_line < 1 else end_line
                if i == end_line:
                    end_line -= 1
                if start_line + 1 == end_line:
                    end_line = i - 1
                state = 1 - state
            elif i + 1 == length:
                end_line = i
                state = 1 - state
            elif ch == "\n":
                state = 1 - state

            if state == DRAW_STATE:
                text_offset_x = 0.0
                i = start_line
                glyph_width = 0.0

                # Save character position when we switch states
                lastk, k = k - 1, lastk
        else:
            if ch == "\n":
                if not word_wrap:
                    text_offset_y += (font.base_size + font.base_size / 2) * scale_factor
                    text_offset_x = 0.0
            else:
                if not word_wrap and text_offset_x + glyph_width > rec.width:
                    text_offset_y += (font.base_size + font.base_size / 2) * scale_factor
                    text_offset_x = 0.0

                # When text overflows rectangle height limit, just stop drawing
                if text_offset_y + font.base_size * scale_factor > rec.height:
                    break

                # Draw selection background
                is_glyph_selected = False
                if select_start >= 0 and select_start <= k < select_start + select_length:
                    pr.draw_rectangle_rec((rec.x + text_offset_x - 1, rec.y + text_offset_y, glyph_width,
                                           font.base_size * scale_factor), select_back_tint)
                    is_glyph_selected = True

                # Draw current character glyph
                if ch not in " \t":
                    pr.draw_text_codepoint(font, codepoint, (rec.x + text_offset_x, rec.y + text_offset_y),
                                           font_size, select_tint if is_glyph_selected else tint)

            if word_wrap and i == end_line:
                text_offset_y += (font.base_size + font.base_size / 2) * scale_factor
                text_offset_x = 0.0
                start_line = end_line
                end_line = -1
                glyph_width = 0.0
                select_start += lastk - k
                k = lastk

                state = 1 - state

        if text_offset_x != 0 or ch != " ":
            text_offset_x += glyph_width  # avoid leading spaces

        i += 1
        k += 1


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - rectangle bounds")

text = ("Text cannot escape\tthis container\t...word wrap also works when active so here's "
        "a long text for testing.\n\nLorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod "
        "tempor incididunt ut labore et dolore magna aliqua. Nec ullamcorper sit amet risus nullam eget felis eget.")

resizing = False
word_wrap = True

container = pr.Rectangle(25.0, 25.0, SCREEN_WIDTH - 50.0, SCREEN_HEIGHT - 250.0)
resizer = pr.Rectangle(container.x + container.width - 17, container.y + container.height - 17, 14, 14)

# Minimum width and heigh for the container rectangle
MIN_WIDTH = 60
MIN_HEIGHT = 60
MAX_WIDTH = SCREEN_WIDTH - 50.0
MAX_HEIGHT = SCREEN_HEIGHT - 160.0

last_mouse = pr.Vector2(0.0, 0.0)  # Stores last mouse coordinates
border_color = pr.MAROON            # Container border color
font = pr.get_font_default()        # Get default system font
widths = glyph_widths(font)

pr.set_target_fps(60)


def frame(dt):
    global resizing, word_wrap, last_mouse, border_color

    if pr.is_key_pressed(pr.KEY_SPACE):
        word_wrap = not word_wrap

    mouse = pr.get_mouse_position()

    # Check if the mouse is inside the container and toggle border color
    if pr.check_collision_point_rec(mouse, container):
        border_color = pr.fade(pr.MAROON, 0.4)
    elif not resizing:
        border_color = pr.MAROON

    # Container resizing logic
    if resizing:
        if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
            resizing = False

        width = container.width + (mouse.x - last_mouse.x)
        container.width = min(max(width, MIN_WIDTH), MAX_WIDTH)

        height = container.height + (mouse.y - last_mouse.y)
        container.height = min(max(height, MIN_HEIGHT), MAX_HEIGHT)
    else:
        # Check if we're resizing
        if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT) and pr.check_collision_point_rec(mouse, resizer):
            resizing = True

    # Move resizer rectangle properly
    resizer.x = container.x + container.width - 17
    resizer.y = container.y + container.height - 17

    last_mouse = mouse  # Update mouse

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_rectangle_lines_ex(container, 3, border_color)  # Draw container border

    # Draw text in container (add some padding)
    draw_text_boxed(font, widths, text, pr.Rectangle(container.x + 4, container.y + 4, container.width - 4, container.height - 4),
                    20.0, 2.0, word_wrap, pr.GRAY)

    pr.draw_rectangle_rec(resizer, border_color)  # Draw the resize box

    # Draw bottom info
    pr.draw_rectangle(0, SCREEN_HEIGHT - 54, SCREEN_WIDTH, 54, pr.GRAY)
    pr.draw_rectangle_rec((382.0, SCREEN_HEIGHT - 34.0, 12.0, 12.0), pr.MAROON)

    pr.draw_text("Word Wrap: ", 313, SCREEN_HEIGHT - 115, 20, pr.BLACK)
    if word_wrap:
        pr.draw_text("ON", 447, SCREEN_HEIGHT - 115, 20, pr.RED)
    else:
        pr.draw_text("OFF", 447, SCREEN_HEIGHT - 115, 20, pr.BLACK)

    pr.draw_text("Press [SPACE] to toggle word wrap", 218, SCREEN_HEIGHT - 86, 20, pr.GRAY)

    pr.draw_text("Click hold & drag the    to resize the container", 155, SCREEN_HEIGHT - 38, 20, pr.RAYWHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
