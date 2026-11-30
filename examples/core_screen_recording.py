"""raylib [core] example - screen recording

Ported from raylib/examples/core/core_screen_recording.c (original by Ramon Santamaria, zlib license).

The C example records an animated GIF with the msf_gif library, which praylib does not
have: here the recorded frames are saved as a PNG sequence
(screenrecording/frame_0000.png, ...) next to the application.
"""
import math
from pathlib import Path

import praylib as pr

GIF_RECORD_FRAMERATE = 5  # Record framerate, we get a frame every N frames
MAX_SINEWAVE_POINTS = 256

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - screen recording")

recording = False  # Recording state
record_frame_counter = 0  # Frames counter (between recorded frames)
recorded_frames = 0  # Number of recorded frames
record_dir = Path(pr.get_application_directory()) / "screenrecording"

circle_position = pr.Vector2(0.0, SCREEN_HEIGHT / 2.0)
time_counter = 0.0

# Get sine wave points for line drawing
sine_points = [pr.Vector2(i * pr.get_screen_width() / 180.0,
                          SCREEN_HEIGHT / 2.0 + 150 * math.sin((2 * math.pi / 1.5) * (1.0 / 60.0) * i))  # for 60 fps
               for i in range(MAX_SINEWAVE_POINTS)]

pr.set_target_fps(60)


def frame(dt):
    global recording, record_frame_counter, recorded_frames, time_counter
    # Update
    # Update circle sinusoidal movement
    time_counter += pr.get_frame_time()
    circle_position.x += pr.get_screen_width() / 180.0
    circle_position.y = SCREEN_HEIGHT / 2.0 + 150 * math.sin((2 * math.pi / 1.5) * time_counter)
    if circle_position.x > SCREEN_WIDTH:
        circle_position.x = 0.0
        circle_position.y = SCREEN_HEIGHT / 2.0
        time_counter = 0.0

    # Start-Stop recording on CTRL+R
    if pr.is_key_down(pr.KEY_LEFT_CONTROL) and pr.is_key_pressed(pr.KEY_R):
        if recording:
            # Stop current recording
            recording = False
            pr.trace_log(pr.LOG_INFO, f"Finish recording: {recorded_frames} frames in {record_dir}")
        else:
            # Start a new recording
            recording = True
            record_frame_counter = 0
            recorded_frames = 0
            record_dir.mkdir(parents=True, exist_ok=True)
            pr.trace_log(pr.LOG_INFO, "Start recording")

    if recording:
        record_frame_counter += 1

        # NOTE: We record one frame depending on the desired framerate
        if record_frame_counter > GIF_RECORD_FRAMERATE:
            # Get image data for the current frame (from backbuffer)
            # WARNING: This process is quite slow, it can generate stuttering
            im_screen = pr.load_image_from_screen()
            pr.export_image(im_screen, str(record_dir / f"frame_{recorded_frames:04d}.png"))
            recorded_frames += 1
            record_frame_counter = 0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for p, q in zip(sine_points, sine_points[1:]):
        pr.draw_line_v(p, q, pr.MAROON)
        pr.draw_circle_v(p, 3, pr.MAROON)

    pr.draw_circle_v(circle_position, 30, pr.RED)

    pr.draw_fps(10, 10)

    # Draw record indicator
    # WARNING: If drawn here, it will appear in the recorded image,
    # use a render texture instead for the recording and load_image_from_texture(rt.texture)
    # if recording and int(pr.get_time() / 0.5) % 2 == 1:
    #     pr.draw_circle(30, pr.get_screen_height() - 20, 10, pr.MAROON)
    #     pr.draw_text("RECORDING", 50, pr.get_screen_height() - 25, 10, pr.RED)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
