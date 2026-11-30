"""raylib [shaders] example - deferred rendering

Ported from raylib/examples/shaders/shaders_deferred_rendering.c (original by Justin Andreas Lacoste, zlib license).
"""
import random
from dataclasses import dataclass
from pathlib import Path

import praylib as pr
from praylib import rlgl

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

MAX_CUBES = 30

# ---- the needed part of rlights.h ----
MAX_LIGHTS = 4  # Max dynamic lights supported by shader
LIGHT_DIRECTIONAL, LIGHT_POINT = 0, 1


@dataclass
class Light:
    type: int
    enabled: bool
    position: tuple
    target: tuple
    color: pr.Color
    # Shader locations
    enabled_loc: int
    type_loc: int
    position_loc: int
    target_loc: int
    color_loc: int


lights_count = 0  # Current amount of created lights


def create_light(type, position, target, color, shader):
    """Create a light and get shader locations."""
    global lights_count
    i = lights_count
    light = Light(type, True, position, target, color,
                  # NOTE: Lighting shader naming must be the provided ones
                  pr.get_shader_location(shader, f"lights[{i}].enabled"),
                  pr.get_shader_location(shader, f"lights[{i}].type"),
                  pr.get_shader_location(shader, f"lights[{i}].position"),
                  pr.get_shader_location(shader, f"lights[{i}].target"),
                  pr.get_shader_location(shader, f"lights[{i}].color"))
    update_light_values(shader, light)
    lights_count += 1
    return light


def update_light_values(shader, light):
    """Send light properties to shader."""
    pr.set_shader_value(shader, light.enabled_loc, int(light.enabled), pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, light.type_loc, light.type, pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, light.position_loc, light.position, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, light.target_loc, light.target, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, light.color_loc, [c / 255.0 for c in light.color], pr.SHADER_UNIFORM_VEC4)
# ----


@dataclass
class GBuffer:
    framebuffer_id: int = 0
    position_texture_id: int = 0
    normal_texture_id: int = 0
    albedo_spec_texture_id: int = 0
    depth_renderbuffer_id: int = 0


# Deferred mode passes
DEFERRED_POSITION, DEFERRED_NORMAL, DEFERRED_ALBEDO, DEFERRED_SHADING = range(4)

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - deferred rendering")

camera = pr.Camera3D(
    position=(5.0, 4.0, 5.0),   # Camera position
    target=(0.0, 1.0, 0.0),     # Camera looking at point
    up=(0.0, 1.0, 0.0),         # Camera up vector (rotation towards target)
    fovy=60.0,                  # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

# Load plane model from a generated mesh
model = pr.load_model_from_mesh(pr.gen_mesh_plane(10.0, 10.0, 3, 3))
cube = pr.load_model_from_mesh(pr.gen_mesh_cube(2.0, 2.0, 2.0))

# Load geometry buffer (G-buffer) shader and deferred shader
gbuffer_shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/gbuffer.vs"),
                                str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/gbuffer.fs"))

deferred_shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/deferred_shading.vs"),
                                 str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/deferred_shading.fs"))
deferred_shader.locs[pr.SHADER_LOC_VECTOR_VIEW] = pr.get_shader_location(deferred_shader, "viewPosition")

# Initialize the G-buffer
g_buffer = GBuffer()
g_buffer.framebuffer_id = rlgl.load_framebuffer()
if g_buffer.framebuffer_id == 0:
    pr.trace_log(pr.LOG_WARNING, "Failed to create framebufferId")

rlgl.enable_framebuffer(g_buffer.framebuffer_id)

# NOTE: Vertex positions are stored in a texture for simplicity. A better approach would use a depth texture
# (instead of a detph renderbuffer) to reconstruct world positions in the final render shader via clip-space position,
# depth, and the inverse view/projection matrices

# 16-bit precision ensures OpenGL ES 3 compatibility, though it may lack precision for real scenarios
# (the C example uses RL_PIXELFORMAT_UNCOMPRESSED_R16G16B16; RGB16F is not color-renderable in
# OpenGL ES 3 / WebGL2, RGBA16F is: R16G16B16A16 for the position and normal textures)
g_buffer.position_texture_id = rlgl.load_texture(None, SCREEN_WIDTH, SCREEN_HEIGHT,
                                                 rlgl.RL_PIXELFORMAT_UNCOMPRESSED_R16G16B16A16, 1)

# Similarly, 16-bit precision is used for normals ensures OpenGL ES 3 compatibility
# This is generally sufficient, but a 16-bit fixed-point format offer a better uniform precision in all orientations
g_buffer.normal_texture_id = rlgl.load_texture(None, SCREEN_WIDTH, SCREEN_HEIGHT,
                                               rlgl.RL_PIXELFORMAT_UNCOMPRESSED_R16G16B16A16, 1)

# Albedo (diffuse color) and specular strength can be combined into one texture
# The color in RGB, and the specular strength in the alpha channel
g_buffer.albedo_spec_texture_id = rlgl.load_texture(None, SCREEN_WIDTH, SCREEN_HEIGHT,
                                                    rlgl.RL_PIXELFORMAT_UNCOMPRESSED_R8G8B8A8, 1)

# Activate the draw buffers for our framebuffer
rlgl.active_draw_buffers(3)

# Now we attach our textures to the framebuffer
rlgl.framebuffer_attach(g_buffer.framebuffer_id, g_buffer.position_texture_id, rlgl.RL_ATTACHMENT_COLOR_CHANNEL0,
                        rlgl.RL_ATTACHMENT_TEXTURE2D, 0)
rlgl.framebuffer_attach(g_buffer.framebuffer_id, g_buffer.normal_texture_id, rlgl.RL_ATTACHMENT_COLOR_CHANNEL1,
                        rlgl.RL_ATTACHMENT_TEXTURE2D, 0)
rlgl.framebuffer_attach(g_buffer.framebuffer_id, g_buffer.albedo_spec_texture_id, rlgl.RL_ATTACHMENT_COLOR_CHANNEL2,
                        rlgl.RL_ATTACHMENT_TEXTURE2D, 0)

# Finally we attach the depth buffer
g_buffer.depth_renderbuffer_id = rlgl.load_texture_depth(SCREEN_WIDTH, SCREEN_HEIGHT, True)
rlgl.framebuffer_attach(g_buffer.framebuffer_id, g_buffer.depth_renderbuffer_id, rlgl.RL_ATTACHMENT_DEPTH,
                        rlgl.RL_ATTACHMENT_RENDERBUFFER, 0)

# Make sure our framebuffer is complete
# NOTE: rlgl.framebuffer_complete() automatically unbinds the framebuffer, so we don't have to
# rlgl.disable_framebuffer() here
if not rlgl.framebuffer_complete(g_buffer.framebuffer_id):
    pr.trace_log(pr.LOG_WARNING, "Framebuffer is not complete")

# Now we initialize the sampler2D uniform's in the deferred shader
# We do this by setting the uniform's values to the texture units that
# we later bind our g-buffer textures to
rlgl.enable_shader(deferred_shader.id)
TEX_UNIT_POSITION, TEX_UNIT_NORMAL, TEX_UNIT_ALBEDO_SPEC = 0, 1, 2
pr.set_shader_value(deferred_shader, rlgl.get_location_uniform(deferred_shader.id, "gPosition"), TEX_UNIT_POSITION,
                    rlgl.RL_SHADER_UNIFORM_SAMPLER2D)
pr.set_shader_value(deferred_shader, rlgl.get_location_uniform(deferred_shader.id, "gNormal"), TEX_UNIT_NORMAL,
                    rlgl.RL_SHADER_UNIFORM_SAMPLER2D)
pr.set_shader_value(deferred_shader, rlgl.get_location_uniform(deferred_shader.id, "gAlbedoSpec"),
                    TEX_UNIT_ALBEDO_SPEC, rlgl.RL_SHADER_UNIFORM_SAMPLER2D)
rlgl.disable_shader()

# Assign out lighting shader to model
model.materials[0].shader = gbuffer_shader
cube.materials[0].shader = gbuffer_shader

# Create lights
lights = [
    create_light(LIGHT_POINT, (-2, 1, -2), (0, 0, 0), pr.YELLOW, deferred_shader),
    create_light(LIGHT_POINT, (2, 1, 2), (0, 0, 0), pr.RED, deferred_shader),
    create_light(LIGHT_POINT, (-2, 1, 2), (0, 0, 0), pr.GREEN, deferred_shader),
    create_light(LIGHT_POINT, (2, 1, -2), (0, 0, 0), pr.BLUE, deferred_shader),
]

CUBE_SCALE = 0.25
cube_positions = [(random.randrange(10) - 5.0, float(random.randrange(5)), random.randrange(10) - 5.0)
                  for _ in range(MAX_CUBES)]
cube_rotations = [float(random.randrange(360)) for _ in range(MAX_CUBES)]

mode = DEFERRED_SHADING

rlgl.enable_depth_test()

pr.set_target_fps(60)


def draw_gbuffer_texture(texture_id, label):
    texture = pr.Texture2D(id=texture_id, width=SCREEN_WIDTH, height=SCREEN_HEIGHT)
    pr.draw_texture_rec(texture,(0, 0, SCREEN_WIDTH, -SCREEN_HEIGHT), (0, 0), pr.RAYWHITE)
    pr.draw_text(label, 10, SCREEN_HEIGHT - 30, 20, pr.DARKGREEN)


def frame(dt):
    global mode
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Update the shader with the camera view vector (points towards { 0.0f, 0.0f, 0.0f })
    pr.set_shader_value(deferred_shader, int(deferred_shader.locs[pr.SHADER_LOC_VECTOR_VIEW]), camera.position,
                        pr.SHADER_UNIFORM_VEC3)

    # Check key inputs to enable/disable lights
    for key, i in ((pr.KEY_Y, 0), (pr.KEY_R, 1), (pr.KEY_G, 2), (pr.KEY_B, 3)):
        if pr.is_key_pressed(key):
            lights[i].enabled = not lights[i].enabled

    # Check key inputs to switch between G-buffer textures
    if pr.is_key_pressed(pr.KEY_ONE):
        mode = DEFERRED_POSITION
    if pr.is_key_pressed(pr.KEY_TWO):
        mode = DEFERRED_NORMAL
    if pr.is_key_pressed(pr.KEY_THREE):
        mode = DEFERRED_ALBEDO
    if pr.is_key_pressed(pr.KEY_FOUR):
        mode = DEFERRED_SHADING

    # Update light values (actually, only enable/disable them)
    for light in lights:
        update_light_values(deferred_shader, light)

    pr.begin_drawing()

    # Draw to the geometry buffer by first activating it
    rlgl.enable_framebuffer(g_buffer.framebuffer_id)
    rlgl.clear_color(0, 0, 0, 0)
    rlgl.clear_screen_buffers()  # Clear color and depth buffer
    rlgl.disable_color_blend()

    pr.begin_mode_3d(camera)
    # NOTE: We have to use rlgl.enable_shader here. `begin_shader_mode` or thus `rlgl.set_shader`
    # will not work, as they won't immediately load the shader program
    rlgl.enable_shader(gbuffer_shader.id)
    # When drawing a model here, make sure that the material's shaders are set to the gbuffer shader!
    pr.draw_model(model, (0.0, 0.0, 0.0), 1.0, pr.WHITE)
    pr.draw_model(cube, (0.0, 1.0, 0.0), 1.0, pr.WHITE)

    for position, rotation in zip(cube_positions, cube_rotations):
        pr.draw_model_ex(cube, position, (1, 1, 1), rotation, (CUBE_SCALE, CUBE_SCALE, CUBE_SCALE), pr.WHITE)
    rlgl.disable_shader()
    pr.end_mode_3d()

    rlgl.enable_color_blend()

    # Go back to the default framebuffer (0) and draw our deferred shading
    rlgl.disable_framebuffer()
    rlgl.clear_screen_buffers()  # Clear color & depth buffer

    if mode == DEFERRED_SHADING:
        pr.begin_mode_3d(camera)
        rlgl.disable_color_blend()
        rlgl.enable_shader(deferred_shader.id)
        # Bind our g-buffer textures
        # We are binding them to locations that we earlier set in sampler2D uniforms `gPosition`, `gNormal`,
        # and `gAlbedoSpec`
        rlgl.active_texture_slot(TEX_UNIT_POSITION)
        rlgl.enable_texture(g_buffer.position_texture_id)
        rlgl.active_texture_slot(TEX_UNIT_NORMAL)
        rlgl.enable_texture(g_buffer.normal_texture_id)
        rlgl.active_texture_slot(TEX_UNIT_ALBEDO_SPEC)
        rlgl.enable_texture(g_buffer.albedo_spec_texture_id)

        # Finally, we draw a fullscreen quad to our default framebuffer
        # This will now be shaded using our deferred shader
        # (without writing its depth: in the browser (WebGL2) the depth blit below fails, the
        # default framebuffer's depth format differs, so the cleared depth is kept for the spheres)
        rlgl.disable_depth_mask()
        rlgl.load_draw_quad()
        rlgl.enable_depth_mask()
        rlgl.disable_shader()
        rlgl.enable_color_blend()
        pr.end_mode_3d()

        # As a last step, we now copy over the depth buffer from our g-buffer to the default framebuffer
        rlgl.bind_framebuffer(rlgl.RL_READ_FRAMEBUFFER, g_buffer.framebuffer_id)
        rlgl.bind_framebuffer(rlgl.RL_DRAW_FRAMEBUFFER, 0)
        rlgl.blit_framebuffer(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 0, 0, SCREEN_WIDTH, SCREEN_HEIGHT,
                              0x00000100)  # GL_DEPTH_BUFFER_BIT
        rlgl.disable_framebuffer()

        # Since our shader is now done and disabled, we can draw spheres
        # that represent light positions in default forward rendering
        pr.begin_mode_3d(camera)
        rlgl.enable_shader(rlgl.get_shader_id_default())
        for light in lights:
            if light.enabled:
                pr.draw_sphere_ex(light.position, 0.2, 8, 8, light.color)
            else:
                pr.draw_sphere_wires(light.position, 0.2, 8, 8, pr.color_alpha(light.color, 0.3))
        rlgl.disable_shader()
        pr.end_mode_3d()

        pr.draw_text("FINAL RESULT", 10, SCREEN_HEIGHT - 30, 20, pr.DARKGREEN)
    elif mode == DEFERRED_POSITION:
        draw_gbuffer_texture(g_buffer.position_texture_id, "POSITION TEXTURE")
    elif mode == DEFERRED_NORMAL:
        draw_gbuffer_texture(g_buffer.normal_texture_id, "NORMAL TEXTURE")
    elif mode == DEFERRED_ALBEDO:
        draw_gbuffer_texture(g_buffer.albedo_spec_texture_id, "ALBEDO TEXTURE")

    pr.draw_text("Toggle lights keys: [Y][R][G][B]", 10, 40, 20, pr.DARKGRAY)
    pr.draw_text("Switch G-buffer textures: [1][2][3][4]", 10, 70, 20, pr.DARKGRAY)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
