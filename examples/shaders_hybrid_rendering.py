"""raylib [shaders] example - hybrid rendering

Ported from raylib/examples/shaders/shaders_hybrid_rendering.c (original by Buğra Alptekin Sarı, zlib license).
"""
import math
from pathlib import Path

import praylib as pr
from praylib import raymath as rm
from praylib import rlgl

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450


def load_render_texture_depth_tex(width, height):
    """Load custom render texture, create a writable depth texture buffer."""
    target = pr.RenderTexture2D(id=rlgl.load_framebuffer())  # Load an empty framebuffer

    if target.id > 0:
        rlgl.enable_framebuffer(target.id)

        # Create color texture (default to RGBA)
        target.texture = pr.Texture2D(
            id=rlgl.load_texture(None, width, height, pr.PIXELFORMAT_UNCOMPRESSED_R8G8B8A8, 1),
            width=width, height=height, mipmaps=1, format=pr.PIXELFORMAT_UNCOMPRESSED_R8G8B8A8)

        # Create depth texture buffer (instead of raylib default renderbuffer)
        target.depth = pr.Texture2D(id=rlgl.load_texture_depth(width, height, False), width=width, height=height,
                                    mipmaps=1, format=19)  # DEPTH_COMPONENT_24BIT?

        # Attach color texture and depth texture to FBO
        rlgl.framebuffer_attach(target.id, target.texture.id, rlgl.RL_ATTACHMENT_COLOR_CHANNEL0,
                                rlgl.RL_ATTACHMENT_TEXTURE2D, 0)
        rlgl.framebuffer_attach(target.id, target.depth.id, rlgl.RL_ATTACHMENT_DEPTH, rlgl.RL_ATTACHMENT_TEXTURE2D, 0)

        # Check if fbo is complete with attachments (valid)
        if rlgl.framebuffer_complete(target.id):
            pr.trace_log(pr.LOG_INFO, f"FBO: [ID {target.id}] Framebuffer object created successfully")

        rlgl.disable_framebuffer()
    else:
        pr.trace_log(pr.LOG_WARNING, "FBO: Framebuffer object can not be created")

    return target


pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - hybrid rendering")

# This Shader calculates pixel depth and color using raymarch
shdr_raymarch = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/hybrid_raymarch.fs"))

# This Shader is a standard rasterization fragment shader with the addition of depth writing
# You are required to write depth for all shaders if one shader does it
shdr_raster = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/hybrid_raster.fs"))

# Shader locations of the camera
cam_pos_loc = pr.get_shader_location(shdr_raymarch, "camPos")
cam_dir_loc = pr.get_shader_location(shdr_raymarch, "camDir")
screen_center_loc = pr.get_shader_location(shdr_raymarch, "screenCenter")

# Transfer screenCenter position to shader. Which is used to calculate ray direction
screen_center = (SCREEN_WIDTH / 2.0, SCREEN_HEIGHT / 2.0)
pr.set_shader_value(shdr_raymarch, screen_center_loc, screen_center, pr.SHADER_UNIFORM_VEC2)

# Use customized function to create writable depth texture buffer
target = load_render_texture_depth_tex(SCREEN_WIDTH, SCREEN_HEIGHT)

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(0.5, 1.0, 1.5), target=(0.0, 0.5, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Camera FOV is pre-calculated in the camera distance
cam_dist = 1.0 / math.tan(camera.fovy * 0.5 * pr.DEG2RAD)

pr.set_target_fps(60)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Update Camera Postion in the ray march shader
    pr.set_shader_value(shdr_raymarch, cam_pos_loc, camera.position, pr.SHADER_UNIFORM_VEC3)

    # Update Camera Looking Vector. Vector length determines FOV
    cam_dir = rm.vector3_normalize(camera.target - camera.position) * cam_dist
    pr.set_shader_value(shdr_raymarch, cam_dir_loc, cam_dir, pr.SHADER_UNIFORM_VEC3)

    # Draw into our custom render texture (framebuffer)
    pr.begin_texture_mode(target)
    pr.clear_background(pr.WHITE)

    # Raymarch Scene
    rlgl.enable_depth_test()  # Manually enable Depth Test to handle multiple rendering methods
    pr.begin_shader_mode(shdr_raymarch)
    pr.draw_rectangle_rec((0, 0, SCREEN_WIDTH, SCREEN_HEIGHT), pr.WHITE)
    pr.end_shader_mode()

    # Rasterize Scene
    pr.begin_mode_3d(camera)
    pr.begin_shader_mode(shdr_raster)
    pr.draw_cube_wires_v((0.0, 0.5, 1.0), (1.0, 1.0, 1.0), pr.RED)
    pr.draw_cube_v((0.0, 0.5, 1.0), (1.0, 1.0, 1.0), pr.PURPLE)
    pr.draw_cube_wires_v((0.0, 0.5, -1.0), (1.0, 1.0, 1.0), pr.DARKGREEN)
    pr.draw_cube_v((0.0, 0.5, -1.0), (1.0, 1.0, 1.0), pr.YELLOW)
    pr.draw_grid(10, 1.0)
    pr.end_shader_mode()
    pr.end_mode_3d()
    pr.end_texture_mode()

    # Draw into screen our custom render texture
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_texture_rec(target.texture, (0, 0, SCREEN_WIDTH, -SCREEN_HEIGHT), (0, 0), pr.WHITE)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
