"""raylib [text] example - unicode emojis

Ported from raylib/examples/text/text_unicode_emojis.c (original by Vlad Adrian and Ramon Santamaria, zlib license).
"""
from dataclasses import dataclass
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "text"

EMOJI_PER_WIDTH = 8
EMOJI_PER_HEIGHT = 4

# String containing 180 emoji codepoints
EMOJI_CODEPOINTS = (
    "🌀😀😂🤣😃😆😉😋😎😍😘😗😙😚🙂🤗🤩🤔🤨😐😑😶🙄😏😣😥😮🤐😯😪😫😴😌😛😝🤤😒😕🙃🤑😲🙁😖😞😟😤😢"
    "😭😦😩🤯😬😰😱😳🤪😵😡😠🤬😷🤒🤕🤢🤮🤧😇🤠🤫🤭🧐🤓😈👿👹👺💀👻👽👾🤖💩😺😸😹😻😽🙀😿🌾🌿🍀🍃🍇🍓"
    "🥝🍅🥥🥑🍆🥔🥕🌽🌶🥒🥦🍄🥜🌰🍞🥐🥖🥨🥞🧀🍖🍗🥩🥓🍔🍟🍕🌭🥪🌮🌯🥙🥚🍳🥘🍲🥣🥗🍿🥫🍱🍘🍝🍠🍢🍥🍡🥟"
    "🥡🍦🍪🎂🍰🥧🍫🍯🍼🥛🍵🍶🍾🍷🍻🥂🥃🥤🥢👁👅👄💋💘💓💗💙💛🧡💜🖤💝💟💌💤💢💣"
)

# Array containing all of the emojis messages: (text, language)
MESSAGES = [
    ("Falsches Üben von Xylophonmusik quält jeden größeren Zwerg", "German"),
    ("Beiß nicht in die Hand, die dich füttert.", "German"),
    ("Außerordentliche Übel erfordern außerordentliche Mittel.", "German"),
    ("Կրնամ ապակի ուտել և ինծի անհանգիստ չըներ", "Armenian"),
    ("Երբ որ կացինը եկաւ անտառ, ծառերը ասացին... «Կոտը մերոնցից է:»", "Armenian"),
    ("Գառը՝ գարնան, ձիւնը՝ ձմռան", "Armenian"),
    ("Jeżu klątw, spłódź Finom część gry hańb!", "Polish"),
    ("Dobrymi chęciami jest piekło wybrukowane.", "Polish"),
    ("Îți mulțumesc că ai ales raylib.\nȘi sper să ai o zi bună!", "Romanian"),
    ("Эх, чужак, общий съём цен шляп (юфть) вдрызг!", "Russian"),
    ("Я люблю raylib!", "Russian"),
    ("Молчи, скрывайся и таи\nИ чувства и мечты свои –\nПускай в душевной глубине\nИ всходят и зайдут оне\n"
     "Как звезды ясные в ночи-\nЛюбуйся ими – и молчи.", "Russian"),
    ("Voix ambiguë d’un cœur qui au zéphyr préfère les jattes de kiwi", "French"),
    ("Benjamín pidió una bebida de kiwi y fresa; Noé, sin vergüenza, la más exquisita champaña del menú.", "Spanish"),
    ("Ταχίστη αλώπηξ βαφής ψημένη γη, δρασκελίζει υπέρ νωθρού κυνός", "Greek"),
    ("Η καλύτερη άμυνα είναι η επίθεση.", "Greek"),
    ("Χρόνια και ζαμάνια!", "Greek"),
    ("Πώς τα πας σήμερα;", "Greek"),
    ("我能吞下玻璃而不伤身体。", "Chinese"),
    ("你吃了吗？", "Chinese"),
    ("不作不死。", "Chinese"),
    ("最近好吗？", "Chinese"),
    ("塞翁失马，焉知非福。", "Chinese"),
    ("千军易得, 一将难求", "Chinese"),
    ("万事开头难。", "Chinese"),
    ("风无常顺，兵无常胜。", "Chinese"),
    ("活到老，学到老。", "Chinese"),
    ("一言既出，驷马难追。", "Chinese"),
    ("路遥知马力，日久见人心", "Chinese"),
    ("有理走遍天下，无理寸步难行。", "Chinese"),
    ("猿も木から落ちる", "Japanese"),
    ("亀の甲より年の功", "Japanese"),
    ("うらやまし  思ひ切る時  猫の恋", "Japanese"),
    ("虎穴に入らずんば虎子を得ず。", "Japanese"),
    ("二兎を追う者は一兎をも得ず。", "Japanese"),
    ("馬鹿は死ななきゃ治らない。", "Japanese"),
    ("枯野路に　影かさなりて　わかれけり", "Japanese"),
    ("繰り返し麦の畝縫ふ胡蝶哉", "Japanese"),
    ("아득한 바다 위에 갈매기 두엇 날아 돈다.\n너훌너훌 시를 쓴다. 모르는 나라 글자다.\n"
     "널따란 하늘 복판에 나도 같이 시를 쓴다.", "Korean"),
    ("제 눈에 안경이다", "Korean"),
    ("꿩 먹고 알 먹는다", "Korean"),
    ("로마는 하루아침에 이루어진 것이 아니다", "Korean"),
    ("고생 끝에 낙이 온다", "Korean"),
    ("개천에서 용 난다", "Korean"),
    ("안녕하세요?", "Korean"),
    ("만나서 반갑습니다", "Korean"),
    ("한국말 하실 줄 아세요?", "Korean"),
]


@dataclass
class Emoji:
    index: int = 0       # Index inside EMOJI_CODEPOINTS
    message: int = 0     # Message index
    color: pr.Color = None  # Emoji color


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

        text_offset_x += glyph_width

        i += 1
        k += 1


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT | pr.FLAG_VSYNC_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - unicode emojis")

# Load the font resources
# NOTE: font_asian is for asian languages,
# font_emoji is the emojis and font_default is used for everything else
font_default = pr.load_font(str(RESOURCES / "dejavu.fnt"))  # Requires "resources/dejavu.png"
font_asian = pr.load_font(str(RESOURCES / "noto_cjk.fnt"))   # Requires "resources/noto_cjk.png"
font_emoji = pr.load_font(str(RESOURCES / "symbola.fnt"))    # Requires "resources/symbola.png"
widths = {"default": glyph_widths(font_default), "asian": glyph_widths(font_asian)}

emojis = [Emoji() for _ in range(EMOJI_PER_WIDTH * EMOJI_PER_HEIGHT)]
hovered = -1
selected = -1
hovered_pos = pr.Vector2(0.0, 0.0)
selected_pos = pr.Vector2(0.0, 0.0)


def randomize_emoji():
    """Fills the emoji array with random emojis (only those emojis present in font_emoji)"""
    global hovered, selected
    hovered = selected = -1
    start = pr.get_random_value(45, 360)

    for i, emoji in enumerate(emojis):
        # 0-179 emoji codepoints
        emoji.index = pr.get_random_value(0, len(EMOJI_CODEPOINTS) - 1)

        # Generate a random color for this emoji
        emoji.color = pr.fade(pr.color_from_hsv(float((start * (i + 1)) % 360), 0.6, 0.85), 0.8)

        # Set a random message for this emoji
        emoji.message = pr.get_random_value(0, len(MESSAGES) - 1)


# Set a random set of emojis when starting up
randomize_emoji()

pr.set_target_fps(60)


def frame(dt):
    global hovered, selected, hovered_pos, selected_pos

    # Add a new set of emojis when SPACE is pressed
    if pr.is_key_pressed(pr.KEY_SPACE):
        randomize_emoji()

    # Set the selected emoji
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT) and hovered != -1 and hovered != selected:
        selected = hovered
        selected_pos = hovered_pos

    mouse = pr.get_mouse_position()
    position = pr.Vector2(28.8, 10.0)
    hovered = -1

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw random emojis in the background
    size = font_emoji.base_size
    for i, emoji in enumerate(emojis):
        txt = EMOJI_CODEPOINTS[emoji.index]
        emoji_rect = pr.Rectangle(position.x, position.y, size, size)

        if not pr.check_collision_point_rec(mouse, emoji_rect):
            pr.draw_text_ex(font_emoji, txt, position, size, 1.0,
                            emoji.color if selected == i else pr.fade(pr.LIGHTGRAY, 0.4))
        else:
            pr.draw_text_ex(font_emoji, txt, position, size, 1.0, emoji.color)
            hovered = i
            hovered_pos = pr.Vector2(position.x, position.y)

        if i != 0 and i % EMOJI_PER_WIDTH == 0:
            position.y += size + 24.25
            position.x = 28.8
        else:
            position.x += size + 28.8

    # Draw the message when a emoji is selected
    if selected != -1:
        text, language = MESSAGES[emojis[selected].message]
        horizontal_padding, vertical_padding = 20, 30

        # Set correct font for asian languages
        asian = language in ("Chinese", "Korean", "Japanese")
        font = font_asian if asian else font_default

        # Calculate size for the message box (approximate the height and width)
        sz = pr.measure_text_ex(font, text, font.base_size, 1.0)
        if sz.x > 300:
            sz.y *= sz.x / 300
            sz.x = 300
        elif sz.x < 160:
            sz.x = 160

        msg_rect = pr.Rectangle(selected_pos.x - 38.8, selected_pos.y,
                                2 * horizontal_padding + sz.x, 2 * vertical_padding + sz.y)
        msg_rect.y -= msg_rect.height

        # Coordinates for the chat bubble triangle
        a = pr.Vector2(selected_pos.x, msg_rect.y + msg_rect.height)
        b = pr.Vector2(a.x + 8, a.y + 10)
        c = pr.Vector2(a.x + 10, a.y)

        # Don't go outside the screen
        if msg_rect.x < 10:
            msg_rect.x += 28
        if msg_rect.y < 10:
            msg_rect.y = selected_pos.y + 84
            a.y = msg_rect.y
            c.y = a.y
            b.y = a.y - 10

            # Swap values so we can actually render the triangle :(
            a, b = b, a

        if msg_rect.x + msg_rect.width > SCREEN_WIDTH:
            msg_rect.x -= (msg_rect.x + msg_rect.width) - SCREEN_WIDTH + 10

        # Draw chat bubble
        pr.draw_rectangle_rec(msg_rect, emojis[selected].color)
        pr.draw_triangle(a, b, c, emojis[selected].color)

        # Draw the main text message
        text_rect = pr.Rectangle(msg_rect.x + horizontal_padding / 2, msg_rect.y + vertical_padding / 2,
                                 msg_rect.width - horizontal_padding, msg_rect.height)
        draw_text_boxed(font, widths["asian" if asian else "default"], text, text_rect, font.base_size, 1.0, True, pr.WHITE)

        # Draw the info text below the main message
        info = f"{language} {len(text)} characters {len(text.encode())} bytes"
        sz = pr.measure_text_ex(pr.get_font_default(), info, 10, 1.0)

        pr.draw_text(info, int(text_rect.x + text_rect.width - sz.x), int(msg_rect.y + msg_rect.height - sz.y - 2),
                     10, pr.RAYWHITE)

    # Draw the info text
    pr.draw_text("These emojis have something to tell you, click each to find out!",
                 (SCREEN_WIDTH - 650) // 2, SCREEN_HEIGHT - 40, 20, pr.GRAY)
    pr.draw_text("Each emoji is a unicode character from a font, not a texture... Press [SPACEBAR] to refresh",
                 (SCREEN_WIDTH - 484) // 2, SCREEN_HEIGHT - 16, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
