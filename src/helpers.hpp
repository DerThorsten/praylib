#pragma once

// helpers of the generated bindings (scripts/generate_bindings.py)
//
// `praylib::Array<T>`: a function argument for a C array of T (+ its count): e.g.
// draw_line_strip(points, color) for DrawLineStrip(const Vector2 *points, int count, Color).
//
//   1. zero copy: a C-contiguous numpy array of T's components (float32 (n, 2) for
//      Vector2, int32 (n,) for int, ...)
//   2. other array-likes (float64, non-contiguous, ...): converted once by numpy
//   3. any other iterable (list of tuples, Vector2s, ints, ...): copied item by item

#include <cstddef>
#include <string>
#include <type_traits>
#include <vector>

#include <nanobind/nanobind.h>
#include <nanobind/ndarray.h>

namespace praylib
{
    namespace nb = nanobind;

    // the scalar type of T's components, and how many T has
    // (the structs: Vector2/3/4, Matrix are floats)
    template <class T>
    struct components
    {
        using type = std::conditional_t<std::is_arithmetic_v<T>, T, float>;
        static constexpr std::size_t count = std::is_arithmetic_v<T> ? 1 : sizeof(T) / sizeof(float);
    };

    // __init__ of a small value struct (Vector2, Color, ...) from a sequence of its
    // components: Vector2((1, 2)), and the implicit conversion of tuples / lists
    template <class T, class S>
    void init_from_sequence(T* self, nb::sequence seq)
    {
        constexpr std::size_t n = sizeof(T) / sizeof(S);
        if (nb::len(seq) != n)
        {
            throw nb::type_error(("expected a sequence of " + std::to_string(n) + " values").c_str());
        }
        S* data = reinterpret_cast<S*>(new (self) T{});
        for (std::size_t i = 0; i < n; ++i)
        {
            data[i] = nb::cast<S>(seq[i]);
        }
    }

    // python protocols of all structs, from their `_fields`: repr, unpacking, ==
    inline nb::tuple field_values(nb::handle self)
    {
        nb::list values;
        for (nb::handle name : nb::borrow<nb::tuple>(self.type().attr("_fields")))
        {
            values.append(self.attr(name));
        }
        return nb::tuple(values);
    }

    inline nb::str struct_repr(nb::handle self)
    {
        nb::list parts;
        for (nb::handle name : nb::borrow<nb::tuple>(self.type().attr("_fields")))
        {
            parts.append(nb::str("{}={!r}").format(name, self.attr(name)));
        }
        return nb::str("{}({})").format(self.type().attr("__name__"), nb::str(", ").attr("join")(parts));
    }

    inline nb::iterator struct_iter(nb::handle self)
    {
        return nb::iter(field_values(self));
    }

    inline nb::object struct_eq(nb::handle self, nb::handle other)
    {
        if (!self.type().is(other.type()))
        {
            return nb::borrow(Py_NotImplemented);
        }
        return nb::bool_(field_values(self).equal(field_values(other)));
    }

    template <class T>
    void add_struct_protocols(nb::class_<T>& cls)
    {
        cls.def("__repr__", &struct_repr);
        cls.def("__iter__", &struct_iter);
        cls.def("__eq__", &struct_eq, nb::is_operator());
        cls.attr("__hash__") = nb::none();  // mutable
    }

    // a `const char *` argument that may also be None (-> NULL), as raylib's C API
    // allows (load_shader(None, "x.fs")); nanobind's own caster refuses None
    struct CString
    {
        const char* ptr = nullptr;
        operator const char*() const { return ptr; }
    };

    template <class T>
    struct Array
    {
        // raylib takes non-const pointers for some inputs
        T* data() const { return const_cast<T*>(storage.empty() ? view : storage.data()); }
        int count() const { return static_cast<int>(storage.empty() ? view_size : storage.size()); }

        const T* view = nullptr;
        std::size_t view_size = 0;
        nb::object owner;  // keeps a viewed array alive
        std::vector<T> storage;
    };

    // a pointer field set from python (mesh.vertices = array): a copy in raylib's
    // memory (MemAlloc: Unload* frees it), the old one freed; None: NULL. Returns
    // the number of rows (`columns` values each)
    template <class T>
    int set_pointer_array(T*& field, nb::handle value, int columns, const char* dtype)
    {
        if (field)
        {
            MemFree(field);
            field = nullptr;
        }
        if (value.is_none())
        {
            return 0;
        }
        nb::object np = nb::module_::import_("numpy");
        nb::object converted = np.attr("ascontiguousarray")(value, nb::arg("dtype") = dtype).attr("reshape")(-1, columns);
        auto array = nb::cast<nb::ndarray<const T, nb::ndim<2>, nb::c_contig, nb::device::cpu>>(converted);
        field = static_cast<T*>(MemAlloc(static_cast<unsigned int>(array.size() * sizeof(T))));
        std::copy(array.data(), array.data() + array.size(), field);
        return static_cast<int>(array.shape(0));
    }
}  // namespace praylib

namespace nanobind::detail
{
    template <>
    struct type_caster<praylib::CString>
    {
        NB_TYPE_CASTER(praylib::CString, const_name("str | None"))

        bool from_python(handle src, uint8_t, cleanup_list*) noexcept
        {
            value.ptr = nullptr;
            if (src.is_none())
            {
                return true;
            }
            if (!PyUnicode_Check(src.ptr()))
            {
                return false;
            }
            // (valid while the str lives: during the call)
            value.ptr = PyUnicode_AsUTF8AndSize(src.ptr(), nullptr);
            if (!value.ptr)
            {
                PyErr_Clear();
                return false;
            }
            return true;
        }
    };

    template <class T>
    struct type_caster<praylib::Array<T>>
    {
        using Scalar = typename praylib::components<T>::type;
        static constexpr std::size_t N = praylib::components<T>::count;
        using FastArray = std::conditional_t<
            N == 1,
            ndarray<const Scalar, shape<-1>, c_contig, device::cpu>,
            ndarray<const Scalar, shape<-1, N>, c_contig, device::cpu>>;

        NB_TYPE_CASTER(praylib::Array<T>, const_name("collections.abc.Sequence | numpy.ndarray"))

        bool from_python(handle src, uint8_t flags, cleanup_list* cleanup) noexcept
        {
            value = praylib::Array<T>{};
            const uint8_t no_convert = flags & ~uint8_t(cast_flags::convert);
            if (from_array(src, no_convert, cleanup))
            {
                return true;
            }
            if (PyObject_CheckBuffer(src.ptr()) || hasattr(src, "__array_interface__") || hasattr(src, "__array__"))
            {
                try
                {
                    object np = module_::import_("numpy");
                    object converted = np.attr("ascontiguousarray")(src, arg("dtype") = dtype_name());
                    if (len(converted) == 0)
                    {
                        value.owner = converted;
                        return true;
                    }
                    return from_array(converted, no_convert, cleanup);
                }
                catch (...)
                {
                    PyErr_Clear();
                    return false;
                }
            }
            PyObject* iter = PyObject_GetIter(src.ptr());
            if (!iter)
            {
                PyErr_Clear();
                return false;
            }
            bool ok = true;
            while (PyObject* item = PyIter_Next(iter))
            {
                make_caster<T> caster;
                ok = caster.from_python(item, flags | uint8_t(cast_flags::convert), cleanup);
                if (ok)
                {
                    value.storage.push_back(caster.operator T&());
                }
                Py_DECREF(item);
                if (!ok)
                {
                    break;
                }
            }
            Py_DECREF(iter);
            if (PyErr_Occurred())
            {
                PyErr_Clear();
                ok = false;
            }
            return ok;
        }

    private:

        static const char* dtype_name()
        {
            if constexpr (std::is_same_v<Scalar, float>) return "float32";
            else if constexpr (std::is_same_v<Scalar, int>) return "int32";
            else if constexpr (std::is_same_v<Scalar, unsigned short>) return "uint16";
            else return "uint8";
        }

        bool from_array(handle src, uint8_t flags, cleanup_list* cleanup) noexcept
        {
            make_caster<FastArray> array;
            if (!array.from_python(src, flags, cleanup))
            {
                return false;
            }
            const FastArray& arr = array.value;
            value.view = reinterpret_cast<const T*>(arr.data());
            value.view_size = arr.shape(0);
            value.owner = borrow(src);
            return true;
        }
    };
}  // namespace nanobind::detail
