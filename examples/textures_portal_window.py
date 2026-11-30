"""raylib [textures] example - portal window

Example demonstrates rendering a second scene to a texture and projecting it onto a
quad to create the illusion of a portal window looking into another place. The second
scene is rendered with an off-axis ("oblique frustum") projection matched to the
viewer's actual position relative to the window, so the illusion holds up correctly
as the player moves and looks around, rather than only looking right from one spot

Ported from raylib/examples/textures/textures_portal_window.c (original by PanicTitan, zlib license).
"""
import math

import praylib as pr
from praylib import raymath as rm
from praylib import rlgl


def begin_portal_mode_3d(eye, bottom_left, bottom_right, top_left, near_plane, far_plane):
    """Starts a 3D mode using an off-axis ("oblique frustum") projection, built directly from
    an eye point and 3 corners of a rectangular window, instead of a fovy centered straight
    ahead of the camera. The frustum is allowed to be asymmetric, so perspective lines through
    the window line up correctly from any eye position"""
    right = rm.vector3_normalize(rm.vector3_subtract(bottom_right, bottom_left))
    up = rm.vector3_normalize(rm.vector3_subtract(top_left, bottom_left))
    normal = rm.vector3_normalize(rm.vector3_cross_product(right, up))

    # Vectors from the eye to 3 corners of the window, used to project the window onto
    # the near plane and read off how far it extends left/right/bottom/top of the eye
    to_bl = rm.vector3_subtract(bottom_left, eye)
    to_br = rm.vector3_subtract(bottom_right, eye)
    to_tl = rm.vector3_subtract(top_left, eye)

    dist = max(-rm.vector3_dot_product(to_bl, normal), 0.01)  # Keep the eye from crossing the window plane

    scale = near_plane / dist

    rlgl.draw_render_batch_active()

    rlgl.matrix_mode(rlgl.RL_PROJECTION)
    rlgl.push_matrix()
    rlgl.set_matrix_projection(rm.matrix_frustum(
        rm.vector3_dot_product(right, to_bl) * scale, rm.vector3_dot_product(right, to_br) * scale,
        rm.vector3_dot_product(up, to_bl) * scale, rm.vector3_dot_product(up, to_tl) * scale,
        near_plane, far_plane))

    # View orientation is fixed to the window's own plane (looking straight through it
    # along its normal), NOT aimed at any target
    rlgl.matrix_mode(rlgl.RL_MODELVIEW)
    rlgl.load_identity()
    # C: rlMultMatrixf(MatrixToFloat(lookAt)) (not bound); on the identity it is the same as setting it
    rlgl.set_matrix_modelview(rm.matrix_look_at(eye, rm.vector3_subtract(eye, normal), up))

    rlgl.enable_depth_test()


def end_portal_mode_3d():
    """End portal 3D mode and returns to default 2D orthographic mode"""
    rlgl.draw_render_batch_active()  # Update and draw internal render batch

    rlgl.matrix_mode(rlgl.RL_PROJECTION)  # Switch to projection matrix
    rlgl.pop_matrix()  # Restore previous matrix (projection) from matrix stack

    rlgl.matrix_mode(rlgl.RL_MODELVIEW)  # Switch back to modelview matrix
    rlgl.load_identity()  # Reset current matrix (modelview)

    rlgl.disable_depth_test()  # Disable DEPTH_TEST for 2D


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - portal window")

# Camera to navigate the "real world" (Dimension A)
camera = pr.Camera3D(position=(0, 2.5, 7), target=(0, 1.8, 0), up=(0, 1, 0), fovy=45,
                     projection=pr.CAMERA_PERSPECTIVE)

# The archway opening, in Dimension A world space (used both to draw the frame and
# as the window rectangle the oblique projection is built from)
arch_bottom_left = pr.Vector3(-1.5, 0, 0)
arch_bottom_right = pr.Vector3(1.5, 0, 0)
arch_top_left = pr.Vector3(-1.5, 4, 0)

# The archway sits at portalA and looks out onto portalB, far away in world space.
# Every frame, Dimension B gets rendered to a texture using the same relative eye
# and window position, shifted by the offset between the two portals
portal_a = pr.Vector3(0, 0, 0)
portal_b = pr.Vector3(0, 0, -60)
portal_view = pr.load_render_texture(480, 640)

pr.disable_cursor()  # Lock cursor for first-person free camera controls
pr.set_target_fps(60)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_FREE)
    time = pr.get_time()

    # Eye and window corners, shifted into Dimension B so they match the player's
    # actual position and viewing angle relative to the archway
    offset = portal_b - portal_a
    eye_in_b = camera.position + offset
    bl_in_b = arch_bottom_left + offset
    br_in_b = arch_bottom_right + offset
    tl_in_b = arch_top_left + offset

    # Render Dimension B into an offscreen texture, using an oblique projection so
    # its perspective lines up with the archway exactly as the real camera sees it
    pr.begin_texture_mode(portal_view)
    pr.clear_background((10, 5, 20, 255))

    begin_portal_mode_3d(eye_in_b, bl_in_b, br_in_b, tl_in_b, 0.05, 100.0)

    pr.draw_grid(30, 0.8)

    # Floating pulsing core sphere
    core_pos = portal_b + pr.Vector3(0, 2 + math.sin(time * 2.5) * 0.4, -4)
    pr.draw_sphere(core_pos, 1.2, pr.PURPLE)
    pr.draw_sphere_wires(core_pos, 1.25, 16, 16, pr.MAGENTA)

    # Orbiting cubes
    for i in range(4):
        angle = time * 1.5 + i * (math.pi / 2)
        pos = portal_b + pr.Vector3(math.sin(angle) * 2.5, 2 + math.cos(time * 3 + i) * 0.5,
                                    -4 + math.cos(angle) * 2.5)

        pr.draw_cube(pos, 0.5, 0.5, 0.5, pr.LIME)
        pr.draw_cube_wires(pos, 0.52, 0.52, 0.52, pr.DARKGREEN)

    end_portal_mode_3d()

    pr.end_texture_mode()

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    pr.draw_grid(20, 1.0)

    # Side pillars
    pr.draw_cube((-3.5, 2, 0), 0.8, 4, 0.8, pr.DARKGRAY)
    pr.draw_cube_wires((-3.5, 2, 0), 0.8, 4, 0.8, pr.ORANGE)
    pr.draw_cube((3.5, 2, 0), 0.8, 4, 0.8, pr.DARKGRAY)
    pr.draw_cube_wires((3.5, 2, 0), 0.8, 4, 0.8, pr.ORANGE)

    # Golden archway frame and solid base
    pr.draw_cube_wires((0, 2, 0), 3.2, 4.2, 0.2, pr.GOLD)
    pr.draw_cube((0, 0.05, 0), 3.4, 0.1, 0.6, pr.MAROON)

    # Solid backing wall, only ever seen if looking at the archway from behind
    pr.draw_cube((0, 2, -0.05), 3.1, 4.1, 0.05, pr.MAROON)

    # The portal opening itself: a plain quad textured with the Dimension B
    # render, filling the archway exactly, so nothing "leaks" outside its shape
    rlgl.set_texture(portal_view.texture.id)
    rlgl.begin(rlgl.RL_QUADS)
    rlgl.color4ub(255, 255, 255, 255)
    rlgl.normal3f(0, 0, 1)
    rlgl.tex_coord2f(0, 0)
    rlgl.vertex3f(arch_bottom_left.x, arch_bottom_left.y, arch_bottom_left.z)
    rlgl.tex_coord2f(1, 0)
    rlgl.vertex3f(arch_bottom_right.x, arch_bottom_right.y, arch_bottom_right.z)
    rlgl.tex_coord2f(1, 1)
    rlgl.vertex3f(arch_bottom_right.x, 4, arch_bottom_right.z)
    rlgl.tex_coord2f(0, 1)
    rlgl.vertex3f(arch_top_left.x, arch_top_left.y, arch_top_left.z)
    rlgl.end()
    rlgl.set_texture(0)

    pr.end_mode_3d()

    # HUD overlay
    pr.draw_rectangle(15, 15, 520, 100, pr.fade(pr.BLACK, 0.75))
    pr.draw_rectangle_lines(15, 15, 520, 100, pr.GOLD)
    pr.draw_text("PORTAL WINDOW", 28, 25, 20, pr.GOLD)
    pr.draw_text("Look through the golden arch into Dimension B", 28, 52, 20, pr.RAYWHITE)
    pr.draw_text("Controls: Mouse to look | WASD to move", 28, 80, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
