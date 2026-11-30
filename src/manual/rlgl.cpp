// rlgl functions that need more than the generator's rules.
// The list is MANUAL["rlgl"] in scripts/generate_bindings.py.
// Raw data (`const void *` + size): any buffer (numpy array, bytes, ...) or None.

#include <string>

#include <nanobind/nanobind.h>

extern "C" {
#include "raylib.h"
#include "rlgl.h"
}

namespace nb = nanobind;

namespace
{
    // the bytes of a buffer (None: empty)
    nb::bytes as_bytes(nb::handle data)
    {
        if (data.is_none())
        {
            return nb::bytes("", 0);
        }
        return nb::bytes(nb::module_::import_("builtins").attr("memoryview")(data).attr("tobytes")());
    }

    const void* pointer(nb::handle data, const nb::bytes& bytes)
    {
        return data.is_none() ? nullptr : bytes.c_str();
    }
}  // namespace

void bind_rlgl_manual(nb::module_& m)
{
    // C: rlMultMatrixf(MatrixToFloat(matrix)): here the Matrix itself
    m.def("mult_matrixf", [](const Matrix& mat) {
        const float v[16] = {mat.m0, mat.m1, mat.m2, mat.m3, mat.m4, mat.m5, mat.m6, mat.m7,
                             mat.m8, mat.m9, mat.m10, mat.m11, mat.m12, mat.m13, mat.m14, mat.m15};
        rlMultMatrixf(v);
    }, "Multiply the current matrix by another matrix", nb::arg("matrix"));

    // textures
    m.def("load_texture_cubemap", [](nb::handle data, int size, int format, int mipmap_count) {
        nb::bytes bytes = as_bytes(data);
        return rlLoadTextureCubemap(pointer(data, bytes), size, format, mipmap_count);
    }, "Load texture cubemap data (a buffer with the 6 faces, or None: empty), returns the texture id",
       nb::arg("data").none(), nb::arg("size"), nb::arg("format"), nb::arg("mipmap_count"));
    m.def("load_texture", [](nb::handle data, int width, int height, int format, int mipmap_count) {
        nb::bytes bytes = as_bytes(data);
        return rlLoadTexture(pointer(data, bytes), width, height, format, mipmap_count);
    }, "Load texture data (a buffer, or None: empty, e.g. for a framebuffer), returns the texture id",
       nb::arg("data").none(), nb::arg("width"), nb::arg("height"), nb::arg("format"), nb::arg("mipmap_count"));

    // vertex buffers
    m.def("load_vertex_buffer", [](nb::handle data, bool dynamic) {
        nb::bytes bytes = as_bytes(data);
        return rlLoadVertexBuffer(bytes.c_str(), int(bytes.size()), dynamic);
    }, "Load a vertex buffer object (from a buffer), returns its id", nb::arg("data"), nb::arg("dynamic"));
    m.def("load_vertex_buffer_element", [](nb::handle data, bool dynamic) {
        nb::bytes bytes = as_bytes(data);
        return rlLoadVertexBufferElement(bytes.c_str(), int(bytes.size()), dynamic);
    }, "Load vertex buffer elements object (from a buffer), returns its id", nb::arg("data"), nb::arg("dynamic"));
    m.def("update_vertex_buffer", [](unsigned int buffer_id, nb::handle data, int offset) {
        nb::bytes bytes = as_bytes(data);
        rlUpdateVertexBuffer(buffer_id, bytes.c_str(), int(bytes.size()), offset);
    }, "Update vertex buffer object data on GPU buffer (from a buffer, at a byte offset)",
       nb::arg("buffer_id"), nb::arg("data"), nb::arg("offset") = 0);

    // shaders
    m.def("set_uniform", [](int loc_index, nb::handle value, int uniform_type, int count) {
        nb::bytes bytes = as_bytes(value);
        rlSetUniform(loc_index, bytes.c_str(), uniform_type, count);
    }, "Set shader value uniform (value: a buffer of the uniform type, e.g. a numpy array)",
       nb::arg("loc_index"), nb::arg("value"), nb::arg("uniform_type"), nb::arg("count") = 1);

    // shader storage buffers (compute shaders: OpenGL 4.3, not in browsers)
    m.def("load_shader_buffer", [](unsigned int size, nb::handle data, int usage_hint) {
        nb::bytes bytes = as_bytes(data);
        return rlLoadShaderBuffer(size, pointer(data, bytes), usage_hint);
    }, "Load shader storage buffer object (SSBO) of `size` bytes (data: a buffer or None)",
       nb::arg("size"), nb::arg("data").none(), nb::arg("usage_hint"));
    m.def("update_shader_buffer", [](unsigned int id, nb::handle data, unsigned int offset) {
        nb::bytes bytes = as_bytes(data);
        rlUpdateShaderBuffer(id, bytes.c_str(), static_cast<unsigned int>(bytes.size()), offset);
    }, "Update SSBO buffer data (from a buffer, at a byte offset)",
       nb::arg("id"), nb::arg("data"), nb::arg("offset") = 0);
    m.def("read_shader_buffer", [](unsigned int id, unsigned int count, unsigned int offset) {
        std::string dest(count, '\0');
        rlReadShaderBuffer(id, dest.data(), count, offset);
        return nb::bytes(dest.data(), dest.size());
    }, "Read SSBO buffer data (GPU->CPU): `count` bytes as bytes (numpy.frombuffer for an array)",
       nb::arg("id"), nb::arg("count"), nb::arg("offset") = 0);
}
