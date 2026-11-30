from pathlib import Path

import numpy as np
import pytest

import praylib as pr
from praylib import gui, raymath


def test_import():
    assert not pr.is_web()


def test_structs():
    v = pr.Vector2(3, 4)
    assert (v.x, v.y) == (3, 4)
    assert tuple(v) == (3, 4)
    assert v == pr.Vector2(3, 4)
    assert repr(v) == "Vector2(x=3.0, y=4.0)"
    assert pr.Vector2() == pr.Vector2(0, 0)
    camera = pr.Camera2D(target=(1, 2), zoom=1)
    assert tuple(camera.target) == (1, 2) and camera.zoom == 1
    assert pr.Texture2D is pr.Texture


def test_constants():
    assert tuple(pr.RED) == (230, 41, 55, 255)
    assert pr.KEY_A == 65 and pr.KeyboardKey.KEY_A == 65
    assert pr.FLAG_WINDOW_RESIZABLE | pr.FLAG_VSYNC_HINT == 4 | 64
    assert pr.MOUSE_LEFT_BUTTON == pr.MOUSE_BUTTON_LEFT
    assert pr.DEG2RAD == pytest.approx(np.pi / 180)
    assert pr.RAYLIB_VERSION == "6.2"


def test_image_in_place_and_colors():
    image = pr.gen_image_color(8, 4, pr.RED)
    pr.image_resize(image, 4, 2)  # Image *: changed in place
    assert (image.width, image.height) == (4, 2)
    colors = pr.load_image_colors(image)
    assert colors.shape == (2, 4, 4) and colors.dtype == np.uint8
    assert tuple(colors[0, 0]) == (230, 41, 55, 255)
    pr.unload_image(image)


def test_arrays():
    # a polygon as a list of tuples or a numpy array (const Vector2 *points + count)
    square = [(0, 0), (2, 0), (2, 2), (0, 2)]
    assert pr.check_collision_point_poly((1, 1), square)
    assert not pr.check_collision_point_poly((3, 1), np.array(square, dtype=np.float32))
    assert pr.check_collision_point_poly((1, 1), np.array(square, dtype=np.float64))


def test_out_values():
    codepoint, size = pr.get_codepoint("é", 0)
    assert (codepoint, size) == (233, 2)


def test_raymath():
    assert raymath.vector2_add((1, 2), (3, 4)) == pr.Vector2(4, 6)
    assert raymath.vector2_length((3, 4)) == 5
    m = raymath.matrix_translate(1, 2, 3)
    assert raymath.vector3_transform((0, 0, 0), m) == pr.Vector3(1, 2, 3)


def test_methods_and_operators():
    v = pr.Vector2(3, 4)
    assert v.length() == 5
    assert v.normalize().length() == pytest.approx(1)
    assert v + (1, 1) == pr.Vector2(4, 5)
    assert v - pr.Vector2(1, 1) == pr.Vector2(2, 3)
    assert v * 2 == pr.Vector2(6, 8)
    assert -v == pr.Vector2(-3, -4)
    assert pr.Vector3(1, 0, 0).cross_product((0, 1, 0)) == pr.Vector3(0, 0, 1)
    m = raymath.matrix_translate(1, 2, 3)
    assert (m @ raymath.matrix_identity()) == m
    assert m.transpose().transpose() == m


def test_rlgl_defines_and_rcamera():
    from praylib import rlgl

    assert (rlgl.RL_LINES, rlgl.RL_TRIANGLES, rlgl.RL_QUADS) == (1, 4, 7)
    assert rlgl.RL_SRC_ALPHA == 0x0302
    camera = pr.Camera3D(position=(0, 0, 10), target=(0, 0, 0), up=(0, 1, 0), fovy=45)
    assert pr.get_camera_forward(camera) == pr.Vector3(0, 0, -1)
    pr.camera_yaw(camera, 0.5, False)  # Camera *: changed in place
    assert pr.get_camera_forward(camera) != pr.Vector3(0, 0, -1)


def test_pointer_fields():
    # NULL pointers are None (loaded data: numpy views / lists of references)
    assert pr.Shader().locs is None
    assert pr.Model().materials is None and pr.Model().meshes is None
    assert pr.Mesh().vertices is None and pr.Material().maps is None
    assert callable(pr.load_model_animations) and callable(pr.load_image_anim)


EXAMPLE_RESOURCES = Path(__file__).parent.parent / "examples" / "resources"


def test_mesh_arrays_settable():
    mesh = pr.Mesh()
    assert mesh.vertices is None
    mesh.vertices = [(0, 0, 0), (1, 0, 0), (0, 1, 0)]
    mesh.colors = np.full((3, 4), 255)
    assert mesh.vertex_count == 3 and mesh.triangle_count == 1
    assert mesh.vertices.dtype == np.float32 and mesh.vertices[1, 0] == 1
    assert mesh.colors.dtype == np.uint8 and mesh.colors.shape == (3, 4)
    mesh.indices = [(0, 1, 2), (2, 1, 0)]
    assert mesh.triangle_count == 2 and mesh.indices.dtype == np.uint16
    mesh.colors = None
    assert mesh.colors is None


def test_font_data_and_atlas():
    data = (EXAMPLE_RESOURCES / "text" / "pixantiqua.ttf").read_bytes()
    glyphs = pr.load_font_data(data, 16, None, pr.FONT_DEFAULT, 95)
    assert len(glyphs) == 95 and glyphs[33].value == ord("A")
    atlas, recs = pr.gen_image_font_atlas(glyphs, 16, 4, 0)
    assert atlas.width > 0 and len(recs) == 95
    font = pr.Font()
    font.base_size = 16
    font.glyphs = glyphs
    font.recs = recs
    assert font.glyph_count == 95 and font.glyphs[33].value == ord("A")


def test_animation_poses():
    anims = pr.load_model_animations(str(EXAMPLE_RESOURCES / "models" / "models" / "iqm" / "guyanim.iqm"))
    poses = anims[0].keyframe_poses
    assert len(poses) == anims[0].keyframe_count and len(poses[0]) == anims[0].bone_count
    assert isinstance(poses[0][0], pr.Transform)
    pr.unload_model_animations(anims)


def test_hdr_images():
    # a 1x1 Radiance image, RGBE (128, 64, 32, 129) = (1.0, 0.5, 0.25)
    data = b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y 1 +X 1\n\x80\x40\x20\x81"
    image = pr.load_image_from_memory(".hdr", data)
    assert (image.width, image.height) == (1, 1)
    assert image.format == pr.PIXELFORMAT_UNCOMPRESSED_R32G32B32
    assert pr.image_data(image).view(np.float32).ravel().tolist() == [1.0, 0.5, 0.25]


def test_matrix_rows_are_field_order():
    # model.bone_matrices rows (16 floats, memory order) take list(matrix)
    m = pr.Matrix(*range(16))
    assert list(m) == [float(v) for v in range(16)]
    assert pr.Model().bone_matrices is None and pr.Model().current_pose is None


def test_gui_is_there():
    assert gui.STATE_NORMAL == 0
    assert callable(gui.button) and callable(gui.check_box) and callable(gui.text_box)


def test_none_strings():
    # const char * may be None (NULL), as in C: no window needed for these
    assert pr.get_codepoint_count(None) == 0
    assert gui.icon_text(gui.ICON_NONE, None) is not None


def test_load_codepoints():
    assert pr.load_codepoints("aé") == [97, 233]
