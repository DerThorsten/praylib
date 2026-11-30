"""raylib [shaders] example - depth rendering

Ported from raylib/examples/shaders/shaders_depth_rendering.c (original by Luís Almeida, zlib license).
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


pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - depth rendering")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(4.0, 1.0, 5.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Load render texture with a depth texture attached
target = load_render_texture_depth_tex(SCREEN_WIDTH, SCREEN_HEIGHT)

# Load depth shader and get depth texture shader location
depth_shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/depth_render.fs"))
depth_loc = pr.get_shader_location(depth_shader, "depthTexture")
flip_texture_loc = pr.get_shader_location(depth_shader, "flipY")
pr.set_shader_value(depth_shader, flip_texture_loc, 1, pr.SHADER_UNIFORM_INT)  # Flip Y texture

# Load scene models
cube = pr.load_model_from_mesh(pr.gen_mesh_cube(1.0, 1.0, 1.0))
floor = pr.load_model_from_mesh(pr.gen_mesh_plane(20.0, 20.0, 1, 1))

pr.disable_cursor()  # Limit cursor to relative movement inside the window (browser: after a click)

pr.set_target_fps(60)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_FREE)

    pr.begin_texture_mode(target)
    pr.clear_background(pr.WHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model(cube, (0.0, 0.0, 0.0), 3.0, pr.YELLOW)
    pr.draw_model(floor, (10.0, 0.0, 2.0), 2.0, pr.RED)
    pr.end_mode_3d()
    pr.end_texture_mode()

    # Draw into screen (main framebuffer)
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_shader_mode(depth_shader)
    pr.set_shader_value_texture(depth_shader, depth_loc, target.depth)
    pr.draw_texture(target.depth, 0, 0, pr.WHITE)
    pr.end_shader_mode()

    pr.draw_rectangle(10, 10, 320, 93, pr.fade(pr.SKYBLUE, 0.5))
    pr.draw_rectangle_lines(10, 10, 320, 93, pr.BLUE)

    pr.draw_text("Camera Controls:", 20, 20, 10, pr.BLACK)
    pr.draw_text("- WASD to move", 40, 40, 10, pr.DARKGRAY)
    pr.draw_text("- Mouse Wheel Pressed to Pan", 40, 60, 10, pr.DARKGRAY)
    pr.draw_text("- Z to zoom to (0, 0, 0)", 40, 80, 10, pr.DARKGRAY)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
