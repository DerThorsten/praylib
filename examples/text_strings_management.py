"""raylib [text] example - strings management

Ported from raylib/examples/text/text_strings_management.c (original by David Buzatto, zlib license).
"""
import re
from dataclasses import dataclass, field

import praylib as pr

MAX_TEXT_PARTICLES = 100
FONT_SIZE = 30


@dataclass(eq=False)  # particles compare by identity (list.remove, in)
class TextParticle:
    text: str
    rect: pr.Rectangle                                                # Boundary
    vel: pr.Vector2                                                   # Velocity
    ppos: pr.Vector2 = field(default_factory=lambda: pr.Vector2(0, 0))  # Previous position
    padding: float = 5.0
    border_width: float = 5.0
    friction: float = 0.99
    elasticity: float = 0.9
    color: pr.Color = None
    grabbed: bool = False


def random_color():
    return pr.Color(pr.get_random_value(0, 255), pr.get_random_value(0, 255), pr.get_random_value(0, 255), 255)


def create_text_particle(text, x, y, color):
    tp = TextParticle(text, pr.Rectangle(x, y, 30, 30),
                      pr.Vector2(pr.get_random_value(-200, 200), pr.get_random_value(-200, 200)), color=color)
    tp.rect.width = pr.measure_text(tp.text, FONT_SIZE) + tp.padding * 2
    tp.rect.height = FONT_SIZE + tp.padding * 2
    return tp


def prepare_first_text_particle(text):
    text_particles[:] = [create_text_particle(text, pr.get_screen_width() / 2.0, pr.get_screen_height() / 2.0, pr.RAYWHITE)]


def slice_text_particle(tp, slice_length):
    length = len(tp.text)

    if length > 1 and len(text_particles) + length < MAX_TEXT_PARTICLES:
        for i in range(0, length, slice_length):
            text_particles.append(create_text_particle(tp.text[i:i + slice_length],
                                                       tp.rect.x + i * tp.rect.width / length, tp.rect.y, random_color()))
        text_particles.remove(tp)


def slice_text_particle_by_char(tp, char_to_slice):
    tokens = tp.text.split(char_to_slice)

    if len(tokens) > 1:
        for _ in range(tp.text.count(char_to_slice)):
            text_particles.append(create_text_particle(char_to_slice, tp.rect.x, tp.rect.y, random_color()))
        for i, token in enumerate(tokens):
            text_particles.append(create_text_particle(token, tp.rect.x + i * tp.rect.width / max(len(token), 1),
                                                       tp.rect.y, random_color()))
        text_particles.remove(tp)


def shatter_text_particle(tp):
    slice_text_particle(tp, 1)


def glue_text_particles(grabbed, target):
    tp = create_text_particle(grabbed.text + target.text, grabbed.rect.x, grabbed.rect.y, pr.RAYWHITE)
    tp.grabbed = True
    text_particles.append(tp)
    grabbed.grabbed = False
    text_particles.remove(grabbed)
    text_particles.remove(target)
    return tp


# Python has the TextTo*() helpers built in (str.upper(), ...) or in a line or two
def to_pascal(text):
    return "".join(word.capitalize() for word in text.split("_"))


def to_snake(text):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", text).lower()


def to_camel(text):
    pascal = to_pascal(text)
    return pascal[:1].lower() + pascal[1:]


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - strings management")

text_particles = []
grabbed_text_particle = None
press_offset = pr.Vector2(0, 0)

prepare_first_text_particle("raylib => fun videogames programming!")

pr.set_target_fps(60)


def frame(dt):
    global grabbed_text_particle, press_offset

    delta = pr.get_frame_time()
    mouse_pos = pr.get_mouse_position()

    # Checks if a text particle was grabbed
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        for tp in reversed(text_particles):
            press_offset = pr.Vector2(mouse_pos.x - tp.rect.x, mouse_pos.y - tp.rect.y)
            if pr.check_collision_point_rec(mouse_pos, tp.rect):
                tp.grabbed = True
                grabbed_text_particle = tp
                break

    # Releases any text particle the was grabbed
    if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
        if grabbed_text_particle is not None:
            grabbed_text_particle.grabbed = False
            grabbed_text_particle = None

    # Slice os shatter a text particle
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_RIGHT):
        for tp in reversed(text_particles):
            if pr.check_collision_point_rec(mouse_pos, tp.rect):
                if pr.is_key_down(pr.KEY_LEFT_SHIFT):
                    shatter_text_particle(tp)
                else:
                    slice_text_particle(tp, len(tp.text) // 2)
                break

    # Shake text particles
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_MIDDLE):
        for tp in text_particles:
            if not tp.grabbed:
                tp.vel = pr.Vector2(pr.get_random_value(-2000, 2000), pr.get_random_value(-2000, 2000))

    # Reset using python string methods (TextTo* functions in C)
    if pr.is_key_pressed(pr.KEY_ONE):
        prepare_first_text_particle("raylib => fun videogames programming!")
    if pr.is_key_pressed(pr.KEY_TWO):
        prepare_first_text_particle("raylib => fun videogames programming!".upper())
    if pr.is_key_pressed(pr.KEY_THREE):
        prepare_first_text_particle("raylib => fun videogames programming!".lower())
    if pr.is_key_pressed(pr.KEY_FOUR):
        prepare_first_text_particle(to_pascal("raylib_fun_videogames_programming"))
    if pr.is_key_pressed(pr.KEY_FIVE):
        prepare_first_text_particle(to_snake("RaylibFunVideogamesProgramming"))
    if pr.is_key_pressed(pr.KEY_SIX):
        prepare_first_text_particle(to_camel("raylib_fun_videogames_programming"))

    # Slice by char pressed only when we have one text particle
    char_pressed = pr.get_char_pressed()
    if ord("A") <= char_pressed <= ord("z") and len(text_particles) == 1:
        slice_text_particle_by_char(text_particles[0], chr(char_pressed))

    # Updates each text particle state
    for tp in list(text_particles):
        # The text particle is not grabbed
        if not tp.grabbed:
            # text particle repositioning using the velocity
            tp.rect.x += tp.vel.x * delta
            tp.rect.y += tp.vel.y * delta

            # Does the text particle hit the screen right boundary?
            if tp.rect.x + tp.rect.width >= SCREEN_WIDTH:
                tp.rect.x = SCREEN_WIDTH - tp.rect.width  # Text particle repositioning
                tp.vel.x = -tp.vel.x * tp.elasticity  # Elasticity makes the text particle lose 10% of its velocity on hit
            # Does the text particle hit the screen left boundary?
            elif tp.rect.x <= 0:
                tp.rect.x = 0.0
                tp.vel.x = -tp.vel.x * tp.elasticity

            # The same for y axis
            if tp.rect.y + tp.rect.height >= SCREEN_HEIGHT:
                tp.rect.y = SCREEN_HEIGHT - tp.rect.height
                tp.vel.y = -tp.vel.y * tp.elasticity
            elif tp.rect.y <= 0:
                tp.rect.y = 0.0
                tp.vel.y = -tp.vel.y * tp.elasticity

            # Friction makes the text particle lose 1% of its velocity each frame
            tp.vel.x *= tp.friction
            tp.vel.y *= tp.friction
        elif tp in text_particles:
            # Text particle repositioning using the mouse position
            tp.rect.x = mouse_pos.x - press_offset.x
            tp.rect.y = mouse_pos.y - press_offset.y

            # While the text particle is grabbed, recalculates its velocity
            tp.vel.x = (tp.rect.x - tp.ppos.x) / delta
            tp.vel.y = (tp.rect.y - tp.ppos.y) / delta
            tp.ppos.x = tp.rect.x
            tp.ppos.y = tp.rect.y

            # Glue text particles when dragging and pressing left ctrl
            if pr.is_key_down(pr.KEY_LEFT_CONTROL):
                for other in list(text_particles):
                    if (other is not grabbed_text_particle and grabbed_text_particle.grabbed
                            and other in text_particles
                            and pr.check_collision_recs(grabbed_text_particle.rect, other.rect)):
                        grabbed_text_particle = glue_text_particles(grabbed_text_particle, other)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for tp in text_particles:
        pr.draw_rectangle_rec((tp.rect.x - tp.border_width, tp.rect.y - tp.border_width,
                               tp.rect.width + tp.border_width * 2, tp.rect.height + tp.border_width * 2), pr.BLACK)
        pr.draw_rectangle_rec(tp.rect, tp.color)
        pr.draw_text(tp.text, int(tp.rect.x + tp.padding), int(tp.rect.y + tp.padding), FONT_SIZE, pr.BLACK)

    pr.draw_text("grab a text particle by pressing with the mouse and throw it by releasing", 10, 10, 10, pr.DARKGRAY)
    pr.draw_text("slice a text particle by pressing it with the mouse right button", 10, 30, 10, pr.DARKGRAY)
    pr.draw_text("shatter a text particle keeping left shift pressed and pressing it with the mouse right button",
                 10, 50, 10, pr.DARKGRAY)
    pr.draw_text("glue text particles by grabbing than and keeping left control pressed", 10, 70, 10, pr.DARKGRAY)
    pr.draw_text("1 to 6 to reset", 10, 90, 10, pr.DARKGRAY)
    pr.draw_text("when you have only one text particle, you can slice it by pressing a char", 10, 110, 10, pr.DARKGRAY)
    pr.draw_text(f"TEXT PARTICLE COUNT: {len(text_particles)}", 10, pr.get_screen_height() - 30, 20, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
