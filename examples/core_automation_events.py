"""raylib [core] example - automation events

Ported from raylib/examples/core/core_automation_events.c (original by Ramon Santamaria, zlib license).

Load/Set/ExportAutomationEventList() are not bound (yet), so raylib cannot record into a
list: this port records the events itself (the keys the game uses and the mouse wheel,
as raylib's AutomationEvent with raylib's event type numbers), replays them with
play_automation_event() and reads / writes raylib's text format (.rae / .txt).
"""
from dataclasses import dataclass, field
from pathlib import Path

import praylib as pr

GRAVITY = 400
PLAYER_JUMP_SPD = 350.0
PLAYER_HOR_SPD = 200.0

# raylib's AutomationEventType values (rcore.c) used here
INPUT_KEY_UP = 1
INPUT_KEY_DOWN = 2
INPUT_MOUSE_WHEEL_MOTION = 8
EVENT_TYPE_NAMES = {INPUT_KEY_UP: "INPUT_KEY_UP", INPUT_KEY_DOWN: "INPUT_KEY_DOWN",
                    INPUT_MOUSE_WHEEL_MOTION: "INPUT_MOUSE_WHEEL_MOTION"}
RECORDED_KEYS = [pr.KEY_LEFT, pr.KEY_RIGHT, pr.KEY_SPACE]


@dataclass
class Player:
    position: pr.Vector2 = field(default_factory=lambda: pr.Vector2(400, 280))
    speed: float = 0.0
    can_jump: bool = False


@dataclass
class EnvElement:
    rect: pr.Rectangle
    blocking: bool
    color: pr.Color


def export_automation_event_list(events, file_name):
    """Export events as text (the format of raylib's ExportAutomationEventList())"""
    lines = ["#", "# Automation events exporter v1.0 - raylib automation events list", "#",
             "#    c <events_count>",
             "#    e <frame> <event_type> <param0> <param1> <param2> <param3> // <event_type_name>", "#", "",
             f"c {len(events)}"]
    lines += [f"e {e.frame} {e.type} {' '.join(map(str, e.params))} // Event: {EVENT_TYPE_NAMES.get(e.type, '')}"
              for e in events]
    Path(file_name).write_text("\n".join(lines) + "\n")


def load_automation_event_list(file_name):
    """Load events from a text file (the format of raylib's ExportAutomationEventList())"""
    events = []
    for line in Path(file_name).read_text().splitlines():
        if line.startswith("e "):
            values = [int(v) for v in line.split("//")[0].split()[1:7]]
            events.append(pr.AutomationEvent(frame=values[0], type=values[1], params=values[2:6]))
    return events


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - automation events")

# Define player
player = Player()

# Define environment elements (platforms)
env_elements = [
    EnvElement(pr.Rectangle(0, 0, 1000, 400), False, pr.LIGHTGRAY),
    EnvElement(pr.Rectangle(0, 400, 1000, 200), True, pr.GRAY),
    EnvElement(pr.Rectangle(300, 200, 400, 10), True, pr.GRAY),
    EnvElement(pr.Rectangle(250, 300, 100, 10), True, pr.GRAY),
    EnvElement(pr.Rectangle(650, 300, 100, 10), True, pr.GRAY),
]

# Define camera
camera = pr.Camera2D(target=player.position, offset=(pr.get_render_width() / 2.0, pr.get_render_height() / 2.0),
                     rotation=0.0, zoom=1.0)

# Automation events
events = []  # list of automation events, recorded or loaded
event_recording = False
event_playing = False

frame_counter = 0
play_frame_counter = 0
current_play_frame = 0
record_frame_counter = 0
RECORD_BASE_FRAME = 180  # as SetAutomationEventBaseFrame(180)

pr.set_target_fps(60)


def reset_scene():
    """Reset game state"""
    global player
    player = Player()
    camera.target = player.position
    camera.offset = (pr.get_render_width() / 2.0, pr.get_render_height() / 2.0)
    camera.rotation = 0.0
    camera.zoom = 1.0


def start_playing():
    """Reset scene state to play"""
    global event_playing, play_frame_counter, current_play_frame
    event_playing = True
    play_frame_counter = 0
    current_play_frame = 0
    reset_scene()


def record_events():
    """Record this frame's input events (raylib records them in PollInputEvents())"""
    for key in RECORDED_KEYS:
        if pr.is_key_pressed(key):
            events.append(pr.AutomationEvent(frame=record_frame_counter, type=INPUT_KEY_DOWN, params=[key, 0, 0, 0]))
        if pr.is_key_released(key):
            events.append(pr.AutomationEvent(frame=record_frame_counter, type=INPUT_KEY_UP, params=[key, 0, 0, 0]))
    wheel = pr.get_mouse_wheel_move_v()
    if int(wheel.x) or int(wheel.y):
        events.append(pr.AutomationEvent(frame=record_frame_counter, type=INPUT_MOUSE_WHEEL_MOTION,
                                         params=[int(wheel.x), int(wheel.y), 0, 0]))


def frame(dt):
    global events, event_recording, event_playing, frame_counter
    global play_frame_counter, current_play_frame, record_frame_counter
    # Update
    delta_time = 0.015  # pr.get_frame_time()

    # Dropped files logic
    if pr.is_file_dropped():
        dropped_files = pr.load_dropped_files()

        # Supports loading .rae style files (text)
        if pr.is_file_extension(dropped_files[0], ".txt;.rae"):
            events = load_automation_event_list(dropped_files[0])
            event_recording = False
            start_playing()

    # Update player
    if event_recording:
        record_events()
        record_frame_counter += 1

    if pr.is_key_down(pr.KEY_LEFT):
        player.position.x -= PLAYER_HOR_SPD * delta_time
    if pr.is_key_down(pr.KEY_RIGHT):
        player.position.x += PLAYER_HOR_SPD * delta_time
    if pr.is_key_down(pr.KEY_SPACE) and player.can_jump:
        player.speed = -PLAYER_JUMP_SPD
        player.can_jump = False

    hit_obstacle = False
    for element in env_elements:
        p = player.position
        if (element.blocking and element.rect.x <= p.x <= element.rect.x + element.rect.width
                and p.y <= element.rect.y <= p.y + player.speed * delta_time):
            hit_obstacle = True
            player.speed = 0.0
            p.y = element.rect.y

    if not hit_obstacle:
        player.position.y += player.speed * delta_time
        player.speed += GRAVITY * delta_time
        player.can_jump = False
    else:
        player.can_jump = True

    if pr.is_key_pressed(pr.KEY_R):
        reset_scene()

    # Events playing
    # NOTE: Logic must be before Camera update because it depends on mouse-wheel value,
    # that can be set by the played event... but some other inputs could be affected
    if event_playing:
        # NOTE: Multiple events could be executed in a single frame
        while play_frame_counter == events[current_play_frame].frame:
            pr.play_automation_event(events[current_play_frame])
            current_play_frame += 1

            if current_play_frame == len(events):
                event_playing = False
                current_play_frame = 0
                play_frame_counter = 0
                pr.trace_log(pr.LOG_INFO, "FINISH PLAYING!")
                break

        play_frame_counter += 1

    # Update camera
    camera.target = player.position
    offset_x, offset_y = pr.get_render_width() / 2.0, pr.get_render_height() / 2.0

    # WARNING: On event replay, mouse-wheel internal value is set
    camera.zoom = min(max(camera.zoom + pr.get_mouse_wheel_move() * 0.05, 0.25), 3.0)

    min_x = min(e.rect.x for e in env_elements)
    max_x = max(e.rect.x + e.rect.width for e in env_elements)
    min_y = min(e.rect.y for e in env_elements)
    max_y = max(e.rect.y + e.rect.height for e in env_elements)

    camera.offset = (offset_x, offset_y)
    max_v = pr.get_world_to_screen_2d((max_x, max_y), camera)
    min_v = pr.get_world_to_screen_2d((min_x, min_y), camera)

    if max_v.x < SCREEN_WIDTH:
        offset_x = SCREEN_WIDTH - (max_v.x - SCREEN_WIDTH / 2)
    if max_v.y < SCREEN_HEIGHT:
        offset_y = SCREEN_HEIGHT - (max_v.y - SCREEN_HEIGHT / 2)
    if min_v.x > 0:
        offset_x = SCREEN_WIDTH / 2 - min_v.x
    if min_v.y > 0:
        offset_y = SCREEN_HEIGHT / 2 - min_v.y
    camera.offset = (offset_x, offset_y)

    # Events management
    if pr.is_key_pressed(pr.KEY_S):  # Toggle events recording
        if not event_playing:
            if event_recording:
                event_recording = False
                export_automation_event_list(events, "automation.rae")
                pr.trace_log(pr.LOG_INFO, f"RECORDED FRAMES: {len(events)}")
            else:
                events = []
                record_frame_counter = RECORD_BASE_FRAME
                event_recording = True
    elif pr.is_key_pressed(pr.KEY_A):  # Toggle events playing (WARNING: Starts next frame)
        if not event_recording and events:
            start_playing()

    if event_recording or event_playing:
        frame_counter += 1
    else:
        frame_counter = 0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.LIGHTGRAY)

    pr.begin_mode_2d(camera)
    # Draw environment elements
    for element in env_elements:
        pr.draw_rectangle_rec(element.rect, element.color)
    # Draw player rectangle
    pr.draw_rectangle_rec((player.position.x - 20, player.position.y - 40, 40, 40), pr.RED)
    pr.end_mode_2d()

    # Draw game controls
    pr.draw_rectangle(10, 10, 290, 145, pr.fade(pr.SKYBLUE, 0.5))
    pr.draw_rectangle_lines(10, 10, 290, 145, pr.fade(pr.BLUE, 0.8))

    pr.draw_text("Controls:", 20, 20, 10, pr.BLACK)
    pr.draw_text("- RIGHT | LEFT: Player movement", 30, 40, 10, pr.DARKGRAY)
    pr.draw_text("- SPACE: Player jump", 30, 60, 10, pr.DARKGRAY)
    pr.draw_text("- R: Reset game state", 30, 80, 10, pr.DARKGRAY)

    pr.draw_text("- S: START/STOP RECORDING INPUT EVENTS", 30, 110, 10, pr.BLACK)
    pr.draw_text("- A: REPLAY LAST RECORDED INPUT EVENTS", 30, 130, 10, pr.BLACK)

    # Draw automation events recording indicator
    if event_recording:
        pr.draw_rectangle(10, 160, 290, 30, pr.fade(pr.RED, 0.3))
        pr.draw_rectangle_lines(10, 160, 290, 30, pr.fade(pr.MAROON, 0.8))
        pr.draw_circle(30, 175, 10, pr.MAROON)
        if (frame_counter // 15) % 2 == 1:
            pr.draw_text(f"RECORDING EVENTS... [{len(events)}]", 50, 170, 10, pr.MAROON)
    elif event_playing:
        pr.draw_rectangle(10, 160, 290, 30, pr.fade(pr.LIME, 0.3))
        pr.draw_rectangle_lines(10, 160, 290, 30, pr.fade(pr.DARKGREEN, 0.8))
        pr.draw_triangle((20, 155 + 10), (20, 155 + 30), (40, 155 + 20), pr.DARKGREEN)
        if (frame_counter // 15) % 2 == 1:
            pr.draw_text(f"PLAYING RECORDED EVENTS... [{current_play_frame}]", 50, 170, 10, pr.DARKGREEN)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
