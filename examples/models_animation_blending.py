"""raylib [models] example - animation blending

Ported from raylib/examples/models/models_animation_blending.c
(original by Kirandeep and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import gui

RESOURCES = Path(__file__).parent / "resources" / "models"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - animation blending")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(6.0, 6.0, 6.0),     # Camera position
    target=(0.0, 2.0, 0.0),       # Camera looking at point
    up=(0.0, 1.0, 0.0),           # Camera up vector (rotation towards target)
    fovy=45.0,                    # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

# Load model
model = pr.load_model(str(RESOURCES / "models/gltf/robot.glb"))  # Load character model
position = (0.0, 0.0, 0.0)  # Set model world position

# Load skinning shader
# NOTE: It must be a valid shader, following raylib attribs/uniform conventions for GPU skinning
skinning_shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/skinning.vs"),
                                 str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/skinning.fs"))

# Skinning shader could be required to be assigned to all materials shaders, just to make
# sure required uniforms are being updated for the mesh using that material (and shader)
for material in model.materials:
    material.shader = skinning_shader

# Load model animations
anims = pr.load_model_animations(str(RESOURCES / "models/gltf/robot.glb"))

# Animation playing variables
# NOTE: Two animations are played with a smooth transition between them
current_anim_playing = 0   # Current animation playing (0 o 1)
next_anim_to_play = 1      # Next animation to play (to transition)
anim_transition = False    # Flag to register anim transition state

anim_index0 = 10           # Current animation playing (walking)
anim_current_frame0 = 0.0  # Current animation frame (supporting interpolated frames)
anim_frame_speed0 = 0.5    # Current animation play speed
anim_index1 = 6            # Next animation to play (running)
anim_current_frame1 = 0.0  # Next animation frame (supporting interpolated frames)
anim_frame_speed1 = 0.5    # Next animation play speed

anim_blend_factor = 0.0    # Blend factor from anim0[frame0] --> anim1[frame1], [0.0..1.0]
                           # NOTE: 0.0 results in full anim0[] and 1.0 in full anim1[]

anim_blend_time = 2.0          # Time to blend from one playing animation to another (in seconds)
anim_blend_time_counter = 0.0  # Time counter (delta time)

anim_pause = False         # Pause animation

# UI required variables
anim_names = ";".join(anim.name for anim in anims)  # Animation names for dropdown box

dropdown_edit_mode0 = False
dropdown_edit_mode1 = False
anim_blend_progress = 0.0

pr.set_target_fps(60)


def update_animation():
    global current_anim_playing, next_anim_to_play, anim_transition
    global anim_current_frame0, anim_current_frame1, anim_blend_factor, anim_blend_time_counter, anim_blend_progress

    # Start transition from anim0[] to anim1[]
    if pr.is_key_pressed(pr.KEY_SPACE) and not anim_transition:
        if current_anim_playing == 0:
            # Transition anim0 --> anim1
            next_anim_to_play = 1
            anim_current_frame1 = 0.0
        else:
            # Transition anim1 --> anim0
            next_anim_to_play = 0
            anim_current_frame0 = 0.0

        # Set animation transition
        anim_transition = True
        anim_blend_time_counter = 0.0
        anim_blend_factor = 0.0

    if anim_transition:
        # Playing anim0 and anim1 at the same time
        anim_current_frame0 += anim_frame_speed0
        if anim_current_frame0 >= anims[anim_index0].keyframe_count:
            anim_current_frame0 = 0.0
        anim_current_frame1 += anim_frame_speed1
        if anim_current_frame1 >= anims[anim_index1].keyframe_count:
            anim_current_frame1 = 0.0

        # Increment blend factor over time to transition from anim0 --> anim1 over time
        # NOTE: Time blending could be other than linear, using some easing
        anim_blend_factor = anim_blend_time_counter / anim_blend_time
        anim_blend_time_counter += pr.get_frame_time()
        anim_blend_progress = anim_blend_factor

        # Update model with animations blending
        if next_anim_to_play == 1:
            # Blend anim0 --> anim1
            pr.update_model_animation_ex(model, anims[anim_index0], anim_current_frame0,
                                         anims[anim_index1], anim_current_frame1, anim_blend_factor)
        else:
            # Blend anim1 --> anim0
            pr.update_model_animation_ex(model, anims[anim_index1], anim_current_frame1,
                                         anims[anim_index0], anim_current_frame0, anim_blend_factor)

        # Check if transition completed
        if anim_blend_factor > 1.0:
            # Reset frame states
            if current_anim_playing == 0:
                anim_current_frame0 = 0.0
            elif current_anim_playing == 1:
                anim_current_frame1 = 0.0
            current_anim_playing = next_anim_to_play  # Update current animation playing

            anim_blend_factor = 0.0  # Reset blend factor
            anim_transition = False  # Exit transition mode
            anim_blend_time_counter = 0.0
    elif current_anim_playing == 0:
        # Playing anim0 at defined speed
        anim_current_frame0 += anim_frame_speed0
        if anim_current_frame0 >= anims[anim_index0].keyframe_count:
            anim_current_frame0 = 0.0
        pr.update_model_animation(model, anims[anim_index0], anim_current_frame0)
    elif current_anim_playing == 1:
        # Playing anim1 at defined speed
        anim_current_frame1 += anim_frame_speed1
        if anim_current_frame1 >= anims[anim_index1].keyframe_count:
            anim_current_frame1 = 0.0
        pr.update_model_animation(model, anims[anim_index1], anim_current_frame1)


def draw_timeline(y, label, frame_progress, anim):
    """Draw playing timeline with keyframes for an animation"""
    width = pr.get_screen_width()
    gui.progress_bar((60, y, width - 180.0, 20), label, f"FRAME: {frame_progress:.2f} / {anim.keyframe_count}",
                     frame_progress, 0.0, float(anim.keyframe_count))
    for i in range(anim.keyframe_count):
        pr.draw_rectangle(60 + int((width - 180) / anim.keyframe_count * i), int(y), 1, 20, pr.BLUE)


def frame(dt):
    global anim_pause, anim_frame_speed0, anim_frame_speed1, anim_index0, anim_index1
    global dropdown_edit_mode0, dropdown_edit_mode1

    # Update
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    if pr.is_key_pressed(pr.KEY_P):
        anim_pause = not anim_pause

    if not anim_pause and len(anims) > 0:  # Animations could fail to load
        update_animation()

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model(model, position, 1.0, pr.WHITE)  # Draw animated model
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    if anim_transition:
        pr.draw_text("ANIM TRANSITION BLENDING!", 170, 50, 30, pr.BLUE)

    # Draw UI elements
    width, height = pr.get_screen_width(), pr.get_screen_height()
    if dropdown_edit_mode0:
        gui.disable()
    _, anim_frame_speed0 = gui.slider((10, 38, 160, 12), None, f"x{anim_frame_speed0:.1f}", anim_frame_speed0, 0.1, 2.0)
    gui.enable()
    if dropdown_edit_mode1:
        gui.disable()
    _, anim_frame_speed1 = gui.slider((width - 170.0, 38, 160, 12), f"{anim_frame_speed1:.1f}x", None,
                                      anim_frame_speed1, 0.1, 2.0)
    gui.enable()

    # Draw animation selectors for blending transition
    # NOTE: Transition does not start until requested
    gui.set_style(gui.DROPDOWNBOX, gui.DROPDOWN_ITEMS_SPACING, 1)
    result, anim_index0 = gui.dropdown_box((10, 10, 160, 24), anim_names, anim_index0, dropdown_edit_mode0)
    if result:
        dropdown_edit_mode0 = not dropdown_edit_mode0

    # Blending process progress bar
    gui.set_style(gui.PROGRESSBAR, gui.PROGRESS_SIDE, 0 if next_anim_to_play == 1 else 1)  # Left-->Right / Right-->Left
    gui.progress_bar((180, 14, 440, 16), None, None, anim_blend_progress, 0.0, 1.0)
    gui.set_style(gui.PROGRESSBAR, gui.PROGRESS_SIDE, 0)  # Reset to Left-->Right

    result, anim_index1 = gui.dropdown_box((width - 170.0, 10, 160, 24), anim_names, anim_index1, dropdown_edit_mode1)
    if result:
        dropdown_edit_mode1 = not dropdown_edit_mode1

    gui.set_style(gui.LABEL, gui.TEXT_ALIGNMENT, gui.TEXT_ALIGN_CENTER)
    gui.set_style(gui.DEFAULT, gui.TEXT_SIZE, gui.get_font().base_size * 2)
    gui.label((0, height - 100.0, width, 40), "PRESS SPACE to START BLENDING")
    gui.set_style(gui.DEFAULT, gui.TEXT_SIZE, gui.get_font().base_size)
    gui.set_style(gui.LABEL, gui.TEXT_ALIGNMENT, gui.TEXT_ALIGN_LEFT)

    if len(anims) > 0:
        # (the progress bars show the current frame of each animation)
        draw_timeline(height - 60.0, "ANIM 0", anim_current_frame0, anims[anim_index0])
        draw_timeline(height - 30.0, "ANIM 1", anim_current_frame1, anims[anim_index1])

    pr.end_drawing()


pr.set_main_loop_callback(frame)
