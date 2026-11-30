"""raylib [core] example - vr simulator

Ported from raylib/examples/core/core_vr_simulator.c (original by Ramon Santamaria, zlib license).

LoadVrStereoConfig() is not bound (yet): load_vr_stereo_config() below computes the
VrStereoConfig in python, as raylib's rcore.c does.
"""
import math
from pathlib import Path

import praylib as pr
from praylib import raymath, rlgl

RESOURCES = Path(__file__).parent / "resources" / "core"
GLSL_VERSION = "300es" if pr.is_web() else "330"

# VR device parameters definition: Oculus Rift CV1 parameters for simulator
H_RESOLUTION = 2160  # Horizontal resolution in pixels
V_RESOLUTION = 1200  # Vertical resolution in pixels
H_SCREEN_SIZE = 0.133793  # Horizontal size in meters
V_SCREEN_SIZE = 0.0669  # Vertical size in meters
EYE_TO_SCREEN_DISTANCE = 0.041  # Distance between eye and display in meters
LENS_SEPARATION_DISTANCE = 0.07  # Lens separation distance in meters
INTERPUPILLARY_DISTANCE = 0.07  # IPD (distance between pupils) in meters
# NOTE: CV1 uses fresnel-hybrid-asymmetric lenses with specific compute shaders
# Following parameters are just an approximation to CV1 distortion stereo rendering
LENS_DISTORTION_VALUES = (1.0, 0.22, 0.24, 0.0)  # Lens distortion constant parameters
CHROMA_AB_CORRECTION = (0.996, -0.004, 1.014, 0.0)  # Chromatic aberration correction parameters


def load_vr_stereo_config():
    """VR stereo config for the VR device parameters (raylib's LoadVrStereoConfig())"""
    config = pr.VrStereoConfig()

    # Compute aspect ratio
    aspect = H_RESOLUTION * 0.5 / V_RESOLUTION

    # Compute lens parameters
    lens_shift = (H_SCREEN_SIZE * 0.25 - LENS_SEPARATION_DISTANCE * 0.5) / H_SCREEN_SIZE
    config.left_lens_center = (0.25 + lens_shift, 0.5)
    config.right_lens_center = (0.75 - lens_shift, 0.5)
    config.left_screen_center = (0.25, 0.5)
    config.right_screen_center = (0.75, 0.5)

    # Compute distortion scale parameters
    # NOTE: To get lens max radius, lensShift must be normalized to [-1..1]
    lens_radius_sq = (-1.0 - 4.0 * lens_shift) ** 2
    k = LENS_DISTORTION_VALUES
    distortion_scale = k[0] + k[1] * lens_radius_sq + k[2] * lens_radius_sq ** 2 + k[3] * lens_radius_sq ** 3

    norm_screen_width, norm_screen_height = 0.5, 1.0
    config.scale_in = (2.0 / norm_screen_width, 2.0 / norm_screen_height / aspect)
    config.scale = (norm_screen_width * 0.5 / distortion_scale, norm_screen_height * 0.5 * aspect / distortion_scale)

    # Fovy is normally computed with: 2*atan2f(device.vScreenSize, 2*device.eyeToScreenDistance)
    # ...but with lens distortion it is increased (see Oculus SDK Documentation)
    fovy = 2.0 * math.atan2(V_SCREEN_SIZE * 0.5 * distortion_scale, EYE_TO_SCREEN_DISTANCE)

    # Compute camera projection matrices
    proj_offset = 4.0 * lens_shift  # Scaled to projection space coordinates [-1..1]
    proj = raymath.matrix_perspective(fovy, aspect, rlgl.get_cull_distance_near(), rlgl.get_cull_distance_far())
    config.projection = [raymath.matrix_multiply(proj, raymath.matrix_translate(proj_offset, 0.0, 0.0)),
                         raymath.matrix_multiply(proj, raymath.matrix_translate(-proj_offset, 0.0, 0.0))]

    # Compute camera transformation matrices
    config.view_offset = [raymath.matrix_translate(INTERPUPILLARY_DISTANCE * 0.5, 0.075, 0.045),
                          raymath.matrix_translate(-INTERPUPILLARY_DISTANCE * 0.5, 0.075, 0.045)]
    return config


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

# NOTE: screenWidth/screenHeight should match VR device aspect ratio
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - vr simulator")

# Load VR stereo config for VR device parameters (Oculus Rift CV1 parameters)
config = load_vr_stereo_config()

# Distortion shader (uses device lens distortion and chroma)
distortion = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/distortion.fs"))

# Update distortion shader with lens and distortion-scale parameters
pr.set_shader_value(distortion, pr.get_shader_location(distortion, "leftLensCenter"),
                    config.left_lens_center, pr.SHADER_UNIFORM_VEC2)
pr.set_shader_value(distortion, pr.get_shader_location(distortion, "rightLensCenter"),
                    config.right_lens_center, pr.SHADER_UNIFORM_VEC2)
pr.set_shader_value(distortion, pr.get_shader_location(distortion, "leftScreenCenter"),
                    config.left_screen_center, pr.SHADER_UNIFORM_VEC2)
pr.set_shader_value(distortion, pr.get_shader_location(distortion, "rightScreenCenter"),
                    config.right_screen_center, pr.SHADER_UNIFORM_VEC2)

pr.set_shader_value(distortion, pr.get_shader_location(distortion, "scale"), config.scale, pr.SHADER_UNIFORM_VEC2)
pr.set_shader_value(distortion, pr.get_shader_location(distortion, "scaleIn"), config.scale_in, pr.SHADER_UNIFORM_VEC2)
pr.set_shader_value(distortion, pr.get_shader_location(distortion, "deviceWarpParam"),
                    LENS_DISTORTION_VALUES, pr.SHADER_UNIFORM_VEC4)
pr.set_shader_value(distortion, pr.get_shader_location(distortion, "chromaAbParam"),
                    CHROMA_AB_CORRECTION, pr.SHADER_UNIFORM_VEC4)

# Initialize framebuffer for stereo rendering
# NOTE: Screen size should match HMD aspect ratio
target = pr.load_render_texture(H_RESOLUTION, V_RESOLUTION)

# The target's height is flipped (in the source Rectangle), due to OpenGL reasons
source_rec = pr.Rectangle(0.0, 0.0, target.texture.width, -target.texture.height)
dest_rec = pr.Rectangle(0.0, 0.0, pr.get_screen_width(), pr.get_screen_height())

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(5.0, 2.0, 5.0), target=(0.0, 2.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=60.0, projection=pr.CAMERA_PERSPECTIVE)

cube_position = pr.Vector3(0.0, 0.0, 0.0)

pr.disable_cursor()  # Limit cursor to relative movement inside the window

pr.set_target_fps(60)


def frame(dt):
    # Update
    pr.update_camera(camera, pr.CAMERA_FIRST_PERSON)

    # Draw
    pr.begin_texture_mode(target)
    pr.clear_background(pr.RAYWHITE)
    pr.begin_vr_stereo_mode(config)
    pr.begin_mode_3d(camera)
    pr.draw_cube(cube_position, 2.0, 2.0, 2.0, pr.RED)
    pr.draw_cube_wires(cube_position, 2.0, 2.0, 2.0, pr.MAROON)
    pr.draw_grid(40, 1.0)
    pr.end_mode_3d()
    pr.end_vr_stereo_mode()
    pr.end_texture_mode()

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.begin_shader_mode(distortion)
    pr.draw_texture_pro(target.texture, source_rec, dest_rec, (0.0, 0.0), 0.0, pr.WHITE)
    pr.end_shader_mode()
    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
