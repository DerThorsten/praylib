// raylib functions that need more than the generator's rules: raw buffers (numpy /
// bytes), C arrays returned by raylib (copied, then unloaded), shader uniforms.
// The list is MANUAL["raylib"] in scripts/generate_bindings.py.

#include <algorithm>
#include <array>
#include <cstdarg>
#include <cstdio>
#include <initializer_list>
#include <utility>
#include <optional>
#include <stdexcept>
#include <string>
#include <vector>

#include <nanobind/nanobind.h>
#include <nanobind/ndarray.h>
#include <nanobind/stl/optional.h>
#include <nanobind/stl/string.h>
#include <nanobind/stl/tuple.h>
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

    // a uniform value as the C type of `uniform_type`: a number, or a (nested)
    // iterable of numbers (tuple, list, Vector2/3/4, numpy array), flattened
    template <class T>
    void flatten(nb::handle value, std::vector<T>& values)
    {
        if (nb::isinstance<nb::float_>(value) || nb::isinstance<nb::int_>(value) || nb::isinstance<nb::bool_>(value)
            || !nb::hasattr(value, "__iter__"))
        {
            values.push_back(nb::cast<T>(value));  // (also numpy scalars)
            return;
        }
        for (nb::handle item : value)
        {
            flatten(item, values);
        }
    }

    template <class T>
    std::vector<T> uniform_values(nb::handle value)
    {
        std::vector<T> values;
        flatten(value, values);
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
                auto values = uniform_values<float>(value);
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

    // python audio callbacks / processors. raylib's AudioCallback has no user data:
    // a fixed set of C functions (trampolines), each with a slot holding the python
    // function and the layout of the buffer it gets (a numpy view, valid during the
    // call only). Natively they run on the audio thread, under raudio's lock: they
    // take the GIL, so every audio function releases it (generate_bindings.py).
    enum class AudioKind { free, callback, processor, mixed };

    struct AudioSlot
    {
        AudioKind kind = AudioKind::free;
        AudioStream stream{};  // (callback / processor)
        PyObject* fn = nullptr;
        int channels = 2;
        int sample_size = 32;
    };

    constexpr size_t AUDIO_SLOTS = 16;
    AudioSlot audio_slots[AUDIO_SLOTS];

    template <class T>
    nb::object view(void* data, unsigned int frames, int channels)
    {
        size_t shape[2] = {frames, size_t(channels)};
        return nb::cast(nb::ndarray<nb::numpy, T>(static_cast<T*>(data), 2, shape, nb::handle()),
                        nb::rv_policy::reference);
    }

    template <size_t N>
    void audio_trampoline(void* data, unsigned int frames)
    {
        nb::gil_scoped_acquire gil;
        AudioSlot& slot = audio_slots[N];
        if (slot.fn == nullptr)
        {
            return;
        }
        try
        {
            nb::object buffer = slot.sample_size == 8    ? view<uint8_t>(data, frames, slot.channels)
                                : slot.sample_size == 16 ? view<int16_t>(data, frames, slot.channels)
                                                         : view<float>(data, frames, slot.channels);
            nb::handle(slot.fn)(buffer);
        }
        catch (nb::python_error& e)
        {
            e.discard_as_unraisable(slot.fn);
        }
    }

    template <size_t... I>
    constexpr std::array<AudioCallback, sizeof...(I)> make_trampolines(std::index_sequence<I...>)
    {
        return {audio_trampoline<I>...};
    }

    constexpr auto trampolines = make_trampolines(std::make_index_sequence<AUDIO_SLOTS>{});

    size_t find_slot(AudioKind kind, rAudioBuffer* stream, nb::handle fn)
    {
        for (size_t i = 0; i < AUDIO_SLOTS; i++)
        {
            const AudioSlot& slot = audio_slots[i];
            if (slot.kind == kind && slot.stream.buffer == stream && (!fn.is_valid() || slot.fn == fn.ptr()))
            {
                return i;
            }
        }
        return AUDIO_SLOTS;
    }

    // a free slot filled (before raylib may call it)
    size_t new_slot(AudioKind kind, AudioStream stream, nb::handle fn, int channels, int sample_size)
    {
        size_t i = find_slot(AudioKind::free, nullptr, nb::handle());
        if (i == AUDIO_SLOTS)
        {
            throw std::runtime_error("too many audio callbacks / processors (at most 16)");
        }
        audio_slots[i] = {kind, stream, fn.inc_ref().ptr(), channels, sample_size};
        return i;
    }

    // (after raylib stopped calling it)
    void free_slot(size_t i)
    {
        nb::handle(audio_slots[i].fn).dec_ref();
        audio_slots[i] = {};
    }

    // raylib calls without the GIL (they take raudio's lock)
    template <class F>
    void without_gil(F f)
    {
        nb::gil_scoped_release release;
        f();
    }

    void set_audio_stream_callback(AudioStream stream, nb::handle callback)
    {
        size_t i = find_slot(AudioKind::callback, stream.buffer, nb::handle());
        if (i < AUDIO_SLOTS)
        {
            without_gil([&] { SetAudioStreamCallback(stream, nullptr); });
            free_slot(i);
        }
        if (!callback.is_none())
        {
            i = new_slot(AudioKind::callback, stream, callback, int(stream.channels), int(stream.sampleSize));
            without_gil([&] { SetAudioStreamCallback(stream, trampolines[i]); });
        }
    }

    void attach_audio_stream_processor(AudioStream stream, nb::handle processor)
    {
        size_t i = new_slot(AudioKind::processor, stream, processor, 2, 32);  // (the mixing format)
        without_gil([&] { AttachAudioStreamProcessor(stream, trampolines[i]); });
    }

    void detach_audio_stream_processor(AudioStream stream, nb::handle processor)
    {
        size_t i = find_slot(AudioKind::processor, stream.buffer, processor);
        if (i < AUDIO_SLOTS)
        {
            without_gil([&] { DetachAudioStreamProcessor(stream, trampolines[i]); });
            free_slot(i);
        }
    }

    void attach_audio_mixed_processor(nb::handle processor)
    {
        size_t i = new_slot(AudioKind::mixed, AudioStream{}, processor, 2, 32);
        without_gil([&] { AttachAudioMixedProcessor(trampolines[i]); });
    }

    void detach_audio_mixed_processor(nb::handle processor)
    {
        size_t i = find_slot(AudioKind::mixed, nullptr, processor);
        if (i < AUDIO_SLOTS)
        {
            without_gil([&] { DetachAudioMixedProcessor(trampolines[i]); });
            free_slot(i);
        }
    }

    // the python trace log callback: callback(level, text), text formatted in C
    PyObject* trace_log_fn = nullptr;

    void trace_log_trampoline(int level, const char* format, va_list args)
    {
        char text[4096];
        vsnprintf(text, sizeof(text), format, args);
        nb::gil_scoped_acquire gil;
        if (trace_log_fn == nullptr)
        {
            return;
        }
        try
        {
            nb::handle fn(trace_log_fn);
            fn(level, text);
        }
        catch (nb::python_error& e)
        {
            e.discard_as_unraisable(trace_log_fn);
        }
    }

    void set_trace_log_callback(nb::handle callback)
    {
        SetTraceLogCallback(nullptr);
        nb::handle(trace_log_fn).dec_ref();
        trace_log_fn = nullptr;
        if (!callback.is_none())
        {
            trace_log_fn = callback.inc_ref().ptr();
            SetTraceLogCallback(trace_log_trampoline);
        }
    }

    // all of them detached (at exit: no calls into a finalizing python), also the
    // trace log callback
    void clear_audio_callbacks()
    {
        set_trace_log_callback(nb::none());
        for (size_t i = 0; i < AUDIO_SLOTS; i++)
        {
            AudioSlot slot = audio_slots[i];
            if (slot.kind == AudioKind::callback)
            {
                set_audio_stream_callback(slot.stream, nb::none());
            }
            else if (slot.kind == AudioKind::processor)
            {
                detach_audio_stream_processor(slot.stream, slot.fn);
            }
            else if (slot.kind == AudioKind::mixed)
            {
                detach_audio_mixed_processor(slot.fn);
            }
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
    m.def("load_font_ex", [](const char* file_name, int font_size, std::optional<std::vector<int>> codepoints,
                             int codepoint_count) {
        if (!codepoints) return LoadFontEx(file_name, font_size, nullptr, codepoint_count);
        return LoadFontEx(file_name, font_size, codepoints->data(), int(codepoints->size()));
    }, "Load font from file with defined codepoints (None: the first codepoint_count from 32, 0: the "
       "default set) and size in pixels",
       nb::arg("file_name"), nb::arg("font_size"), nb::arg("codepoints").none() = nb::none(),
       nb::arg("codepoint_count") = 0);
    // font data: glyphs (with their images) to build a Font by hand (font.glyphs = ...,
    // font.recs = ..., font.texture = ...)
    m.def("load_font_data", [](nb::bytes data, int font_size, std::optional<std::vector<int>> codepoints,
                               int type, int codepoint_count) {
        int count = 0;
        auto bytes = reinterpret_cast<const unsigned char*>(data.c_str());
        GlyphInfo* glyphs = codepoints
            ? LoadFontData(bytes, int(data.size()), font_size, codepoints->data(), int(codepoints->size()), type, &count)
            : LoadFontData(bytes, int(data.size()), font_size, nullptr, codepoint_count, type, &count);
        std::vector<GlyphInfo> result(glyphs, glyphs + count);  // (the glyph images: now the list's)
        MemFree(glyphs);
        return result;
    }, "Load font data for further use (list of GlyphInfo): codepoints None: the first codepoint_count "
       "from 32 (0: 95); type: FONT_DEFAULT, FONT_BITMAP, FONT_SDF",
       nb::arg("data"), nb::arg("font_size"), nb::arg("codepoints").none() = nb::none(),
       nb::arg("type") = int(FONT_DEFAULT), nb::arg("codepoint_count") = 0);
    m.def("gen_image_font_atlas", [](std::vector<GlyphInfo> glyphs, int font_size, int padding, int pack_method) {
        Rectangle* recs = nullptr;
        Image atlas = GenImageFontAtlas(glyphs.data(), &recs, int(glyphs.size()), font_size, padding, pack_method);
        std::vector<Rectangle> result(recs, recs + (recs ? glyphs.size() : 0));
        MemFree(recs);
        return std::make_tuple(atlas, result);
    }, "Generate image font atlas using chars info: (image, list of the glyphs' Rectangles)",
       nb::arg("glyphs"), nb::arg("font_size"), nb::arg("padding"), nb::arg("pack_method"));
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
        without_gil([&] { UpdateSound(sound, bytes.c_str(), frame_count); });
    }, "Update sound buffer with new data (a buffer in the sound's format)",
       nb::arg("sound"), nb::arg("data"), nb::arg("frame_count"));
    m.def("update_audio_stream", [](AudioStream stream, nb::handle data, int frame_count) {
        nb::bytes bytes = as_bytes(data);
        without_gil([&] { UpdateAudioStream(stream, bytes.c_str(), frame_count); });
    }, "Update audio stream buffers with data (a buffer in the stream's format)",
       nb::arg("stream"), nb::arg("data"), nb::arg("frame_count"));

    // python audio callbacks: f(buffer), buffer a numpy view (frames, channels) valid
    // during the call only (natively: on the audio thread)
    m.def("set_audio_stream_callback", &set_audio_stream_callback,
          "Audio thread callback to request new data: callback(buffer) fills the numpy array "
          "(frames, channels) in the stream's format; None removes it",
          nb::arg("stream"), nb::arg("callback").none());
    m.def("attach_audio_stream_processor", &attach_audio_stream_processor,
          "Attach audio stream processor to stream: processor(buffer) changes the float32 "
          "array (frames, 2) in place",
          nb::arg("stream"), nb::arg("processor"));
    m.def("detach_audio_stream_processor", &detach_audio_stream_processor,
          "Detach audio stream processor from stream", nb::arg("stream"), nb::arg("processor"));
    m.def("attach_audio_mixed_processor", &attach_audio_mixed_processor,
          "Attach audio stream processor to the entire audio pipeline: processor(buffer) changes "
          "the float32 array (frames, 2) in place",
          nb::arg("processor"));
    m.def("detach_audio_mixed_processor", &detach_audio_mixed_processor,
          "Detach audio stream processor from the entire audio pipeline", nb::arg("processor"));
    m.def("_clear_audio_callbacks", &clear_audio_callbacks,
          "Detach all python audio callbacks and the trace log callback (at exit)");
    m.def("set_trace_log_callback", &set_trace_log_callback,
          "Set custom trace log: callback(level, text) gets every message raylib logs; None: raylib's own",
          nb::arg("callback").none());

    // image.data as numpy: GIF animations (load_image_anim) have their frames one
    // after another in it
    m.def("image_data", [](Image image, int frames) {
        if (image.data == nullptr || image.format >= PIXELFORMAT_COMPRESSED_DXT1_RGB)
        {
            throw std::invalid_argument("image_data: no data, or a compressed format");
        }
        size_t shape[4] = {size_t(frames), size_t(image.height), size_t(image.width),
                           size_t(GetPixelDataSize(1, 1, image.format))};
        return nb::ndarray<nb::numpy, uint8_t>(static_cast<uint8_t*>(image.data), 4, shape, nb::handle());
    }, nb::rv_policy::reference,
       "The pixel data of an uncompressed image as a uint8 numpy view (frames, height, width, bytes per "
       "pixel), valid until unload_image; frames: of load_image_anim",
       nb::arg("image"), nb::arg("frames") = 1);

    // model animations: a list; raylib's array is freed, its contents belong to the
    // ModelAnimation objects until unload_model_animations(list)
    m.def("load_model_animations", [](const char* file_name) {
        int count = 0;
        ModelAnimation* animations = LoadModelAnimations(file_name, &count);
        std::vector<ModelAnimation> result(animations, animations + count);
        MemFree(animations);
        return result;
    }, "Load model animations from file (list of ModelAnimation)", nb::arg("file_name"));
    m.def("unload_model_animations", [](std::vector<ModelAnimation> animations) {
        auto* array = static_cast<ModelAnimation*>(MemAlloc(sizeof(ModelAnimation) * animations.size()));
        std::copy(animations.begin(), animations.end(), array);
        UnloadModelAnimations(array, int(animations.size()));  // (frees the array too)
    }, "Unload animation data (the list of load_model_animations)", nb::arg("animations"));

    // meshes
    m.def("update_mesh_buffer", [](Mesh mesh, int index, nb::handle data, int offset) {
        nb::bytes bytes = as_bytes(data);
        UpdateMeshBuffer(mesh, index, bytes.c_str(), int(bytes.size()), offset);
    }, "Update mesh vertex data in GPU for a specific buffer index",
       nb::arg("mesh"), nb::arg("index"), nb::arg("data"), nb::arg("offset") = 0);
}
