"""raylib [shaders] example - shadowmap rendering

Ported from raylib/examples/shaders/shaders_shadowmap_rendering.c (original by TheManTheMythTheGameDev, zlib license).
"""
from pathlib import Path

import numpy as np

import praylib as pr
from praylib import raymath as rm
from praylib import rlgl

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
RESOURCES_OWN = Path(__file__).parent / "resources" / "shaders_shadowmap_rendering"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

SHADOWMAP_RESOLUTION = 1024


def load_shadowmap_render_texture(width, height):
    """Load render texture for shadowmap projection.

    NOTE: Load framebuffer with only a texture depth attachment,
    no color attachment required for shadowmap
    """
    target = pr.RenderTexture2D(id=rlgl.load_framebuffer())  # Load an empty framebuffer
    target.texture = pr.Texture2D(width=width, height=height)

    if target.id > 0:
        rlgl.enable_framebuffer(target.id)

        # Create depth texture
        # NOTE: No need a color texture attachment for the shadowmap
        target.depth = pr.Texture2D(id=rlgl.load_texture_depth(width, height, False), width=width, height=height,
                                    mipmaps=1, format=19)  # DEPTH_COMPONENT_24BIT?

        # Attach depth texture to FBO
        rlgl.framebuffer_attach(target.id, target.depth.id, rlgl.RL_ATTACHMENT_DEPTH, rlgl.RL_ATTACHMENT_TEXTURE2D, 0)

        # Check if fbo is complete with attachments (valid)
        if rlgl.framebuffer_complete(target.id):
            pr.trace_log(pr.LOG_INFO, f"FBO: [ID {target.id}] Framebuffer object created successfully")

        rlgl.disable_framebuffer()
    else:
        pr.trace_log(pr.LOG_WARNING, "FBO: Framebuffer object can not be created")

    return target


def draw_scene(cube, robot):
    """Draw full scene projecting shadows.

    NOTE: Required to be called several time to generate shadowmap
    """
    pr.draw_model_ex(cube, (0.0, 0.0, 0.0), (0.0, 1.0, 0.0), 0.0, (10.0, 1.0, 10.0), pr.BLUE)
    pr.draw_model_ex(cube, (1.5, 1.0, -1.5), (0.0, 1.0, 0.0), 0.0, (1.0, 1.0, 1.0), pr.WHITE)
    pr.draw_model_ex(robot, (0.0, 0.5, 0.0), (0.0, 1.0, 0.0), 0.0, (1.0, 1.0, 1.0), pr.RED)


# Shadows are a HUGE topic, and this example shows an extremely simple implementation of the shadowmapping algorithm,
# which is the industry standard for shadows. This algorithm can be extended in a ridiculous number of ways to improve
# realism and also adapt it for different scenes. This is pretty much the simplest possible implementation

pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - shadowmap rendering")

camera = pr.Camera3D(position=(10.0, 10.0, 10.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

shadow_shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/shadowmap.vs"),
                               str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/shadowmap.fs"))
shadow_shader.locs[pr.SHADER_LOC_VECTOR_VIEW] = pr.get_shader_location(shadow_shader, "viewPos")

light_dir = rm.vector3_normalize((0.35, -1.0, -0.35))
light_color = pr.WHITE
light_color_normalized = pr.color_normalize(light_color)
light_dir_loc = pr.get_shader_location(shadow_shader, "lightDir")
light_col_loc = pr.get_shader_location(shadow_shader, "lightColor")
pr.set_shader_value(shadow_shader, light_dir_loc, light_dir, pr.SHADER_UNIFORM_VEC3)
pr.set_shader_value(shadow_shader, light_col_loc, light_color_normalized, pr.SHADER_UNIFORM_VEC4)
ambient_loc = pr.get_shader_location(shadow_shader, "ambient")
ambient = (0.1, 0.1, 0.1, 1.0)
pr.set_shader_value(shadow_shader, ambient_loc, ambient, pr.SHADER_UNIFORM_VEC4)
light_vp_loc = pr.get_shader_location(shadow_shader, "lightVP")
shadow_map_loc = pr.get_shader_location(shadow_shader, "shadowMap")
pr.set_shader_value(shadow_shader, pr.get_shader_location(shadow_shader, "shadowMapResolution"),
                    SHADOWMAP_RESOLUTION, pr.SHADER_UNIFORM_INT)

cube = pr.load_model_from_mesh(pr.gen_mesh_cube(1.0, 1.0, 1.0))
cube.materials[0].shader = shadow_shader
robot = pr.load_model(str(RESOURCES_OWN / "models/robot.glb"))
for material in robot.materials:
    material.shader = shadow_shader

anims = pr.load_model_animations(str(RESOURCES_OWN / "models/robot.glb"))

shadow_map = load_shadowmap_render_texture(SHADOWMAP_RESOLUTION, SHADOWMAP_RESOLUTION)

# For the shadowmapping algorithm, we will be rendering everything from the light's point of view
light_camera = pr.Camera3D(position=light_dir * -15.0, target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                           fovy=20.0, projection=pr.CAMERA_ORTHOGRAPHIC)  # Orthographic for directional lights

frame_counter = 0

TEXTURE_ACTIVE_SLOT = 10  # Can be anything 0 to 15, but 0 will probably be taken up

pr.set_target_fps(60)


def frame(dt):
    global frame_counter, light_dir
    delta_time = pr.get_frame_time()

    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Send the updated camera position to the shader so that it can calculate the correct lighting for the scene
    pr.set_shader_value(shadow_shader, int(shadow_shader.locs[pr.SHADER_LOC_VECTOR_VIEW]), camera.position,
                        pr.SHADER_UNIFORM_VEC3)

    frame_counter += 1
    frame_counter %= anims[0].keyframe_count
    pr.update_model_animation(robot, anims[0], float(frame_counter))

    # Move light with arrow keys
    camera_speed = 0.05
    x, y, z = light_dir
    if pr.is_key_down(pr.KEY_LEFT) and x < 0.6:
        x += camera_speed * 60.0 * delta_time
    if pr.is_key_down(pr.KEY_RIGHT) and x > -0.6:
        x -= camera_speed * 60.0 * delta_time
    if pr.is_key_down(pr.KEY_UP) and z < 0.6:
        z += camera_speed * 60.0 * delta_time
    if pr.is_key_down(pr.KEY_DOWN) and z > -0.6:
        z -= camera_speed * 60.0 * delta_time

    light_dir = rm.vector3_normalize((x, y, z))
    light_camera.position = light_dir * -15.0
    pr.set_shader_value(shadow_shader, light_dir_loc, light_dir, pr.SHADER_UNIFORM_VEC3)

    # PASS 01: Render all objects into the shadowmap render texture
    # We record all the objects' depths (as rendered from the light source's point of view) in a buffer
    # Anything that is "visible" to the light is in light, anything that isn't is in shadow
    # We can later use the depth buffer when rendering everything from the player's point of view
    # to determine whether a given point is "visible" to the light
    pr.begin_texture_mode(shadow_map)
    pr.clear_background(pr.WHITE)

    pr.begin_mode_3d(light_camera)
    light_view = rlgl.get_matrix_modelview()
    light_proj = rlgl.get_matrix_projection()
    draw_scene(cube, robot)
    pr.end_mode_3d()
    pr.end_texture_mode()

    light_view_proj = rm.matrix_multiply(light_view, light_proj)

    # PASS 02: Draw the scene into main framebuffer, using the generated shadowmap
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.set_shader_value_matrix(shadow_shader, light_vp_loc, light_view_proj)
    rlgl.enable_shader(shadow_shader.id)

    rlgl.active_texture_slot(TEXTURE_ACTIVE_SLOT)
    rlgl.enable_texture(shadow_map.depth.id)
    rlgl.set_uniform(shadow_map_loc, np.array([TEXTURE_ACTIVE_SLOT], dtype=np.int32), pr.SHADER_UNIFORM_INT, 1)

    pr.begin_mode_3d(camera)
    draw_scene(cube, robot)  # Draw the same exact things as we drew in the shadowmap!
    pr.end_mode_3d()

    rlgl.active_texture_slot(TEXTURE_ACTIVE_SLOT)
    rlgl.disable_texture()

    pr.draw_text("Use the arrow keys to rotate the light!", 10, 10, 30, pr.RED)
    pr.draw_text("Shadows in raylib using the shadowmapping algorithm!", SCREEN_WIDTH - 280, SCREEN_HEIGHT - 20, 10,
                 pr.GRAY)
    pr.end_drawing()

    if pr.is_key_pressed(pr.KEY_F):
        pr.take_screenshot("shaders_shadowmap.png")


pr.set_main_loop_callback(frame)
