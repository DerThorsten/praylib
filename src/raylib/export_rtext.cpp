#include <nanobind/nanobind.h>
extern "C" {
#include <raylib.h>
}

// nanobind namespace
namespace nb = nanobind;

void export_rtext(nb::module_& m)
{
    m.def("draw_fps", &DrawFPS, "Draw current FPS", nb::arg("pos_x"), nb::arg("pos_y"));
    m.def("draw_text", &DrawText, "Draw text (using default font)", nb::arg("text"), nb::arg("pos_x"), nb::arg("pos_y"), nb::arg("font_size"), nb::arg("color"));
    m.def("draw_text_ex", &DrawTextEx, "Draw text using font and additional parameters", nb::arg("font"), nb::arg("text"), nb::arg("position"), nb::arg("font_size"), nb::arg("spacing"), nb::arg("tint"));
    m.def("draw_text_pro", &DrawTextPro, "Draw text using Font and pro parameters (rotation)", nb::arg("font"), nb::arg("text"), nb::arg("position"), nb::arg("origin"), nb::arg("rotation"), nb::arg("font_size"), nb::arg("spacing"), nb::arg("tint"));
    m.def("draw_text_codepoint", &DrawTextCodepoint, "Draw one character (codepoint)", nb::arg("font"), nb::arg("codepoint"), nb::arg("position"), nb::arg("font_size"), nb::arg("tint"));
    m.def("draw_text_codepoints", &DrawTextCodepoints, "Draw multiple character (codepoint)", nb::arg("font"), nb::arg("codepoints"), nb::arg("codepoint_count"), nb::arg("position"), nb::arg("font_size"), nb::arg("spacing"), nb::arg("tint"));
}
