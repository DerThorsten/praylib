// raylib functions that need more than the generator's rules: raw buffers (numpy /
// bytes), C arrays returned by raylib (copied, then unloaded), shader uniforms.
// The list is MANUAL["raylib"] in scripts/generate_bindings.py.

#include <algorithm>
#include <initializer_list>
#include <optional>
#include <stdexcept>
#include <string>
#include <vector>

#include <nanobind/nanobind.h>
#include <nanobind/ndarray.h>
#include <nanobind/stl/optional.h>
#include <nanobind/stl/string.h>
#include <nanobind/stl/vector.h>

extern "C" {
#include "raylib.h"
}
#include "helpers.hpp"

namespace nb = nanobind;

namespace
{
    using Bytes = nb::ndarray<const uint8_t, nb::c_contig, nb::device::cpu>;

    // a numpy array owning a copy of `count` T's (shape `shape`)
    template <class T>
    nb::ndarray<nb::numpy, T> copy_array(const T* data, std::initializer_list<size_t> shape)
    {
        size_t count = 1;
        for (size_t s : shape) count *= s;
        T* copy = new T[count];
        std::copy(data, data + count, copy);
        nb::capsule owner(copy, [](void* p) noexcept { delete[] static_cast<T*>(p); });
        return nb::ndarray<nb::numpy, T>(copy, shape.size(), shape.begin(), owner);
    }

    std::vector<std::string> paths(FilePathList list)
    {
        std::vector<std::string> result(list.paths, list.paths + list.count);
        return result;
    }

    // the bytes of any c-contiguous buffer (numpy array, bytes, bytearray, ...)
    nb::bytes as_bytes(nb::handle data)
    {
        return nb::bytes(nb::module_::import_("builtins").attr("memoryview")(data).attr("tobytes")());
    }

    // a uniform value as the C type of `uniform_type`: a number or a sequence
    template <class T>
    std::vector<T> uniform_values(nb::handle value)
    {
        std::vector<T> values;
        if (nb::isinstance<nb::float_>(value) || nb::isinstance<nb::int_>(value))
        {
            values.push_back(nb::cast<T>(value));
            return values;
        }
        // nested sequences / arrays (set_shader_value_v): flattened
        nb::object flat = nb::module_::import_("numpy").attr("ravel")(value);
        for (nb::handle item : flat)
        {
            values.push_back(nb::cast<T>(item));
        }
        return values;
    }

    void set_shader_value(Shader shader, int loc, nb::handle value, int type, int count)
    {
        switch (type)
        {
            case SHADER_UNIFORM_FLOAT:
            case SHADER_UNIFORM_VEC2:
            case SHADER_UNIFORM_VEC3:
            case SHADER_UNIFORM_VEC4:
            {
                auto values = nb::isinstance<Vector2>(value) || nb::isinstance<Vector3>(value) || nb::isinstance<Vector4>(value)
                                  ? uniform_values<float>(nb::module_::import_("builtins").attr("tuple")(value))
                                  : uniform_values<float>(value);
                SetShaderValueV(shader, loc, values.data(), type, count < 0 ? 1 : count);
                return;
            }
            case SHADER_UNIFORM_INT:
            case SHADER_UNIFORM_IVEC2:
            case SHADER_UNIFORM_IVEC3:
            case SHADER_UNIFORM_IVEC4:
            case SHADER_UNIFORM_SAMPLER2D:
            {
                auto values = uniform_values<int>(value);
                SetShaderValueV(shader, loc, values.data(), type, count < 0 ? 1 : count);
                return;
            }
            case SHADER_UNIFORM_UINT:
            case SHADER_UNIFORM_UIVEC2:
            case SHADER_UNIFORM_UIVEC3:
            case SHADER_UNIFORM_UIVEC4:
            {
                auto values = uniform_values<unsigned int>(value);
                SetShaderValueV(shader, loc, values.data(), type, count < 0 ? 1 : count);
                return;
            }
            default:
                throw std::invalid_argument("unknown shader uniform type " + std::to_string(type));
        }
    }
}  // namespace

void bind_raylib_manual(nb::module_& m)
{
    m.def("set_shader_value", [](Shader shader, int loc_index, nb::handle value, int uniform_type) {
        set_shader_value(shader, loc_index, value, uniform_type, -1);
    }, "Set shader uniform value: a number, a Vector2/3/4 or a sequence",
       nb::arg("shader"), nb::arg("loc_index"), nb::arg("value"), nb::arg("uniform_type"));
    m.def("set_shader_value_v", [](Shader shader, int loc_index, nb::handle value, int uniform_type, int count) {
        set_shader_value(shader, loc_index, value, uniform_type, count);
    }, "Set shader uniform value vector: `count` values, a (nested) sequence or array",
       nb::arg("shader"), nb::arg("loc_index"), nb::arg("value"), nb::arg("uniform_type"), nb::arg("count"));

    m.def("trace_log", [](int log_level, const char* text) { TraceLog(log_level, "%s", text); },
          "Show trace log messages (LOG_DEBUG, LOG_INFO, LOG_WARNING, LOG_ERROR...)",
          nb::arg("log_level"), nb::arg("text"));

    m.def("set_window_icons", [](std::vector<Image> images) {
        SetWindowIcons(images.data(), static_cast<int>(images.size()));
    }, "Set icon for window (multiple images, RGBA 32bit)", nb::arg("images"));

    // images
    m.def("load_image_colors", [](Image image) {
        Color* colors = LoadImageColors(image);
        auto array = copy_array(reinterpret_cast<unsigned char*>(colors),
                                {size_t(image.height), size_t(image.width), size_t(4)});
        UnloadImageColors(colors);
        return array;
    }, "Load the color data of an image: a uint8 array (height, width, 4), RGBA", nb::arg("image"));
    m.def("load_image_palette", [](Image image, int max_palette_size) {
        int count = 0;
        Color* colors = LoadImagePalette(image, max_palette_size, &count);
        std::vector<Color> result(colors, colors + count);
        UnloadImagePalette(colors);
        return result;
    }, "Load the colors palette of an image (list of Color)", nb::arg("image"), nb::arg("max_palette_size"));
    m.def("load_image_from_memory", [](const char* file_type, nb::bytes data) {
        return LoadImageFromMemory(file_type, reinterpret_cast<const unsigned char*>(data.c_str()), int(data.size()));
    }, "Load image from memory buffer (bytes), file_type refers to extension: i.e. '.png'",
       nb::arg("file_type"), nb::arg("data"));
    m.def("export_image_to_memory", [](Image image, const char* file_type) {
        int size = 0;
        unsigned char* data = ExportImageToMemory(image, file_type, &size);
        nb::bytes result(data, size);
        MemFree(data);
        return result;
    }, "Export image to memory buffer (bytes)", nb::arg("image"), nb::arg("file_type"));
    m.def("image_kernel_convolution", [](Image* image, praylib::Array<float> kernel) {
        ImageKernelConvolution(image, kernel.data(), kernel.count());
    }, "Apply custom square convolution kernel to image", nb::arg("image"), nb::arg("kernel"));

    // textures: the pixels as an array (or any buffer) in the texture's format
    m.def("update_texture", [](Texture2D texture, nb::handle pixels) {
        nb::bytes data = as_bytes(pixels);
        UpdateTexture(texture, data.c_str());
    }, "Update GPU texture with new data (a buffer filling the texture, e.g. uint8 (h, w, 4))",
       nb::arg("texture"), nb::arg("pixels"));
    m.def("update_texture_rec", [](Texture2D texture, Rectangle rec, nb::handle pixels) {
        nb::bytes data = as_bytes(pixels);
        UpdateTextureRec(texture, rec, data.c_str());
    }, "Update GPU texture rectangle with new data", nb::arg("texture"), nb::arg("rec"), nb::arg("pixels"));

    // fonts: codepoints None -> the default character set
    m.def("load_font_ex", [](const char* file_name, int font_size, std::optional<std::vector<int>> codepoints) {
        if (!codepoints) return LoadFontEx(file_name, font_size, nullptr, 0);
        return LoadFontEx(file_name, font_size, codepoints->data(), int(codepoints->size()));
    }, "Load font from file with defined codepoints (None: the default set) and size in pixels",
       nb::arg("file_name"), nb::arg("font_size"), nb::arg("codepoints").none() = nb::none());
    m.def("load_font_from_memory", [](const char* file_type, nb::bytes data, int font_size, std::optional<std::vector<int>> codepoints) {
        auto bytes = reinterpret_cast<const unsigned char*>(data.c_str());
        if (!codepoints) return LoadFontFromMemory(file_type, bytes, int(data.size()), font_size, nullptr, 0);
        return LoadFontFromMemory(file_type, bytes, int(data.size()), font_size, codepoints->data(), int(codepoints->size()));
    }, "Load font from memory buffer (bytes), file_type refers to extension: i.e. '.ttf'",
       nb::arg("file_type"), nb::arg("data"), nb::arg("font_size"), nb::arg("codepoints").none() = nb::none());
    m.def("load_codepoints", [](const char* text) {
        int count = 0;
        int* codepoints = LoadCodepoints(text, &count);
        std::vector<int> result(codepoints, codepoints + count);
        UnloadCodepoints(codepoints);
        return result;
    }, "Load all codepoints from a UTF-8 text string (list of int)", nb::arg("text"));

    // files
    m.def("load_directory_files", [](const char* dir_path) {
        FilePathList list = LoadDirectoryFiles(dir_path);
        auto result = paths(list);
        UnloadDirectoryFiles(list);
        return result;
    }, "Load directory filepaths (list of str)", nb::arg("dir_path"));
    m.def("load_directory_files_ex", [](const char* base_path, praylib::CString filter, bool scan_subdirs) {
        FilePathList list = LoadDirectoryFilesEx(base_path, filter, scan_subdirs);
        auto result = paths(list);
        UnloadDirectoryFiles(list);
        return result;
    }, "Load directory filepaths with extension filtering and subdir scan (list of str)",
       nb::arg("base_path"), nb::arg("filter").none(), nb::arg("scan_subdirs"));
    m.def("load_dropped_files", []() {
        FilePathList list = LoadDroppedFiles();
        auto result = paths(list);
        UnloadDroppedFiles(list);
        return result;
    }, "Load dropped filepaths (list of str)");

    // audio
    m.def("load_wave_from_memory", [](const char* file_type, nb::bytes data) {
        return LoadWaveFromMemory(file_type, reinterpret_cast<const unsigned char*>(data.c_str()), int(data.size()));
    }, "Load wave from memory buffer (bytes), file_type refers to extension: i.e. '.wav'",
       nb::arg("file_type"), nb::arg("data"));
    m.def("load_wave_samples", [](Wave wave) {
        float* samples = LoadWaveSamples(wave);
        auto array = copy_array(samples, {size_t(wave.frameCount), size_t(wave.channels)});
        UnloadWaveSamples(samples);
        return array;
    }, "Load samples data from wave as a float32 array (frames, channels)", nb::arg("wave"));
    m.def("update_sound", [](Sound sound, nb::handle data, int frame_count) {
        nb::bytes bytes = as_bytes(data);
        UpdateSound(sound, bytes.c_str(), frame_count);
    }, "Update sound buffer with new data (a buffer in the sound's format)",
       nb::arg("sound"), nb::arg("data"), nb::arg("frame_count"));
    m.def("update_audio_stream", [](AudioStream stream, nb::handle data, int frame_count) {
        nb::bytes bytes = as_bytes(data);
        UpdateAudioStream(stream, bytes.c_str(), frame_count);
    }, "Update audio stream buffers with data (a buffer in the stream's format)",
       nb::arg("stream"), nb::arg("data"), nb::arg("frame_count"));

    // meshes
    m.def("update_mesh_buffer", [](Mesh mesh, int index, nb::handle data, int offset) {
        nb::bytes bytes = as_bytes(data);
        UpdateMeshBuffer(mesh, index, bytes.c_str(), int(bytes.size()), offset);
    }, "Update mesh vertex data in GPU for a specific buffer index",
       nb::arg("mesh"), nb::arg("index"), nb::arg("data"), nb::arg("offset") = 0);
}
