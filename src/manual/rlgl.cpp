// rlgl functions that need more than the generator's rules.
// The list is MANUAL["rlgl"] in scripts/generate_bindings.py.

#include <nanobind/nanobind.h>

extern "C" {
#include "raylib.h"
#include "rlgl.h"
}

namespace nb = nanobind;

void bind_rlgl_manual(nb::module_& m)
{
    // C: rlMultMatrixf(MatrixToFloat(matrix)): here the Matrix itself
    m.def("mult_matrixf", [](const Matrix& mat) {
        const float v[16] = {mat.m0, mat.m1, mat.m2, mat.m3, mat.m4, mat.m5, mat.m6, mat.m7,
                             mat.m8, mat.m9, mat.m10, mat.m11, mat.m12, mat.m13, mat.m14, mat.m15};
        rlMultMatrixf(v);
    }, "Multiply the current matrix by another matrix", nb::arg("matrix"));
}
