"""raylib [audio] example - module playing

Ported from raylib/examples/audio/audio_module_playing.c (original by Ramon Santamaria, zlib license).
"""
from dataclasses import dataclass
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "audio"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
MAX_CIRCLES = 64

COLORS = [pr.ORANGE, pr.RED, pr.GOLD, pr.LIME, pr.BLUE, pr.VIOLET, pr.BROWN, pr.LIGHTGRAY, pr.PINK,
          pr.YELLOW, pr.GREEN, pr.SKYBLUE, pr.PURPLE, pr.BEIGE]


@dataclass
class CircleWave:
    position: pr.Vector2 = None
    radius: float = 0.0
    alpha: float = 0.0
    speed: float = 0.0
    color: pr.Color = None

    def reset(self):
        self.alpha = 0.0
        self.radius = float(pr.get_random_value(10, 40))
        self.position = pr.Vector2(
            pr.get_random_value(int(self.radius), int(SCREEN_WIDTH - self.radius)),
            pr.get_random_value(int(self.radius), int(SCREEN_HEIGHT - self.radius)))
        self.speed = pr.get_random_value(1, 100) / 2000.0
        self.color = COLORS[pr.get_random_value(0, 13)]


pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)  # NOTE: Try to enable MSAA 4X

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [audio] example - module playing")

pr.init_audio_device()  # Initialize audio device

# Creates some circles for visual effect
circles = [CircleWave() for _ in range(MAX_CIRCLES)]
for circle in reversed(circles):
    circle.reset()

music = pr.load_music_stream(str(RESOURCES / "mini1111.xm"))
music.looping = False
pitch = 1.0

pr.play_music_stream(music)

time_played = 0.0
pause = False

pr.set_target_fps(60)  # Set our game to run at 60 frames-per-second


def frame(dt):
    global pitch, time_played, pause

    pr.update_music_stream(music)  # Update music buffer with new stream data

    # Restart music playing (stop and play)
    if pr.is_key_pressed(pr.KEY_SPACE):
        pr.stop_music_stream(music)
        pr.play_music_stream(music)
        pause = False

    # Pause/Resume music playing
    if pr.is_key_pressed(pr.KEY_P):
        pause = not pause
        if pause:
            pr.pause_music_stream(music)
        else:
            pr.resume_music_stream(music)

    if pr.is_key_down(pr.KEY_DOWN):
        pitch -= 0.01
    elif pr.is_key_down(pr.KEY_UP):
        pitch += 0.01

    pr.set_music_pitch(music, pitch)

    # Get time_played scaled to bar dimensions
    time_played = pr.get_music_time_played(music) / pr.get_music_time_length(music) * (SCREEN_WIDTH - 40)

    # Color circles animation
    if not pause:
        for circle in reversed(circles):
            circle.alpha += circle.speed
            circle.radius += circle.speed * 10.0

            if circle.alpha > 1.0:
                circle.speed *= -1

            if circle.alpha <= 0.0:
                circle.reset()

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for circle in reversed(circles):
        pr.draw_circle_v(circle.position, circle.radius, pr.fade(circle.color, circle.alpha))

    # Draw time bar
    pr.draw_rectangle(20, SCREEN_HEIGHT - 20 - 12, SCREEN_WIDTH - 40, 12, pr.LIGHTGRAY)
    pr.draw_rectangle(20, SCREEN_HEIGHT - 20 - 12, int(time_played), 12, pr.MAROON)
    pr.draw_rectangle_lines(20, SCREEN_HEIGHT - 20 - 12, SCREEN_WIDTH - 40, 12, pr.GRAY)

    # Draw help instructions
    pr.draw_rectangle(20, 20, 425, 145, pr.WHITE)
    pr.draw_rectangle_lines(20, 20, 425, 145, pr.GRAY)
    pr.draw_text("PRESS SPACE TO RESTART MUSIC", 40, 40, 20, pr.BLACK)
    pr.draw_text("PRESS P TO PAUSE/RESUME", 40, 70, 20, pr.BLACK)
    pr.draw_text("PRESS UP/DOWN TO CHANGE SPEED", 40, 100, 20, pr.BLACK)
    pr.draw_text(f"SPEED: {pitch:f}", 40, 130, 20, pr.MAROON)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
