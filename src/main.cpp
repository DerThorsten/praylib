#include <nanobind/nanobind.h>

namespace py = nanobind;

void export_raylib(py::module_& m);

NB_MODULE(_praylib, m)
{
    export_raylib(m);

    m.doc() = "Praylib!";

    m.def("is_web", []() {
        #ifdef __EMSCRIPTEN__
            return true;
        #else
            return false;
        #endif
    });
}
