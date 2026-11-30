#include <nanobind/nanobind.h>

namespace nb = nanobind;

// generated (scripts/generate_bindings.py) and hand-written (src/manual) bindings
void bind_raylib_generated(nb::module_& m);
void bind_raylib_manual(nb::module_& m);
void bind_rcamera_generated(nb::module_& m);
void bind_raymath_generated(nb::module_& m);
void bind_rlgl_generated(nb::module_& m);
void bind_rlgl_manual(nb::module_& m);
void bind_raygui_generated(nb::module_& m);
void bind_raygui_manual(nb::module_& m);

NB_MODULE(_praylib, m)
{
    m.doc() = "nanobind bindings of raylib, raymath, rlgl and raygui";

    // raylib first: it registers the structs the others use
    auto raylib = m.def_submodule("raylib", "raylib");
    bind_raylib_generated(raylib);
    bind_raylib_manual(raylib);
    bind_rcamera_generated(raylib);  // camera_yaw, ... (rcamera.h): part of raylib's API
    auto raymath = m.def_submodule("raymath", "raymath: vector / matrix / quaternion math");
    bind_raymath_generated(raymath);
    auto rlgl = m.def_submodule("rlgl", "rlgl: the OpenGL abstraction layer of raylib");
    bind_rlgl_generated(rlgl);
    bind_rlgl_manual(rlgl);
    auto gui = m.def_submodule("raygui", "raygui: immediate mode gui");
    bind_raygui_generated(gui);
    bind_raygui_manual(gui);

    m.def("is_web", []() {
#ifdef __EMSCRIPTEN__
        return true;
#else
        return false;
#endif
    });
}
