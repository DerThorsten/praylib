"""raylib [models] example - skybox rendering

Ported from raylib/examples/models/models_skybox_rendering.c (original by Ramon Santamaria, zlib license).

NOTE: USE_HDR = True needs raylib built with HDR support (SUPPORT_FILEFORMAT_HDR), off in
praylib: the HDR panorama (resources/dresden_square_2k.hdr of raylib's models examples) is
not included. The panorama -> cubemap path (gen_texture_cubemap) works with any image.
"""
from pathlib import Path

import praylib as pr
from praylib import raymath as rm
from praylib import rlgl

RESOURCES = Path(__file__).parent / "resources" / "models"
GLSL_VERSION = "300es" if pr.is_web() else "330"

# Set this to True to use an HDR Texture
# NOTE: raylib must be built with HDR Support for this to work: SUPPORT_FILEFORMAT_HDR
USE_HDR = False


def gen_texture_cubemap(shader, panorama, size, format):
    """Generate cubemap (6 faces) from equirectangular (panorama) texture"""
    rlgl.disable_backface_culling()  # Disable backface culling to render inside the cube

    # STEP 1: Setup framebuffer
    rbo = rlgl.load_texture_depth(size, size, True)
    cubemap_id = rlgl.load_texture_cubemap(None, size, format, 1)

    fbo = rlgl.load_framebuffer()
    rlgl.framebuffer_attach(fbo, rbo, rlgl.RL_ATTACHMENT_DEPTH, rlgl.RL_ATTACHMENT_RENDERBUFFER, 0)
    rlgl.framebuffer_attach(fbo, cubemap_id, rlgl.RL_ATTACHMENT_COLOR_CHANNEL0, rlgl.RL_ATTACHMENT_CUBEMAP_POSITIVE_X, 0)

    # Check if framebuffer is complete with attachments (valid)
    if rlgl.framebuffer_complete(fbo):
        pr.trace_log(pr.LOG_INFO, f"FBO: [ID {fbo}] Framebuffer object created successfully")

    # STEP 2: Draw to framebuffer
    # NOTE: Shader is used to convert HDR equirectangular environment map to cubemap equivalent (6 faces)
    rlgl.enable_shader(shader.id)

    # Define projection matrix and send it to shader
    mat_fbo_projection = rm.matrix_perspective(90.0 * pr.DEG2RAD, 1.0, rlgl.get_cull_distance_near(),
                                               rlgl.get_cull_distance_far())
    rlgl.set_uniform_matrix(shader.locs[pr.SHADER_LOC_MATRIX_PROJECTION], mat_fbo_projection)

    # Define view matrix for every side of the cubemap
    fbo_views = [
        rm.matrix_look_at((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, -1.0, 0.0)),
        rm.matrix_look_at((0.0, 0.0, 0.0), (-1.0, 0.0, 0.0), (0.0, -1.0, 0.0)),
        rm.matrix_look_at((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
        rm.matrix_look_at((0.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, -1.0)),
        rm.matrix_look_at((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0)),
        rm.matrix_look_at((0.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, -1.0, 0.0)),
    ]

    rlgl.viewport(0, 0, size, size)  # Set viewport to current fbo dimensions

    # Activate and enable texture for drawing to cubemap faces
    rlgl.active_texture_slot(0)
    rlgl.enable_texture(panorama.id)

    for i, view in enumerate(fbo_views):
        # Set the view matrix for the current cube face
        rlgl.set_uniform_matrix(shader.locs[pr.SHADER_LOC_MATRIX_VIEW], view)

        # Select the current cubemap face attachment for the fbo
        # WARNING: This function by default enables->attach->disables fbo!!!
        rlgl.framebuffer_attach(fbo, cubemap_id, rlgl.RL_ATTACHMENT_COLOR_CHANNEL0,
                                rlgl.RL_ATTACHMENT_CUBEMAP_POSITIVE_X + i, 0)
        rlgl.enable_framebuffer(fbo)

        # Load and draw a cube, it uses the current enabled texture
        rlgl.clear_screen_buffers()
        rlgl.load_draw_cube()

    # STEP 3: Unload framebuffer and reset state
    rlgl.disable_shader()          # Unbind shader
    rlgl.disable_texture()         # Unbind texture
    rlgl.disable_framebuffer()     # Unbind framebuffer
    rlgl.unload_framebuffer(fbo)   # Unload framebuffer (and automatically attached depth texture/renderbuffer)

    # Reset viewport dimensions to default
    rlgl.viewport(0, 0, rlgl.get_framebuffer_width(), rlgl.get_framebuffer_height())
    rlgl.enable_backface_culling()

    return pr.Texture(id=cubemap_id, width=size, height=size, mipmaps=1, format=format)


def load_skybox_texture(file_name):
    if USE_HDR:
        # Load HDR panorama (sphere) texture
        panorama = pr.load_texture(file_name)

        # Generate cubemap (texture with 6 quads-cube-mapping) from panorama HDR texture
        # NOTE 1: New texture is generated rendering to texture, shader calculates the sphere->cube coordinates mapping
        # NOTE 2: It seems on some Android devices WebGL, fbo does not properly support a FLOAT-based attachment,
        # despite texture can be successfully created.. so using PIXELFORMAT_UNCOMPRESSED_R8G8B8A8 instead of PIXELFORMAT_UNCOMPRESSED_R32G32B32A32
        texture = gen_texture_cubemap(shdr_cubemap, panorama, 1024, pr.PIXELFORMAT_UNCOMPRESSED_R8G8B8A8)

        pr.unload_texture(panorama)  # Texture not required anymore, cubemap already generated
    else:
        image = pr.load_image(file_name)
        texture = pr.load_texture_cubemap(image, pr.CUBEMAP_LAYOUT_AUTO_DETECT)
        pr.unload_image(image)
    return texture


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - skybox rendering")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(1.0, 1.0, 1.0),     # Camera position
    target=(4.0, 1.0, 4.0),       # Camera looking at point
    up=(0.0, 1.0, 0.0),           # Camera up vector (rotation towards target)
    fovy=45.0,                    # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

# Load skybox model
cube = pr.gen_mesh_cube(1.0, 1.0, 1.0)
skybox = pr.load_model_from_mesh(cube)

# Load skybox shader and set required locations
# NOTE: Some locations are automatically set at shader loading
shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/skybox.vs"),
                        str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/skybox.fs"))
skybox.materials[0].shader = shader

pr.set_shader_value(shader, pr.get_shader_location(shader, "environmentMap"), pr.MATERIAL_MAP_CUBEMAP, pr.SHADER_UNIFORM_INT)
pr.set_shader_value(shader, pr.get_shader_location(shader, "doGamma"), 1 if USE_HDR else 0, pr.SHADER_UNIFORM_INT)
pr.set_shader_value(shader, pr.get_shader_location(shader, "vflipped"), 1 if USE_HDR else 0, pr.SHADER_UNIFORM_INT)

# Load cubemap shader and setup required shader locations
shdr_cubemap = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/cubemap.vs"),
                              str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/cubemap.fs"))

pr.set_shader_value(shdr_cubemap, pr.get_shader_location(shdr_cubemap, "equirectangularMap"), 0, pr.SHADER_UNIFORM_INT)

if USE_HDR:
    skybox_file_name = str(RESOURCES / "dresden_square_2k.hdr")
    skybox.materials[0].maps[pr.MATERIAL_MAP_CUBEMAP].texture = load_skybox_texture(skybox_file_name)
else:
    # TODO: WARNING: On PLATFORM_WEB it requires a big amount of memory to process input image
    # and generate the required cubemap image to be passed to rlLoadTextureCubemap()
    skybox_file_name = ""
    skybox.materials[0].maps[pr.MATERIAL_MAP_CUBEMAP].texture = load_skybox_texture(str(RESOURCES / "skybox.png"))

pr.disable_cursor()  # Limit cursor to relative movement inside the window

pr.set_target_fps(60)


def frame(dt):
    global skybox_file_name

    # Update
    pr.update_camera(camera, pr.CAMERA_FIRST_PERSON)

    # Load new cubemap texture on drag&drop
    if pr.is_file_dropped():
        dropped_files = pr.load_dropped_files()

        # Only support one file dropped
        if len(dropped_files) == 1 and pr.is_file_extension(dropped_files[0], ".png;.jpg;.hdr;.bmp;.tga"):
            # Unload current cubemap texture to load new one
            maps = skybox.materials[0].maps
            pr.unload_texture(maps[pr.MATERIAL_MAP_CUBEMAP].texture)
            maps[pr.MATERIAL_MAP_CUBEMAP].texture = load_skybox_texture(dropped_files[0])
            skybox_file_name = dropped_files[0]

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    # We are inside the cube, we need to disable backface culling!
    rlgl.disable_backface_culling()
    rlgl.disable_depth_mask()
    pr.draw_model(skybox, (0, 0, 0), 1.0, pr.WHITE)
    rlgl.enable_backface_culling()
    rlgl.enable_depth_mask()

    pr.draw_grid(10, 1.0)

    pr.end_mode_3d()

    if USE_HDR:
        pr.draw_text(f"Panorama image from hdrihaven.com: {pr.get_file_name(skybox_file_name)}", 10,
                     pr.get_screen_height() - 20, 10, pr.BLACK)
    else:
        pr.draw_text(f": {pr.get_file_name(skybox_file_name)}", 10, pr.get_screen_height() - 20, 10, pr.BLACK)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
