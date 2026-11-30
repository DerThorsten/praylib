"""raylib [shapes] example - top down lights

Ported from raylib/examples/shapes/shapes_top_down_lights.c (original by Jeffery Myers (@JeffM2501), zlib license).
"""
import praylib as pr
from praylib import rlgl

# Custom Blend Modes
RLGL_SRC_ALPHA = 0x0302
RLGL_MIN = 0x8007
RLGL_MAX = 0x8008

MAX_BOXES = 20
MAX_SHADOWS = MAX_BOXES * 3  # Each box can cast up to two shadow volumes for the edges it is away from, and one for the box itself
MAX_LIGHTS = 16


class LightInfo:
    def __init__(self):
        self.active = False         # Is this light slot active?
        self.dirty = False          # Does this light need to be updated?
        self.valid = False          # Is this light in a valid position?
        self.position = pr.Vector2(0, 0)
        self.mask = None            # Alpha mask for the light (RenderTexture)
        self.outer_radius = 0.0     # The distance the light touches
        self.bounds = pr.Rectangle(0, 0, 0, 0)  # Cached light bounds to help with culling
        self.shadows = []           # Each shadow is a list of 4 vertices


lights = [LightInfo() for _ in range(MAX_LIGHTS)]


def move_light(slot, x, y):
    """Move a light and mark it as dirty so that we update it's mask next frame"""
    light = lights[slot]
    light.dirty = True
    light.position = pr.Vector2(x, y)
    # update the cached bounds
    light.bounds.x = x - light.outer_radius
    light.bounds.y = y - light.outer_radius


def compute_shadow_volume_for_edge(slot, sp, ep):
    """Takes the edge and projects it back by the light radius and turns it into a quad"""
    light = lights[slot]
    if len(light.shadows) >= MAX_SHADOWS:
        return
    extension = light.outer_radius * 2
    sp_projection = sp + (sp - light.position).normalize() * extension
    ep_projection = ep + (ep - light.position).normalize() * extension
    light.shadows.append([sp, ep, ep_projection, sp_projection])


def draw_light_mask(slot):
    """Draw the light and shadows to the mask for a light"""
    light = lights[slot]
    pr.begin_texture_mode(light.mask)
    pr.clear_background(pr.WHITE)

    # Force the blend mode to only set the alpha of the destination
    rlgl.set_blend_factors(RLGL_SRC_ALPHA, RLGL_SRC_ALPHA, RLGL_MIN)
    rlgl.set_blend_mode(pr.BLEND_CUSTOM)

    # If we are valid, then draw the light radius to the alpha mask
    if light.valid:
        pr.draw_circle_gradient(light.position, light.outer_radius, pr.color_alpha(pr.WHITE, 0), pr.WHITE)

    rlgl.draw_render_batch_active()

    # Cut out the shadows from the light radius by forcing the alpha to maximum
    rlgl.set_blend_mode(pr.BLEND_ALPHA)
    rlgl.set_blend_factors(RLGL_SRC_ALPHA, RLGL_SRC_ALPHA, RLGL_MAX)
    rlgl.set_blend_mode(pr.BLEND_CUSTOM)

    # Draw the shadows to the alpha mask
    for shadow in light.shadows:
        pr.draw_triangle_fan(shadow, pr.WHITE)

    rlgl.draw_render_batch_active()

    # Go back to normal blend mode
    rlgl.set_blend_mode(pr.BLEND_ALPHA)
    pr.end_texture_mode()


def setup_light(slot, x, y, radius):
    light = lights[slot]
    light.active = True
    light.valid = False  # The light must prove it is valid
    light.mask = pr.load_render_texture(pr.get_screen_width(), pr.get_screen_height())
    light.outer_radius = radius
    light.bounds.width = radius * 2
    light.bounds.height = radius * 2
    move_light(slot, x, y)
    # Force the render texture to have something in it
    draw_light_mask(slot)


def update_light(slot, boxes):
    """See if a light needs to update it's mask"""
    light = lights[slot]
    if not light.active or not light.dirty:
        return False

    light.dirty = False
    light.shadows = []
    light.valid = False

    for box in boxes:
        # Are we in a box? if so we are not valid
        if pr.check_collision_point_rec(light.position, box):
            return False

        # If this box is outside our bounds, we can skip it
        if not pr.check_collision_recs(light.bounds, box):
            continue

        # Check the edges that are on the same side we are, and cast shadow volumes out from them
        # Top
        sp = pr.Vector2(box.x, box.y)
        ep = pr.Vector2(box.x + box.width, box.y)
        if light.position.y > ep.y:
            compute_shadow_volume_for_edge(slot, sp, ep)

        # Right
        sp = ep
        ep = pr.Vector2(ep.x, ep.y + box.height)
        if light.position.x < ep.x:
            compute_shadow_volume_for_edge(slot, sp, ep)

        # Bottom
        sp = ep
        ep = pr.Vector2(ep.x - box.width, ep.y)
        if light.position.y < ep.y:
            compute_shadow_volume_for_edge(slot, sp, ep)

        # Left
        sp = ep
        ep = pr.Vector2(ep.x, ep.y - box.height)
        if light.position.x > ep.x:
            compute_shadow_volume_for_edge(slot, sp, ep)

        # The box itself
        light.shadows.append([
            (box.x, box.y),
            (box.x, box.y + box.height),
            (box.x + box.width, box.y + box.height),
            (box.x + box.width, box.y),
        ])

    light.valid = True
    draw_light_mask(slot)
    return True


def setup_boxes():
    boxes = [
        pr.Rectangle(150, 80, 40, 40),
        pr.Rectangle(1200, 700, 40, 40),
        pr.Rectangle(200, 600, 40, 40),
        pr.Rectangle(1000, 50, 40, 40),
        pr.Rectangle(500, 350, 40, 40),
    ]
    for _ in range(5, MAX_BOXES):
        boxes.append(pr.Rectangle(
            pr.get_random_value(0, pr.get_screen_width()),
            pr.get_random_value(0, pr.get_screen_height()),
            pr.get_random_value(10, 100),
            pr.get_random_value(10, 100),
        ))
    return boxes


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - top down lights")

# Initialize our 'world' of boxes
boxes = setup_boxes()

# Create a checkerboard ground texture
img = pr.gen_image_checked(64, 64, 32, 32, pr.DARKBROWN, pr.DARKGRAY)
background_texture = pr.load_texture_from_image(img)
pr.unload_image(img)

# Create a global light mask to hold all the blended lights
light_mask = pr.load_render_texture(pr.get_screen_width(), pr.get_screen_height())

# Setup initial light
setup_light(0, 600, 400, 300)
next_light = 1

show_lines = False

pr.set_target_fps(60)


def frame(dt):
    global next_light, show_lines

    # Update
    # Drag light 0
    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT):
        mx, my = pr.get_mouse_position()
        move_light(0, mx, my)

    # Make a new light
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_RIGHT) and next_light < MAX_LIGHTS:
        mx, my = pr.get_mouse_position()
        setup_light(next_light, mx, my, 200)
        next_light += 1

    # Toggle debug info
    if pr.is_key_pressed(pr.KEY_F1):
        show_lines = not show_lines

    # Update the lights and keep track if any were dirty so we know if we need to update the master light mask
    dirty_lights = False
    for i in range(MAX_LIGHTS):
        if update_light(i, boxes):
            dirty_lights = True

    sw, sh = pr.get_screen_width(), pr.get_screen_height()

    # Update the light mask
    if dirty_lights:
        # Build up the light mask
        pr.begin_texture_mode(light_mask)
        pr.clear_background(pr.BLACK)

        # Force the blend mode to only set the alpha of the destination
        rlgl.set_blend_factors(RLGL_SRC_ALPHA, RLGL_SRC_ALPHA, RLGL_MIN)
        rlgl.set_blend_mode(pr.BLEND_CUSTOM)

        # Merge in all the light masks
        for light in lights:
            if light.active:
                pr.draw_texture_rec(light.mask.texture, (0, 0, sw, -sh), (0, 0), pr.WHITE)

        rlgl.draw_render_batch_active()

        # Go back to normal blend
        rlgl.set_blend_mode(pr.BLEND_ALPHA)
        pr.end_texture_mode()

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.BLACK)

    # Draw the tile background
    pr.draw_texture_rec(background_texture, (0, 0, sw, sh), (0, 0), pr.WHITE)

    # Overlay the shadows from all the lights
    pr.draw_texture_rec(light_mask.texture, (0, 0, sw, -sh), (0, 0),
                        pr.color_alpha(pr.WHITE, 0.75 if show_lines else 1.0))

    # Draw the lights
    for i, light in enumerate(lights):
        if light.active:
            pr.draw_circle(int(light.position.x), int(light.position.y), 10, pr.YELLOW if i == 0 else pr.WHITE)

    if show_lines:
        for shadow in lights[0].shadows:
            pr.draw_triangle_fan(shadow, pr.DARKPURPLE)

        for box in boxes:
            if pr.check_collision_recs(box, lights[0].bounds):
                pr.draw_rectangle_rec(box, pr.PURPLE)
            pr.draw_rectangle_lines(int(box.x), int(box.y), int(box.width), int(box.height), pr.DARKBLUE)

        pr.draw_text("(F1) Hide Shadow Volumes", 10, 50, 10, pr.GREEN)
    else:
        pr.draw_text("(F1) Show Shadow Volumes", 10, 50, 10, pr.GREEN)

    pr.draw_fps(SCREEN_WIDTH - 80, 10)
    pr.draw_text("Drag to move light #1", 10, 10, 10, pr.DARKGREEN)
    pr.draw_text("Right click to add new light", 10, 30, 10, pr.DARKGREEN)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
