"""raylib [shapes] example - logo raylib anim

Ported from raylib/examples/shapes/shapes_logo_raylib_anim.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - logo raylib anim")

logo_x = SCREEN_WIDTH // 2 - 128
logo_y = SCREEN_HEIGHT // 2 - 128


def reset():
    global frames_counter, letters_count, top_side_rec_width, left_side_rec_height
    global bottom_side_rec_width, right_side_rec_height, state, alpha
    frames_counter = 0
    letters_count = 0

    top_side_rec_width = 16
    left_side_rec_height = 16

    bottom_side_rec_width = 16
    right_side_rec_height = 16

    state = 0    # Tracking animation states (State Machine)
    alpha = 1.0  # Useful for fading


reset()
pr.set_target_fps(60)


def frame(dt):
    global frames_counter, letters_count, top_side_rec_width, left_side_rec_height
    global bottom_side_rec_width, right_side_rec_height, state, alpha

    # Update
    if state == 0:  # State 0: Small box blinking
        frames_counter += 1
        if frames_counter == 120:
            state = 1
            frames_counter = 0  # Reset counter... will be used later...
    elif state == 1:  # State 1: Top and left bars growing
        top_side_rec_width += 4
        left_side_rec_height += 4
        if top_side_rec_width == 256:
            state = 2
    elif state == 2:  # State 2: Bottom and right bars growing
        bottom_side_rec_width += 4
        right_side_rec_height += 4
        if bottom_side_rec_width == 256:
            state = 3
    elif state == 3:  # State 3: Letters appearing (one by one)
        frames_counter += 1
        if frames_counter // 12:  # Every 12 frames, one more letter!
            letters_count += 1
            frames_counter = 0

        if letters_count >= 10:  # When all letters have appeared, just fade out everything
            alpha -= 0.02
            if alpha <= 0.0:
                alpha = 0.0
                state = 4
    elif state == 4:  # State 4: Reset and Replay
        if pr.is_key_pressed(pr.KEY_R):
            reset()  # Return to State 0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if state == 0:
        if (frames_counter // 15) % 2:
            pr.draw_rectangle(logo_x, logo_y, 16, 16, pr.BLACK)
    elif state == 1:
        pr.draw_rectangle(logo_x, logo_y, top_side_rec_width, 16, pr.BLACK)
        pr.draw_rectangle(logo_x, logo_y, 16, left_side_rec_height, pr.BLACK)
    elif state == 2:
        pr.draw_rectangle(logo_x, logo_y, top_side_rec_width, 16, pr.BLACK)
        pr.draw_rectangle(logo_x, logo_y, 16, left_side_rec_height, pr.BLACK)

        pr.draw_rectangle(logo_x + 240, logo_y, 16, right_side_rec_height, pr.BLACK)
        pr.draw_rectangle(logo_x, logo_y + 240, bottom_side_rec_width, 16, pr.BLACK)
    elif state == 3:
        black = pr.fade(pr.BLACK, alpha)
        pr.draw_rectangle(logo_x, logo_y, top_side_rec_width, 16, black)
        pr.draw_rectangle(logo_x, logo_y + 16, 16, left_side_rec_height - 32, black)

        pr.draw_rectangle(logo_x + 240, logo_y + 16, 16, right_side_rec_height - 32, black)
        pr.draw_rectangle(logo_x, logo_y + 240, bottom_side_rec_width, 16, black)

        pr.draw_rectangle(pr.get_screen_width() // 2 - 112, pr.get_screen_height() // 2 - 112, 224, 224, pr.fade(pr.RAYWHITE, alpha))

        pr.draw_text("raylib"[:letters_count], pr.get_screen_width() // 2 - 44, pr.get_screen_height() // 2 + 48, 50, black)
    elif state == 4:
        pr.draw_text("[R] REPLAY", 340, 200, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
