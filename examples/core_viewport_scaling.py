"""raylib [core] example - viewport scaling

Ported from raylib/examples/core/core_viewport_scaling.c (original by Agnis Aldins, zlib license).
"""
import praylib as pr

# Preset resolutions that could be created by subdividing screen resolution
RESOLUTION_LIST = [
    (64, 64),
    (256, 240),
    (320, 180),
    # 4K doesn't work with integer scaling but included for example purposes with non-integer scaling
    (3840, 2160),
]


# Each viewport type: (source rectangle, destination rectangle) for the screen and game sizes
def keep_aspect_centered_integer(screen_width, screen_height, game_width, game_height):
    source = pr.Rectangle(0.0, game_height, game_width, -game_height)
    resize_ratio = float(min(screen_width // game_width, screen_height // game_height))
    dest = pr.Rectangle(int((screen_width - game_width * resize_ratio) * 0.5),
                        int((screen_height - game_height * resize_ratio) * 0.5),
                        int(game_width * resize_ratio), int(game_height * resize_ratio))
    return source, dest


def keep_height_centered_integer(screen_width, screen_height, game_width, game_height):
    resize_ratio = screen_height / game_height
    source = pr.Rectangle(0.0, 0.0, int(screen_width / resize_ratio), -game_height)
    dest = pr.Rectangle(int((screen_width - source.width * resize_ratio) * 0.5),
                        int((screen_height - game_height * resize_ratio) * 0.5),
                        int(source.width * resize_ratio), int(game_height * resize_ratio))
    return source, dest


def keep_width_centered_integer(screen_width, screen_height, game_width, game_height):
    resize_ratio = screen_width / game_width
    source = pr.Rectangle(0.0, 0.0, game_width, int(screen_height / resize_ratio))
    dest = pr.Rectangle(int((screen_width - game_width * resize_ratio) * 0.5),
                        int((screen_height - source.height * resize_ratio) * 0.5),
                        int(game_width * resize_ratio), int(source.height * resize_ratio))
    source.height *= -1.0
    return source, dest


def keep_aspect_centered(screen_width, screen_height, game_width, game_height):
    source = pr.Rectangle(0.0, game_height, game_width, -game_height)
    resize_ratio = min(screen_width / game_width, screen_height / game_height)
    dest = pr.Rectangle(int((screen_width - game_width * resize_ratio) * 0.5),
                        int((screen_height - game_height * resize_ratio) * 0.5),
                        int(game_width * resize_ratio), int(game_height * resize_ratio))
    return source, dest


def keep_height_centered(screen_width, screen_height, game_width, game_height):
    resize_ratio = screen_height / game_height
    source = pr.Rectangle(0.0, 0.0, int(screen_width / resize_ratio), -game_height)
    dest = pr.Rectangle(int((screen_width - source.width * resize_ratio) * 0.5),
                        int((screen_height - game_height * resize_ratio) * 0.5),
                        int(source.width * resize_ratio), int(game_height * resize_ratio))
    return source, dest


def keep_width_centered(screen_width, screen_height, game_width, game_height):
    resize_ratio = screen_width / game_width
    source = pr.Rectangle(0.0, 0.0, game_width, int(screen_height / resize_ratio))
    dest = pr.Rectangle(int((screen_width - game_width * resize_ratio) * 0.5),
                        int((screen_height - source.height * resize_ratio) * 0.5),
                        int(game_width * resize_ratio), int(source.height * resize_ratio))
    source.height *= -1.0
    return source, dest


# Viewport types: only upscale (useful for pixel art), then can also downscale
VIEWPORT_TYPES = {
    "KEEP_ASPECT_INTEGER": keep_aspect_centered_integer,
    "KEEP_HEIGHT_INTEGER": keep_height_centered_integer,
    "KEEP_WIDTH_INTEGER": keep_width_centered_integer,
    "KEEP_ASPECT": keep_aspect_centered,
    "KEEP_HEIGHT": keep_height_centered,
    "KEEP_WIDTH": keep_width_centered,
}
VIEWPORT_TYPE_NAMES = list(VIEWPORT_TYPES)


def resize_render_size():
    global screen_width, screen_height, source_rect, dest_rect, target
    screen_width, screen_height = pr.get_screen_width(), pr.get_screen_height()
    source_rect, dest_rect = VIEWPORT_TYPES[VIEWPORT_TYPE_NAMES[viewport_type]](
        screen_width, screen_height, game_width, game_height)
    if target is not None:
        pr.unload_render_texture(target)
    target = pr.load_render_texture(int(source_rect.width), -int(source_rect.height))


def screen_to_render_texture_position(point, texture_rect, scaled_rect):
    """Example how to calculate position on RenderTexture"""
    relative_position = (point.x - scaled_rect.x, point.y - scaled_rect.y)
    ratio = (texture_rect.width / scaled_rect.width, -texture_rect.height / scaled_rect.height)
    return pr.Vector2(relative_position[0] * ratio[0], relative_position[1] * ratio[0])


screen_width, screen_height = 800, 450
if not pr.is_web():
    pr.set_config_flags(pr.FLAG_WINDOW_RESIZABLE)
pr.init_window(screen_width, screen_height, "raylib [core] example - viewport scaling")

resolution_index = 0
game_width, game_height = 64, 64

target = None
source_rect = pr.Rectangle()
dest_rect = pr.Rectangle()

viewport_type = 0  # KEEP_ASPECT_INTEGER
resize_render_size()

# Button rectangles
decrease_resolution_button = pr.Rectangle(200, 30, 10, 10)
increase_resolution_button = pr.Rectangle(215, 30, 10, 10)
decrease_type_button = pr.Rectangle(200, 45, 10, 10)
increase_type_button = pr.Rectangle(215, 45, 10, 10)

pr.set_target_fps(60)


def frame(dt):
    global resolution_index, game_width, game_height, viewport_type
    # Update
    if pr.is_window_resized():
        resize_render_size()

    mouse_position = pr.get_mouse_position()
    mouse_pressed = pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT)

    # Check buttons and rescale
    resolution_step = type_step = 0
    if mouse_pressed:
        if pr.check_collision_point_rec(mouse_position, decrease_resolution_button):
            resolution_step = -1
        if pr.check_collision_point_rec(mouse_position, increase_resolution_button):
            resolution_step = 1
        if pr.check_collision_point_rec(mouse_position, decrease_type_button):
            type_step = -1
        if pr.check_collision_point_rec(mouse_position, increase_type_button):
            type_step = 1
    if resolution_step:
        resolution_index = (resolution_index + resolution_step) % len(RESOLUTION_LIST)
        game_width, game_height = RESOLUTION_LIST[resolution_index]
        resize_render_size()
    if type_step:
        viewport_type = (viewport_type + type_step) % len(VIEWPORT_TYPE_NAMES)
        resize_render_size()

    texture_mouse_position = screen_to_render_texture_position(mouse_position, source_rect, dest_rect)

    # Draw
    # Draw our scene to the render texture
    pr.begin_texture_mode(target)
    pr.clear_background(pr.WHITE)
    pr.draw_circle_v(texture_mouse_position, 20.0, pr.LIME)
    pr.end_texture_mode()

    # Draw render texture to main framebuffer
    pr.begin_drawing()
    pr.clear_background(pr.BLACK)

    # Draw our render texture with rotation applied
    pr.draw_texture_pro(target.texture, source_rect, dest_rect, (0.0, 0.0), 0.0, pr.WHITE)

    # Draw Native resolution (GUI or anything)
    # Draw info box
    info_rect = pr.Rectangle(5, 5, 330, 105)
    pr.draw_rectangle_rec(info_rect, pr.fade(pr.LIGHTGRAY, 0.7))
    pr.draw_rectangle_lines_ex(info_rect, 1, pr.BLUE)

    pr.draw_text(f"Window Resolution: {screen_width} x {screen_height}", 15, 15, 10, pr.BLACK)
    pr.draw_text(f"Game Resolution: {game_width} x {game_height}", 15, 30, 10, pr.BLACK)

    pr.draw_text(f"Type: {VIEWPORT_TYPE_NAMES[viewport_type]}", 15, 45, 10, pr.BLACK)
    scale_ratio = (dest_rect.width / source_rect.width, -dest_rect.height / source_rect.height)
    if scale_ratio[0] < 0.001 or scale_ratio[1] < 0.001:
        pr.draw_text("Scale ratio: INVALID", 15, 60, 10, pr.BLACK)
    else:
        pr.draw_text(f"Scale ratio: {scale_ratio[0]:.2f} x {scale_ratio[1]:.2f}", 15, 60, 10, pr.BLACK)

    pr.draw_text(f"Source size: {source_rect.width:.2f} x {-source_rect.height:.2f}", 15, 75, 10, pr.BLACK)
    pr.draw_text(f"Destination size: {dest_rect.width:.2f} x {dest_rect.height:.2f}", 15, 90, 10, pr.BLACK)

    # Draw buttons
    pr.draw_rectangle_rec(decrease_type_button, pr.SKYBLUE)
    pr.draw_rectangle_rec(increase_type_button, pr.SKYBLUE)
    pr.draw_rectangle_rec(decrease_resolution_button, pr.SKYBLUE)
    pr.draw_rectangle_rec(increase_resolution_button, pr.SKYBLUE)
    pr.draw_text("<", int(decrease_type_button.x) + 3, int(decrease_type_button.y) + 1, 10, pr.BLACK)
    pr.draw_text(">", int(increase_type_button.x) + 3, int(increase_type_button.y) + 1, 10, pr.BLACK)
    pr.draw_text("<", int(decrease_resolution_button.x) + 3, int(decrease_resolution_button.y) + 1, 10, pr.BLACK)
    pr.draw_text(">", int(increase_resolution_button.x) + 3, int(increase_resolution_button.y) + 1, 10, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
