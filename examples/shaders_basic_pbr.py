"""raylib [shaders] example - basic pbr

Ported from raylib/examples/shaders/shaders_basic_pbr.c (original by Afan OLOVCIC, zlib license).
Old Rusty Car model by Renafox (https://skfb.ly/LxRy), CC BY-NC 4.0.
"""
from dataclasses import dataclass
from pathlib import Path

import praylib as pr

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
RESOURCES_OWN = Path(__file__).parent / "resources" / "shaders_basic_pbr"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

MAX_LIGHTS = 4  # Max dynamic lights supported by shader

# Light type
LIGHT_DIRECTIONAL, LIGHT_POINT, LIGHT_SPOT = range(3)


@dataclass
class Light:
    type: int
    enabled: int
    position: tuple
    target: tuple
    color: tuple  # normalized RGBA
    intensity: float

    # Shader light parameters locations
    type_loc: int
    enabled_loc: int
    position_loc: int
    target_loc: int
    color_loc: int
    intensity_loc: int


light_count = 0  # Current number of dynamic lights that have been created


def create_light(type, position, target, color, intensity, shader):
    """Create a light and get shader locations."""
    global light_count
    i = light_count
    light = Light(
        type=type, enabled=1, position=position, target=target,
        color=tuple(c / 255.0 for c in color), intensity=intensity,
        # NOTE: Shader parameters names for lights must match the requested ones
        type_loc=pr.get_shader_location(shader, f"lights[{i}].type"),
        enabled_loc=pr.get_shader_location(shader, f"lights[{i}].enabled"),
        position_loc=pr.get_shader_location(shader, f"lights[{i}].position"),
        target_loc=pr.get_shader_location(shader, f"lights[{i}].target"),
        color_loc=pr.get_shader_location(shader, f"lights[{i}].color"),
        intensity_loc=pr.get_shader_location(shader, f"lights[{i}].intensity"),
    )
    update_light(shader, light)
    light_count += 1
    return light


def update_light(shader, light):
    """Send light properties to shader."""
    pr.set_shader_value(shader, light.enabled_loc, light.enabled, pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, light.type_loc, light.type, pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, light.position_loc, light.position, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, light.target_loc, light.target, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, light.color_loc, light.color, pr.SHADER_UNIFORM_VEC4)
    pr.set_shader_value(shader, light.intensity_loc, light.intensity, pr.SHADER_UNIFORM_FLOAT)


pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - basic pbr")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(2.0, 2.0, 6.0), target=(0.0, 0.5, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Load PBR shader and setup all required locations
shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/pbr.vs"),
                        str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/pbr.fs"))
shader.locs[pr.SHADER_LOC_MAP_ALBEDO] = pr.get_shader_location(shader, "albedoMap")
# WARNING: Metalness, roughness, and ambient occlusion are all packed into a MRA texture
# They are passed as to the SHADER_LOC_MAP_METALNESS location for convenience,
# shader already takes care of it accordingly
shader.locs[pr.SHADER_LOC_MAP_METALNESS] = pr.get_shader_location(shader, "mraMap")
shader.locs[pr.SHADER_LOC_MAP_NORMAL] = pr.get_shader_location(shader, "normalMap")
# WARNING: Similar to the MRA map, the emissive map packs different information
# into a single texture: it stores height and emission data
# It is binded to SHADER_LOC_MAP_EMISSION location an properly processed on shader
shader.locs[pr.SHADER_LOC_MAP_EMISSION] = pr.get_shader_location(shader, "emissiveMap")
shader.locs[pr.SHADER_LOC_COLOR_DIFFUSE] = pr.get_shader_location(shader, "albedoColor")

# Setup additional required shader locations, including lights data
shader.locs[pr.SHADER_LOC_VECTOR_VIEW] = pr.get_shader_location(shader, "viewPos")
light_count_loc = pr.get_shader_location(shader, "numOfLights")
pr.set_shader_value(shader, light_count_loc, MAX_LIGHTS, pr.SHADER_UNIFORM_INT)

# Setup ambient color and intensity parameters
ambient_intensity = 0.02
ambient_color = pr.Color(26, 32, 135, 255)
ambient_color_normalized = (ambient_color.r / 255.0, ambient_color.g / 255.0, ambient_color.b / 255.0)
pr.set_shader_value(shader, pr.get_shader_location(shader, "ambientColor"), ambient_color_normalized,
                    pr.SHADER_UNIFORM_VEC3)
pr.set_shader_value(shader, pr.get_shader_location(shader, "ambient"), ambient_intensity, pr.SHADER_UNIFORM_FLOAT)

# Get location for shader parameters that can be modified in real time
metallic_value_loc = pr.get_shader_location(shader, "metallicValue")
roughness_value_loc = pr.get_shader_location(shader, "roughnessValue")
emissive_intensity_loc = pr.get_shader_location(shader, "emissivePower")
emissive_color_loc = pr.get_shader_location(shader, "emissiveColor")
texture_tiling_loc = pr.get_shader_location(shader, "tiling")

# Load old car model using PBR maps and shader
# WARNING: We know this model consists of a single model.meshes[0] and
# that model.materials[0] is by default assigned to that mesh
# There could be more complex models consisting of multiple meshes and
# multiple materials defined for those meshes... but always 1 mesh = 1 material
car = pr.load_model(str(RESOURCES / "models/old_car_new.glb"))

# Assign already setup PBR shader to model.materials[0], used by models.meshes[0]
car_material = car.materials[0]
car_material.shader = shader

# Setup materials[0].maps default parameters
car_maps = car_material.maps
car_maps[pr.MATERIAL_MAP_ALBEDO].color = pr.WHITE
car_maps[pr.MATERIAL_MAP_METALNESS].value = 1.0
car_maps[pr.MATERIAL_MAP_ROUGHNESS].value = 0.0
car_maps[pr.MATERIAL_MAP_OCCLUSION].value = 1.0
car_maps[pr.MATERIAL_MAP_EMISSION].color = (255, 162, 0, 255)

# Setup materials[0].maps default textures
car_maps[pr.MATERIAL_MAP_ALBEDO].texture = pr.load_texture(str(RESOURCES_OWN / "old_car_d.png"))
car_maps[pr.MATERIAL_MAP_METALNESS].texture = pr.load_texture(str(RESOURCES_OWN / "old_car_mra.png"))
car_maps[pr.MATERIAL_MAP_NORMAL].texture = pr.load_texture(str(RESOURCES_OWN / "old_car_n.png"))
car_maps[pr.MATERIAL_MAP_EMISSION].texture = pr.load_texture(str(RESOURCES / "old_car_e.png"))

# Load floor model mesh and assign material parameters
# NOTE: A basic plane shape can be generated instead of being loaded from a model file
floor = pr.load_model(str(RESOURCES / "models/plane.glb"))

# Assign material shader for our floor model, same PBR shader
floor_material = floor.materials[0]
floor_material.shader = shader

floor_maps = floor_material.maps
floor_maps[pr.MATERIAL_MAP_ALBEDO].color = pr.WHITE
floor_maps[pr.MATERIAL_MAP_METALNESS].value = 0.8
floor_maps[pr.MATERIAL_MAP_ROUGHNESS].value = 0.1
floor_maps[pr.MATERIAL_MAP_OCCLUSION].value = 1.0
floor_maps[pr.MATERIAL_MAP_EMISSION].color = pr.BLACK

floor_maps[pr.MATERIAL_MAP_ALBEDO].texture = pr.load_texture(str(RESOURCES_OWN / "road_a.png"))
floor_maps[pr.MATERIAL_MAP_METALNESS].texture = pr.load_texture(str(RESOURCES_OWN / "road_mra.png"))
floor_maps[pr.MATERIAL_MAP_NORMAL].texture = pr.load_texture(str(RESOURCES_OWN / "road_n.png"))

# Models texture tiling parameter can be stored in the Material struct if required (CURRENTLY NOT USED)
# NOTE: Material.params[4] are available for generic parameters storage (float)
car_texture_tiling = (0.5, 0.5)
floor_texture_tiling = (0.5, 0.5)

# Create some lights
lights = [
    create_light(LIGHT_POINT, (-1.0, 1.0, -2.0), (0.0, 0.0, 0.0), pr.YELLOW, 4.0, shader),
    create_light(LIGHT_POINT, (2.0, 1.0, 1.0), (0.0, 0.0, 0.0), pr.GREEN, 3.3, shader),
    create_light(LIGHT_POINT, (-2.0, 1.0, 1.0), (0.0, 0.0, 0.0), pr.RED, 8.3, shader),
    create_light(LIGHT_POINT, (1.0, 1.0, -2.0), (0.0, 0.0, 0.0), pr.BLUE, 2.0, shader),
]

# Setup material texture maps usage in shader
# NOTE: By default, the texture maps are always used
usage = 1
pr.set_shader_value(shader, pr.get_shader_location(shader, "useTexAlbedo"), usage, pr.SHADER_UNIFORM_INT)
pr.set_shader_value(shader, pr.get_shader_location(shader, "useTexNormal"), usage, pr.SHADER_UNIFORM_INT)
pr.set_shader_value(shader, pr.get_shader_location(shader, "useTexMRA"), usage, pr.SHADER_UNIFORM_INT)
pr.set_shader_value(shader, pr.get_shader_location(shader, "useTexEmissive"), usage, pr.SHADER_UNIFORM_INT)

pr.set_target_fps(60)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Update the shader with the camera view vector (points towards { 0.0f, 0.0f, 0.0f })
    pr.set_shader_value(shader, int(shader.locs[pr.SHADER_LOC_VECTOR_VIEW]), camera.position, pr.SHADER_UNIFORM_VEC3)

    # Check key inputs to enable/disable lights
    for key, i in ((pr.KEY_ONE, 2), (pr.KEY_TWO, 1), (pr.KEY_THREE, 3), (pr.KEY_FOUR, 0)):
        if pr.is_key_pressed(key):
            lights[i].enabled = 1 - lights[i].enabled

    # Update light values on shader (actually, only enable/disable them)
    for light in lights:
        update_light(shader, light)

    pr.begin_drawing()
    pr.clear_background(pr.BLACK)

    pr.begin_mode_3d(camera)

    # Set floor model texture tiling and emissive color parameters on shader
    pr.set_shader_value(shader, texture_tiling_loc, floor_texture_tiling, pr.SHADER_UNIFORM_VEC2)
    floor_emissive_color = pr.color_normalize(floor_maps[pr.MATERIAL_MAP_EMISSION].color)
    pr.set_shader_value(shader, emissive_color_loc, floor_emissive_color, pr.SHADER_UNIFORM_VEC4)

    # Set floor metallic and roughness values
    pr.set_shader_value(shader, metallic_value_loc, floor_maps[pr.MATERIAL_MAP_METALNESS].value,
                        pr.SHADER_UNIFORM_FLOAT)
    pr.set_shader_value(shader, roughness_value_loc, floor_maps[pr.MATERIAL_MAP_ROUGHNESS].value,
                        pr.SHADER_UNIFORM_FLOAT)

    pr.draw_model(floor, (0.0, 0.0, 0.0), 5.0, pr.WHITE)  # Draw floor model

    # Set old car model texture tiling, emissive color and emissive intensity parameters on shader
    pr.set_shader_value(shader, texture_tiling_loc, car_texture_tiling, pr.SHADER_UNIFORM_VEC2)
    car_emissive_color = pr.color_normalize(car_maps[pr.MATERIAL_MAP_EMISSION].color)
    pr.set_shader_value(shader, emissive_color_loc, car_emissive_color, pr.SHADER_UNIFORM_VEC4)
    emissive_intensity = 0.01
    pr.set_shader_value(shader, emissive_intensity_loc, emissive_intensity, pr.SHADER_UNIFORM_FLOAT)

    # Set old car metallic and roughness values
    pr.set_shader_value(shader, metallic_value_loc, car_maps[pr.MATERIAL_MAP_METALNESS].value,
                        pr.SHADER_UNIFORM_FLOAT)
    pr.set_shader_value(shader, roughness_value_loc, car_maps[pr.MATERIAL_MAP_ROUGHNESS].value,
                        pr.SHADER_UNIFORM_FLOAT)

    pr.draw_model(car, (0.0, 0.0, 0.0), 0.25, pr.WHITE)  # Draw car model

    # Draw spheres to show the lights positions
    for light in lights:
        light_color = tuple(int(c * 255) for c in light.color)
        if light.enabled:
            pr.draw_sphere_ex(light.position, 0.2, 8, 8, light_color)
        else:
            pr.draw_sphere_wires(light.position, 0.2, 8, 8, pr.color_alpha(light_color, 0.3))

    pr.end_mode_3d()

    pr.draw_text("Toggle lights: [1][2][3][4]", 10, 40, 20, pr.LIGHTGRAY)

    pr.draw_text("(c) Old Rusty Car model by Renafox (https://skfb.ly/LxRy)", SCREEN_WIDTH - 320, SCREEN_HEIGHT - 20,
                 10, pr.LIGHTGRAY)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
