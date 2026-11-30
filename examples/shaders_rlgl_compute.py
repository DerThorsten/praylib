"""raylib [shaders] example - rlgl compute

Ported from raylib/examples/shaders/shaders_rlgl_compute.c (original by Teddy Astie, zlib license).

Game of life with compute shaders: needs OpenGL 4.3 (raylib built with
GRAPHICS_API_OPENGL_43). Not available in the browser (WebGL2) nor on macOS
(OpenGL 4.1 at most): a message is shown instead.
"""
from pathlib import Path

import numpy as np

import praylib as pr
from praylib import rlgl

RESOURCES = Path(__file__).parent / "resources" / "shaders"

# IMPORTANT: This must match gol*.glsl GOL_WIDTH constant
# This must be a multiple of 16 (check golLogic compute dispatch)
GOL_WIDTH = 768

# Maximum amount of queued draw commands (squares draw from mouse down events)
MAX_BUFFERED_TRANSFERTS = 48

SCREEN_WIDTH, SCREEN_HEIGHT = GOL_WIDTH, GOL_WIDTH


class GameOfLife:
    def __init__(self):
        self.resolution = (float(SCREEN_WIDTH), float(SCREEN_HEIGHT))
        self.brush_size = 8

        # Game of Life logic compute shader
        gol_logic_code = (RESOURCES / "shaders/glsl430/gol.glsl").read_text()
        gol_logic_shader = rlgl.load_shader(gol_logic_code, rlgl.RL_COMPUTE_SHADER)
        self.gol_logic_program = rlgl.load_shader_program_compute(gol_logic_shader)

        # Game of Life logic render shader
        self.gol_render_shader = pr.load_shader(None, str(RESOURCES / "shaders/glsl430/gol_render.glsl"))
        self.res_uniform_loc = pr.get_shader_location(self.gol_render_shader, "resolution")

        # Game of Life transfert shader (CPU<->GPU download and upload)
        gol_transfert_code = (RESOURCES / "shaders/glsl430/gol_transfert.glsl").read_text()
        gol_transfert_shader = rlgl.load_shader(gol_transfert_code, rlgl.RL_COMPUTE_SHADER)
        self.gol_transfert_program = rlgl.load_shader_program_compute(gol_transfert_shader)

        # Game Of Life Update Commands SSBO: uint count, then commands of (x, y, w, enabled) uints
        self.transfert_buffer = np.zeros(1 + 4 * MAX_BUFFERED_TRANSFERTS, dtype=np.uint32)
        self.commands = self.transfert_buffer[1:].reshape(MAX_BUFFERED_TRANSFERTS, 4)

        # Load shader storage buffer object (SSBO), id returned
        self.ssbo_a = rlgl.load_shader_buffer(GOL_WIDTH * GOL_WIDTH * 4, None, rlgl.RL_DYNAMIC_COPY)
        self.ssbo_b = rlgl.load_shader_buffer(GOL_WIDTH * GOL_WIDTH * 4, None, rlgl.RL_DYNAMIC_COPY)
        self.ssbo_transfert = rlgl.load_shader_buffer(self.transfert_buffer.nbytes, None, rlgl.RL_DYNAMIC_COPY)

        # Create a white texture of the size of the window to update
        # each pixel of the window using the fragment shader: gol_render_shader
        white_image = pr.gen_image_color(GOL_WIDTH, GOL_WIDTH, pr.WHITE)
        self.white_tex = pr.load_texture_from_image(white_image)
        pr.unload_image(white_image)

    def frame(self, dt):
        self.brush_size += int(pr.get_mouse_wheel_move())
        brush_size = self.brush_size

        count = int(self.transfert_buffer[0])
        if ((pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT) or pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT))
                and count < MAX_BUFFERED_TRANSFERTS):
            # Buffer a new command (unsigned as in C: negative coordinates wrap around, outside the grid)
            self.commands[count] = [(pr.get_mouse_x() - brush_size // 2) & 0xFFFFFFFF,
                                    (pr.get_mouse_y() - brush_size // 2) & 0xFFFFFFFF,
                                    brush_size,
                                    int(pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT))]
            self.transfert_buffer[0] = count + 1
        elif count > 0:  # Process transfert buffer
            # Send SSBO buffer to GPU
            rlgl.update_shader_buffer(self.ssbo_transfert, self.transfert_buffer, 0)

            # Process SSBO commands on GPU
            rlgl.enable_shader(self.gol_transfert_program)
            rlgl.bind_shader_buffer(self.ssbo_a, 1)
            rlgl.bind_shader_buffer(self.ssbo_transfert, 3)
            rlgl.compute_shader_dispatch(count, 1, 1)  # Each GPU unit will process a command!
            rlgl.disable_shader()

            self.transfert_buffer[0] = 0
        else:
            # Process game of life logic
            rlgl.enable_shader(self.gol_logic_program)
            rlgl.bind_shader_buffer(self.ssbo_a, 1)
            rlgl.bind_shader_buffer(self.ssbo_b, 2)
            rlgl.compute_shader_dispatch(GOL_WIDTH // 16, GOL_WIDTH // 16, 1)
            rlgl.disable_shader()

            # ssbo_a <-> ssbo_b
            self.ssbo_a, self.ssbo_b = self.ssbo_b, self.ssbo_a

        rlgl.bind_shader_buffer(self.ssbo_a, 1)
        pr.set_shader_value(self.gol_render_shader, self.res_uniform_loc, self.resolution, pr.SHADER_UNIFORM_VEC2)

        pr.begin_drawing()
        pr.clear_background(pr.BLANK)

        pr.begin_shader_mode(self.gol_render_shader)
        pr.draw_texture(self.white_tex, 0, 0, pr.WHITE)
        pr.end_shader_mode()

        pr.draw_rectangle_lines(pr.get_mouse_x() - brush_size // 2, pr.get_mouse_y() - brush_size // 2,
                                brush_size, brush_size, pr.RED)

        pr.draw_text("Use Mouse wheel to increase/decrease brush size", 10, 10, 20, pr.WHITE)
        pr.draw_fps(pr.get_screen_width() - 100, 10)
        pr.end_drawing()


def frame_unsupported(dt):
    """Without OpenGL 4.3: a message instead of the game of life."""
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    message = "Compute shaders need OpenGL 4.3"
    pr.draw_text(message, (SCREEN_WIDTH - pr.measure_text(message, 30)) // 2, SCREEN_HEIGHT // 2 - 40, 30, pr.MAROON)
    detail = "not available here (browser: WebGL2, macOS: OpenGL 4.1)"
    pr.draw_text(detail, (SCREEN_WIDTH - pr.measure_text(detail, 20)) // 2, SCREEN_HEIGHT // 2 + 10, 20, pr.DARKGRAY)
    pr.end_drawing()


pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - rlgl compute")

if rlgl.get_version() == rlgl.RL_OPENGL_43:
    game = GameOfLife()
    pr.set_target_fps(0)  # Set our game to run with an uncapped framerate
    pr.set_main_loop_callback(game.frame)
else:
    pr.set_target_fps(60)
    pr.set_main_loop_callback(frame_unsupported)
