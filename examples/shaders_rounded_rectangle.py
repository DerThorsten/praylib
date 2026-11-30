"""raylib [shaders] example - rounded rectangle

Ported from raylib/examples/shaders/shaders_rounded_rectangle.c (original by Anstro Pleuton, zlib license).
"""
from dataclasses import dataclass
from pathlib import Path

import praylib as pr

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450


@dataclass
class RoundedRectangle:
    corner_radius: tuple  # Individual corner radius (top-left, top-right, bottom-left, bottom-right)

    # Shadow variables
    shadow_radius: float
    shadow_offset: tuple
    shadow_scale: float

    # Border variables
    border_thickness: float  # Inner-border thickness

    # Shader locations
    rectangle_loc: int = -1
    radius_loc: int = -1
    color_loc: int = -1
    shadow_radius_loc: int = -1
    shadow_offset_loc: int = -1
    shadow_scale_loc: int = -1
    shadow_color_loc: int = -1
    border_thickness_loc: int = -1
    border_color_loc: int = -1


def create_rounded_rectangle(corner_radius, shadow_radius, shadow_offset, shadow_scale, border_thickness, shader):
    """Create a rounded rectangle and set uniform locations."""
    rec = RoundedRectangle(corner_radius, shadow_radius, shadow_offset, shadow_scale, border_thickness)

    # Get shader uniform locations
    rec.rectangle_loc = pr.get_shader_location(shader, "rectangle")
    rec.radius_loc = pr.get_shader_location(shader, "radius")
    rec.color_loc = pr.get_shader_location(shader, "color")
    rec.shadow_radius_loc = pr.get_shader_location(shader, "shadowRadius")
    rec.shadow_offset_loc = pr.get_shader_location(shader, "shadowOffset")
    rec.shadow_scale_loc = pr.get_shader_location(shader, "shadowScale")
    rec.shadow_color_loc = pr.get_shader_location(shader, "shadowColor")
    rec.border_thickness_loc = pr.get_shader_location(shader, "borderThickness")
    rec.border_color_loc = pr.get_shader_location(shader, "borderColor")

    update_rounded_rectangle(rec, shader)
    return rec


def update_rounded_rectangle(rec, shader):
    """Update rounded rectangle uniforms."""
    pr.set_shader_value(shader, rec.radius_loc, rec.corner_radius, pr.SHADER_UNIFORM_VEC4)
    pr.set_shader_value(shader, rec.shadow_radius_loc, rec.shadow_radius, pr.SHADER_UNIFORM_FLOAT)
    pr.set_shader_value(shader, rec.shadow_offset_loc, rec.shadow_offset, pr.SHADER_UNIFORM_VEC2)
    pr.set_shader_value(shader, rec.shadow_scale_loc, rec.shadow_scale, pr.SHADER_UNIFORM_FLOAT)
    pr.set_shader_value(shader, rec.border_thickness_loc, rec.border_thickness, pr.SHADER_UNIFORM_FLOAT)


def normalized(color):
    return [c / 255.0 for c in color]


pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - rounded rectangle")

# Load the shader
shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/base.vs"),
                        str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/rounded_rectangle.fs"))

# Create a rounded rectangle
rounded_rectangle = create_rounded_rectangle(
    (5.0, 10.0, 15.0, 20.0),  # Corner radius
    20.0,                     # Shadow radius
    (0.0, -5.0),              # Shadow offset
    0.95,                     # Shadow scale
    5.0,                      # Border thickness
    shader,                   # Shader
)

# Update shader uniforms
update_rounded_rectangle(rounded_rectangle, shader)

RECTANGLE_COLOR = normalized(pr.BLUE)
SHADOW_COLOR = normalized(pr.DARKBLUE)
BORDER_COLOR = normalized(pr.SKYBLUE)
NONE = (0.0, 0.0, 0.0, 0.0)

pr.set_target_fps(60)


def draw_shader_rectangle(x, y, width, height, margin, label, color, shadow_color, border_color):
    """Draw the frame and label of a rectangle, then the rectangle itself with the shader."""
    pr.draw_rectangle_lines(x - margin, y - margin, width + 2 * margin, height + 2 * margin, pr.DARKGRAY)
    pr.draw_text(label, x - margin, y - margin - 15, 10, pr.DARKGRAY)

    # Flip Y axis to match shader coordinate system
    y = SCREEN_HEIGHT - y - height
    pr.set_shader_value(shader, rounded_rectangle.rectangle_loc, (x, y, width, height), pr.SHADER_UNIFORM_VEC4)

    pr.set_shader_value(shader, rounded_rectangle.color_loc, color, pr.SHADER_UNIFORM_VEC4)
    pr.set_shader_value(shader, rounded_rectangle.shadow_color_loc, shadow_color, pr.SHADER_UNIFORM_VEC4)
    pr.set_shader_value(shader, rounded_rectangle.border_color_loc, border_color, pr.SHADER_UNIFORM_VEC4)

    pr.begin_shader_mode(shader)
    pr.draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, pr.WHITE)
    pr.end_shader_mode()


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw rectangle box with rounded corners using shader (only rectangle color)
    draw_shader_rectangle(50, 70, 110, 60, 20, "Rounded rectangle", RECTANGLE_COLOR, NONE, NONE)

    # Draw rectangle shadow using shader (only shadow color)
    draw_shader_rectangle(50, 200, 110, 60, 20, "Rounded rectangle shadow", NONE, SHADOW_COLOR, NONE)

    # Draw rectangle's border using shader (only border color)
    draw_shader_rectangle(50, 330, 110, 60, 20, "Rounded rectangle border", NONE, NONE, BORDER_COLOR)

    # Draw one more rectangle with all three colors
    draw_shader_rectangle(240, 80, 500, 300, 30, "Rectangle with all three combined",
                          RECTANGLE_COLOR, SHADOW_COLOR, BORDER_COLOR)

    pr.draw_text("(c) Rounded rectangle SDF by Iñigo Quilez. MIT License.", SCREEN_WIDTH - 300, SCREEN_HEIGHT - 20, 10,
                 pr.BLACK)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
