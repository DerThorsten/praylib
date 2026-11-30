"""raylib [shaders] example - lightmap rendering

Ported from raylib/examples/shaders/shaders_lightmap_rendering.c (original by Jussi Viitala, zlib license).
"""
from pathlib import Path

import numpy as np

import praylib as pr
from praylib import raymath as rm
from praylib import rlgl

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

MAP_SIZE = 16

pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)  # Enable Multi Sampling Anti Aliasing 4x (if available)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - lightmap rendering")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(4.0, 6.0, 8.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

mesh = pr.gen_mesh_plane(float(MAP_SIZE), float(MAP_SIZE), 1, 1)

# GenMeshPlane doesn't generate texcoords2 so we will upload them separately
mesh.texcoords2 = np.array([
    # X  Y
    [0.0, 0.0],
    [1.0, 0.0],
    [0.0, 1.0],
    [1.0, 1.0],
], dtype=np.float32)

# Load a new texcoords2 attributes buffer
# (C also stores the id in mesh.vboId[SHADER_LOC_VERTEX_TEXCOORD02], not exposed here)
texcoords2_vbo = rlgl.load_vertex_buffer(mesh.texcoords2, False)
rlgl.enable_vertex_array(mesh.vao_id)

# Index 5 is for texcoords2
rlgl.set_vertex_attribute(5, 2, rlgl.RL_FLOAT, False, 0, 0)
rlgl.enable_vertex_attribute(5)
rlgl.disable_vertex_array()

# Load lightmap shader
shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/lightmap.vs"),
                        str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/lightmap.fs"))

texture = pr.load_texture(str(RESOURCES / "cubicmap_atlas.png"))
light = pr.load_texture(str(RESOURCES / "spark_flame.png"))

pr.gen_texture_mipmaps(texture)
pr.set_texture_filter(texture, pr.TEXTURE_FILTER_TRILINEAR)

lightmap = pr.load_render_texture(MAP_SIZE, MAP_SIZE)

# Drawing to lightmap
pr.begin_texture_mode(lightmap)
pr.clear_background(pr.BLACK)

pr.begin_blend_mode(pr.BLEND_ADDITIVE)
pr.draw_texture_pro(light, (0, 0, light.width, light.height), (0, 0, 2.0 * MAP_SIZE, 2.0 * MAP_SIZE),
                    (MAP_SIZE, MAP_SIZE), 0.0, pr.RED)
pr.draw_texture_pro(light, (0, 0, light.width, light.height),
                    (MAP_SIZE * 0.8, MAP_SIZE / 2.0, 2.0 * MAP_SIZE, 2.0 * MAP_SIZE),
                    (MAP_SIZE, MAP_SIZE), 0.0, pr.BLUE)
pr.draw_texture_pro(light, (0, 0, light.width, light.height),
                    (MAP_SIZE * 0.8, MAP_SIZE * 0.8, MAP_SIZE, MAP_SIZE),
                    (MAP_SIZE / 2.0, MAP_SIZE / 2.0), 0.0, pr.GREEN)
pr.begin_blend_mode(pr.BLEND_ALPHA)
pr.end_texture_mode()

# NOTE: To enable trilinear filtering we need mipmaps available for texture
lightmap_texture = lightmap.texture
pr.gen_texture_mipmaps(lightmap_texture)
pr.set_texture_filter(lightmap_texture, pr.TEXTURE_FILTER_TRILINEAR)

material = pr.load_material_default()
material.shader = shader
material.maps[pr.MATERIAL_MAP_ALBEDO].texture = texture
material.maps[pr.MATERIAL_MAP_METALNESS].texture = lightmap_texture

pr.set_target_fps(60)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_mesh(mesh, material, rm.matrix_identity())
    pr.end_mode_3d()

    pr.draw_texture_pro(lightmap_texture, (0, 0, -MAP_SIZE, -MAP_SIZE),
                        (pr.get_render_width() - MAP_SIZE * 8 - 10, 10, MAP_SIZE * 8, MAP_SIZE * 8),
                        (0.0, 0.0), 0.0, pr.WHITE)

    pr.draw_text(f"LIGHTMAP: {MAP_SIZE}x{MAP_SIZE} pixels", pr.get_render_width() - 130, 20 + MAP_SIZE * 8, 10,
                 pr.GREEN)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
