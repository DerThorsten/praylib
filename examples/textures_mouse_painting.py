"""raylib [textures] example - mouse painting

Ported from raylib/examples/textures/textures_mouse_painting.c
(original by Chris Dill and Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - mouse painting")

# Colors to choose from
colors = [
    pr.RAYWHITE, pr.YELLOW, pr.GOLD, pr.ORANGE, pr.PINK, pr.RED, pr.MAROON, pr.GREEN, pr.LIME, pr.DARKGREEN,
    pr.SKYBLUE, pr.BLUE, pr.DARKBLUE, pr.PURPLE, pr.VIOLET, pr.DARKPURPLE, pr.BEIGE, pr.BROWN, pr.DARKBROWN,
    pr.LIGHTGRAY, pr.GRAY, pr.DARKGRAY, pr.BLACK,
]

# Define colors_recs data (for every rectangle)
colors_recs = [pr.Rectangle(10 + 30.0 * i + 2 * i, 10, 30, 30) for i in range(len(colors))]

color_selected = 0
color_selected_prev = color_selected
color_mouse_hover = 0
brush_size = 20.0
mouse_was_pressed = False

btn_save_rec = pr.Rectangle(750, 10, 40, 30)
show_save_message = False
save_message_counter = 0

# Create a RenderTexture2D to use as a canvas
target = pr.load_render_texture(SCREEN_WIDTH, SCREEN_HEIGHT)

# Clear render texture before entering the game loop
pr.begin_texture_mode(target)
pr.clear_background(colors[0])
pr.end_texture_mode()

pr.set_target_fps(120)  # Set our game to run at 120 frames-per-second


def frame(dt):
    global color_selected, color_selected_prev, color_mouse_hover, brush_size
    global mouse_was_pressed, show_save_message, save_message_counter

    # Update
    mouse_pos = pr.get_mouse_position()

    # Move between colors with keys
    if pr.is_key_pressed(pr.KEY_RIGHT):
        color_selected += 1
    elif pr.is_key_pressed(pr.KEY_LEFT):
        color_selected -= 1
    color_selected = min(max(color_selected, 0), len(colors) - 1)

    # Choose color with mouse
    color_mouse_hover = next(
        (i for i, rec in enumerate(colors_recs) if pr.check_collision_point_rec(mouse_pos, rec)), -1)

    if color_mouse_hover >= 0 and pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        color_selected = color_mouse_hover
        color_selected_prev = color_selected

    # Change brush size
    brush_size += pr.get_mouse_wheel_move() * 5
    brush_size = min(max(brush_size, 2), 50)

    if pr.is_key_pressed(pr.KEY_C):
        # Clear render texture to clear color
        pr.begin_texture_mode(target)
        pr.clear_background(colors[0])
        pr.end_texture_mode()

    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT) or pr.is_gesture_detected(pr.GESTURE_DRAG):
        # Paint circle into render texture
        # NOTE: To avoid discontinuous circles, we could store
        # previous-next mouse points and just draw a line using brush size
        pr.begin_texture_mode(target)
        if mouse_pos.y > 50:
            pr.draw_circle(int(mouse_pos.x), int(mouse_pos.y), brush_size, colors[color_selected])
        pr.end_texture_mode()

    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT):
        if not mouse_was_pressed:
            color_selected_prev = color_selected
            color_selected = 0
        mouse_was_pressed = True

        # Erase circle from render texture
        pr.begin_texture_mode(target)
        if mouse_pos.y > 50:
            pr.draw_circle(int(mouse_pos.x), int(mouse_pos.y), brush_size, colors[0])
        pr.end_texture_mode()
    elif pr.is_mouse_button_released(pr.MOUSE_BUTTON_RIGHT) and mouse_was_pressed:
        color_selected = color_selected_prev
        mouse_was_pressed = False

    # Check mouse hover save button
    btn_save_mouse_hover = pr.check_collision_point_rec(mouse_pos, btn_save_rec)

    # Image saving logic
    # NOTE: Saving painted texture to a default named image
    if (btn_save_mouse_hover and pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT)) or pr.is_key_pressed(pr.KEY_S):
        image = pr.load_image_from_texture(target.texture)
        pr.image_flip_vertical(image)
        pr.export_image(image, "my_amazing_texture_painting.png")
        pr.unload_image(image)
        show_save_message = True

    if show_save_message:
        # On saving, show a full screen message for 2 seconds
        save_message_counter += 1
        if save_message_counter > 240:
            show_save_message = False
            save_message_counter = 0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # NOTE: Render texture must be y-flipped due to default OpenGL coordinates (left-bottom)
    tex = target.texture
    pr.draw_texture_rec(tex, (0, 0, tex.width, -tex.height), (0, 0), pr.WHITE)

    # Draw drawing circle for reference
    if mouse_pos.y > 50:
        if pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT):
            pr.draw_circle_lines(int(mouse_pos.x), int(mouse_pos.y), brush_size, pr.GRAY)
        else:
            pr.draw_circle(pr.get_mouse_x(), pr.get_mouse_y(), brush_size, colors[color_selected])

    # Draw top panel
    pr.draw_rectangle(0, 0, pr.get_screen_width(), 50, pr.RAYWHITE)
    pr.draw_line(0, 50, pr.get_screen_width(), 50, pr.LIGHTGRAY)

    # Draw color selection rectangles
    for rec, color in zip(colors_recs, colors):
        pr.draw_rectangle_rec(rec, color)
    pr.draw_rectangle_lines(10, 10, 30, 30, pr.LIGHTGRAY)

    if color_mouse_hover >= 0:
        pr.draw_rectangle_rec(colors_recs[color_mouse_hover], pr.fade(pr.WHITE, 0.6))

    sel = colors_recs[color_selected]
    pr.draw_rectangle_lines_ex((sel.x - 2, sel.y - 2, sel.width + 4, sel.height + 4), 2, pr.BLACK)

    # Draw save image button
    pr.draw_rectangle_lines_ex(btn_save_rec, 2, pr.RED if btn_save_mouse_hover else pr.BLACK)
    pr.draw_text("SAVE!", 755, 20, 10, pr.RED if btn_save_mouse_hover else pr.BLACK)

    # Draw save image message
    if show_save_message:
        pr.draw_rectangle(0, 0, pr.get_screen_width(), pr.get_screen_height(), pr.fade(pr.RAYWHITE, 0.8))
        pr.draw_rectangle(0, 150, pr.get_screen_width(), 80, pr.BLACK)
        pr.draw_text("IMAGE SAVED!", 150, 180, 20, pr.RAYWHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
