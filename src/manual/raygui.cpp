// raygui controls that edit a text buffer or take a list of strings.
// The list is MANUAL["raygui"] in scripts/generate_bindings.py.

#include <string>
#include <tuple>
#include <vector>

#include <nanobind/nanobind.h>
#include <nanobind/stl/string.h>
#include <nanobind/stl/tuple.h>
#include <nanobind/stl/vector.h>

extern "C" {
#include "raylib.h"
#include "raygui.h"
}
#include "helpers.hpp"

namespace nb = nanobind;

namespace
{
    // a C buffer of `size` bytes (at least the text + NUL) holding `text`
    std::vector<char> buffer(const std::string& text, int size)
    {
        std::vector<char> buf(std::max<size_t>(size, text.size() + 1), '\0');
        std::copy(text.begin(), text.end(), buf.begin());
        return buf;
    }
}  // namespace

void bind_raygui_manual(nb::module_& m)
{
    m.def("text_box", [](Rectangle bounds, std::string text, int text_size, bool edit_mode) {
        auto buf = buffer(text, text_size);
        int result = GuiTextBox(bounds, buf.data(), text_size, edit_mode);
        return std::make_tuple(result, std::string(buf.data()));
    }, "Text Box control: returns (result, text); text_size is the maximum size in bytes",
       nb::arg("bounds"), nb::arg("text"), nb::arg("text_size"), nb::arg("edit_mode"));

    m.def("value_box_float", [](Rectangle bounds, praylib::CString text, std::string text_value, float value, bool edit_mode) {
        auto buf = buffer(text_value, 64);
        int result = GuiValueBoxFloat(bounds, text, buf.data(), &value, edit_mode);
        return std::make_tuple(result, std::string(buf.data()), value);
    }, "Value box control for float values: returns (result, text_value, value)",
       nb::arg("bounds"), nb::arg("text").none(), nb::arg("text_value"), nb::arg("value"), nb::arg("edit_mode"));

    m.def("list_view_ex", [](Rectangle bounds, std::vector<std::string> text, int scroll_index, int active, int focus) {
        std::vector<char*> items;
        for (auto& t : text) items.push_back(t.data());
        int result = GuiListViewEx(bounds, items.data(), int(items.size()), &scroll_index, &active, &focus);
        return std::make_tuple(result, scroll_index, active, focus);
    }, "List View control with a list of entries: returns (result, scroll_index, active, focus)",
       nb::arg("bounds"), nb::arg("text"), nb::arg("scroll_index"), nb::arg("active"), nb::arg("focus"));

    m.def("text_input_box", [](Rectangle bounds, praylib::CString title, praylib::CString message, std::string text,
                               int text_size, praylib::CString btn_text, int btn_active, bool secret_view_active) {
        auto buf = buffer(text, text_size);
        int result = GuiTextInputBox(bounds, title, message, buf.data(), text_size, btn_text, &btn_active, &secret_view_active);
        return std::make_tuple(result, std::string(buf.data()), btn_active, secret_view_active);
    }, "Text Input Box control: returns (result, text, btn_active, secret_view_active)",
       nb::arg("bounds"), nb::arg("title").none(), nb::arg("message").none(), nb::arg("text"), nb::arg("text_size"),
       nb::arg("btn_text").none(), nb::arg("btn_active"), nb::arg("secret_view_active"));
}
