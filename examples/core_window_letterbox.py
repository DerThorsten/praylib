"""raylib [core] example - window letterbox

Ported from raylib/examples/core/core_window_letterbox.c (original by Anata, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

# Enable config flags for resizable window and vertical synchro
# (resizable only natively: in the browser the canvas would take over the page)
pr.set_config_flags(pr.FLAG_VSYNC_HINT if pr.is_web() else pr.FLAG_WINDOW_RESIZABLE | pr.FLAG_VSYNC_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - window letterbox")
pr.set_window_min_size(320, 240)

GAME_SCREEN_WIDTH = 640
GAME_SCREEN_HEIGHT = 480

# Render texture initialization, used to hold the rendering result so we can easily resize it
target = pr.load_render_texture(GAME_SCREEN_WIDTH, GAME_SCREEN_HEIGHT)
pr.set_texture_filter(target.texture, pr.TEXTURE_FILTER_BILINEAR)  # Texture scale filter to use


def random_colors():
    return [pr.Color(pr.get_random_value(100, 250), pr.get_random_value(50, 150),
                     pr.get_random_value(10, 100), 255) for _ in range(10)]


colors = random_colors()

pr.set_target_fps(60)


def frame(dt):
    global colors

    # Update
    # Compute required framebuffer scaling
    scale = min(pr.get_screen_width() / GAME_SCREEN_WIDTH, pr.get_screen_height() / GAME_SCREEN_HEIGHT)

    if pr.is_key_pressed(pr.KEY_SPACE):
        # Recalculate random colors for the bars
        colors = random_colors()

    # Update virtual mouse (clamped mouse value behind game screen)
    mouse = pr.get_mouse_position()
    virtual_mouse = pr.Vector2(
        (mouse.x - (pr.get_screen_width() - GAME_SCREEN_WIDTH * scale) * 0.5) / scale,
        (mouse.y - (pr.get_screen_height() - GAME_SCREEN_HEIGHT * scale) * 0.5) / scale,
    )
    virtual_mouse = virtual_mouse.clamp((0, 0), (GAME_SCREEN_WIDTH, GAME_SCREEN_HEIGHT))

    # Apply the same transformation as the virtual mouse to the real mouse (i.e. to work with raygui)
    # pr.set_mouse_offset(-(pr.get_screen_width() - GAME_SCREEN_WIDTH * scale) * 0.5,
    #                     -(pr.get_screen_height() - GAME_SCREEN_HEIGHT * scale) * 0.5)
    # pr.set_mouse_scale(1 / scale, 1 / scale)

    # Draw
    # Draw everything in the render texture, note this will not be rendered on screen, yet
    pr.begin_texture_mode(target)
    pr.clear_background(pr.RAYWHITE)  # Clear render texture background color

    bar_height = GAME_SCREEN_HEIGHT // 10
    for i, color in enumerate(colors):
        pr.draw_rectangle(0, bar_height * i, GAME_SCREEN_WIDTH, bar_height, color)

    pr.draw_text("If executed inside a window,\nyou can resize the window,\nand see the screen scaling!",
                 10, 25, 20, pr.WHITE)
    pr.draw_text(f"Default Mouse: [{int(mouse.x)} , {int(mouse.y)}]", 350, 25, 20, pr.GREEN)
    pr.draw_text(f"Virtual Mouse: [{int(virtual_mouse.x)} , {int(virtual_mouse.y)}]", 350, 55, 20, pr.YELLOW)
    pr.end_texture_mode()

    pr.begin_drawing()
    pr.clear_background(pr.BLACK)  # Clear screen background

    # Draw render texture to screen, properly scaled
    pr.draw_texture_pro(
        target.texture,
        (0.0, 0.0, target.texture.width, -target.texture.height),
        ((pr.get_screen_width() - GAME_SCREEN_WIDTH * scale) * 0.5,
         (pr.get_screen_height() - GAME_SCREEN_HEIGHT * scale) * 0.5,
         GAME_SCREEN_WIDTH * scale, GAME_SCREEN_HEIGHT * scale),
        (0, 0), 0.0, pr.WHITE)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
