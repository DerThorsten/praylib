"""raylib [shaders] example - depth writing

Ported from raylib/examples/shaders/shaders_depth_writing.c (original by Buğra Alptekin Sarı, zlib license).
"""
from pathlib import Path

import praylib as pr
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
                                    mipmaps=1, format=19)  # DEPTH_COMPONENT_24BIT: Not defined in raylib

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


pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - depth writing")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(2.0, 2.0, 3.0), target=(0.0, 0.5, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Load custom render texture with writable depth texture buffer
target = load_render_texture_depth_tex(SCREEN_WIDTH, SCREEN_HEIGHT)

# Load depth writing shader
# NOTE: The shader inverts the depth buffer by writing into it by `gl_FragDepth = 1 - gl_FragCoord.z;`
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/depth_write.fs"))
pr.set_target_fps(60)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Draw into our custom render texture
    pr.begin_texture_mode(target)
    pr.clear_background(pr.WHITE)

    pr.begin_mode_3d(camera)
    pr.begin_shader_mode(shader)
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
