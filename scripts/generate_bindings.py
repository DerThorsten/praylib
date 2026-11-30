"""Generate the nanobind bindings of raylib, raymath, rlgl and raygui from api/*.json
(raylib's own parser, scripts/update_api.sh).

    pixi run generate

Writes src/generated/<module>.cpp and src/module/praylib/_api.py (what is bound, for
tests/test_api_coverage.py). Every function is bound automatically, bound by hand
(MANUAL, src/manual/) or skipped with a reason (SKIP); a function that is none of
these stops the generator: a new raylib cannot silently lose functions.

Automatic rules:
  - scalars, `const char *` (None -> NULL), structs by value are passed through
  - `T *` of a struct: the object, changed in place (e.g. image_resize(image, w, h))
  - `const T *` + a count (arrays): one argument, a sequence or numpy array
  - `int *` / `float *` / `bool *` / `unsigned int *`: in/out values, returned
    after the function's own result (a tuple if there is more than one value)
"""

import json
import keyword
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
API = REPO / "api"
OUT = REPO / "src" / "generated"

SCALARS = {"int", "unsigned int", "float", "double", "bool", "long", "unsigned char", "char"}
OUT_SCALARS = {"int *": "int", "float *": "float", "bool *": "bool", "unsigned int *": "unsigned int"}
# element types of arrays: numpy dtype + components per element
ARRAY_TYPES = {
    "Vector2": ("float", 2), "Vector3": ("float", 3), "Vector4": ("float", 4), "Matrix": ("float", 16),
    "int": ("int", 1), "float": ("float", 1), "unsigned short": ("unsigned short", 1),
    "unsigned char": ("unsigned char", 1),
}
COUNT_NAMES = re.compile(r"(count|Count|instances|length)$")
# pointer fields of structs, with their length (C expressions on the struct `s`):
#   "array": a writable numpy view onto raylib's memory (shape: length[, columns])
#   "list":  a list of references to the structs (changing one changes raylib's)
# None while the pointer is NULL. Valid while the struct's data is loaded (as in C).
POINTER_FIELDS = {
    ("Shader", "locs"): ("array", "32", None),  # RL_MAX_SHADER_LOCATIONS
    ("Model", "meshes"): ("list", "s.meshCount", None),
    ("Model", "materials"): ("list", "s.materialCount", None),
    ("Model", "meshMaterial"): ("array", "s.meshCount", None),
    ("Model", "currentPose"): ("list", "s.skeleton.boneCount", None),
    ("Model", "boneMatrices"): ("array", "s.skeleton.boneCount", 16),  # (a Matrix: 16 floats, field order)
    ("Material", "maps"): ("list", "12", None),  # MAX_MATERIAL_MAPS
    ("Mesh", "vertices"): ("array", "s.vertexCount", 3),
    ("Mesh", "texcoords"): ("array", "s.vertexCount", 2),
    ("Mesh", "texcoords2"): ("array", "s.vertexCount", 2),
    ("Mesh", "normals"): ("array", "s.vertexCount", 3),
    ("Mesh", "tangents"): ("array", "s.vertexCount", 4),
    ("Mesh", "colors"): ("array", "s.vertexCount", 4),
    ("Mesh", "indices"): ("array", "s.triangleCount", 3),
    ("Mesh", "animVertices"): ("array", "s.vertexCount", 3),
    ("Mesh", "animNormals"): ("array", "s.vertexCount", 3),
    ("Mesh", "boneIndices"): ("array", "s.vertexCount", 4),
    ("Mesh", "boneWeights"): ("array", "s.vertexCount", 4),
    ("Font", "glyphs"): ("list", "s.glyphCount", None),
    ("Font", "recs"): ("list", "s.glyphCount", None),
    ("ModelSkeleton", "bones"): ("list", "s.boneCount", None),
    ("ModelSkeleton", "bindPose"): ("list", "s.boneCount", None),
    ("ModelAnimation", "keyframePoses"): ("lists", "s.keyframeCount", "s.boneCount"),  # [keyframe][bone]
    ("AutomationEventList", "events"): ("list", "s.count", None),
}
# Mesh arrays can also be set (mesh.vertices = array: a copy in raylib's memory,
# freed by unload_mesh); vertices sets vertex_count (and triangle_count without
# indices), indices sets triangle_count
NUMPY_DTYPES = {"float": "float32", "unsigned char": "uint8", "unsigned short": "uint16"}
# struct lists that can be set (font.glyphs = load_font_data(...)): a copy in raylib's
# memory (freed by unload_font), sets the count
LIST_SETTERS = {("Font", "glyphs"): "s.glyphCount", ("Font", "recs"): "s.glyphCount"}
# small value structs: also made from a sequence, tuples / lists convert implicitly
SEQUENCE_STRUCTS = {"Vector2": "float", "Vector3": "float", "Vector4": "float",
                    "Color": "unsigned char", "Rectangle": "float"}

# module: (header, prefix stripped from the python names)
MODULES = {
    "raylib": ("raylib.h", ""),
    "raymath": ("raymath.h", ""),
    "rlgl": ("rlgl.h", "rl"),
    "raygui": ("raygui.h", "Gui"),
    "rcamera": ("rcamera.h", ""),  # (bound into the raylib module, as in C)
}
# structs bound per module (the others are bound by an earlier module or not at all)
OWN_STRUCTS = {
    "raylib": None,  # all
    "raymath": [],
    "rlgl": [],
    "raygui": ["GuiStyleProp"],  # (GuiTextStyle: only in the implementation part)
    "rcamera": [],
}
# rcamera.h repeats raylib's enums for its standalone mode
NO_ENUMS = {"rcamera"}

# without the GIL: the audio functions (they lock raudio's mutex, under which the
# audio thread calls python callbacks: those need the GIL), and the vsync wait
RELEASES_GIL = re.compile(r"Sound|Music|AudioStream|AudioDevice|^EndDrawing$|^WaitTime$")

# bound by hand in src/manual/<module>.cpp
MANUAL = {
    "raylib": {
        "SetShaderValue", "SetShaderValueV", "TraceLog", "LoadImageColors", "UpdateTexture",
        "UpdateTextureRec", "LoadImageFromMemory", "LoadFontFromMemory", "LoadWaveFromMemory",
        "ExportImageToMemory", "SetWindowIcons", "LoadFontEx", "ImageKernelConvolution",
        "LoadWaveSamples", "UpdateSound", "UpdateAudioStream", "LoadCodepoints",
        "LoadDirectoryFiles", "LoadDirectoryFilesEx", "LoadDroppedFiles", "LoadImagePalette",
        "UpdateMeshBuffer", "LoadModelAnimations", "UnloadModelAnimations",
        "LoadFontData", "GenImageFontAtlas",
        "SetAudioStreamCallback", "AttachAudioStreamProcessor", "DetachAudioStreamProcessor",
        "AttachAudioMixedProcessor", "DetachAudioMixedProcessor", "SetTraceLogCallback",
    },
    "rlgl": {"rlMultMatrixf", "rlLoadTextureCubemap", "rlLoadTexture", "rlLoadVertexBuffer",
             "rlLoadVertexBufferElement", "rlUpdateVertexBuffer", "rlSetUniform", "rlLoadShaderBuffer",
             "rlUpdateShaderBuffer", "rlReadShaderBuffer"},
    "raymath": set(),
    "raygui": {"GuiTextBox", "GuiListViewEx", "GuiValueBoxFloat", "GuiTextInputBox"},
    "rcamera": set(),
}

PYTHON_HAS_IT = "python has it (str / bytes / pathlib / os)"
SKIP = {
    "raylib": {
        # varargs / C memory / callbacks
        "TextFormat": "python f-strings", "MemAlloc": "C memory", "MemRealloc": "C memory",
        "MemFree": "C memory", "SetLoadFileDataCallback": "callback",
        "SetSaveFileDataCallback": "callback", "SetLoadFileTextCallback": "callback",
        "SetSaveFileTextCallback": "callback", "GetWindowHandle": "native handle",
        # files and text: python has them
        "LoadFileData": PYTHON_HAS_IT, "UnloadFileData": PYTHON_HAS_IT, "SaveFileData": PYTHON_HAS_IT,
        "ExportDataAsCode": PYTHON_HAS_IT, "LoadFileText": PYTHON_HAS_IT, "UnloadFileText": PYTHON_HAS_IT,
        "SaveFileText": PYTHON_HAS_IT, "UnloadDirectoryFiles": "load_directory_files returns a list",
        "UnloadDroppedFiles": "load_dropped_files returns a list", "LoadTextLines": PYTHON_HAS_IT,
        "UnloadTextLines": PYTHON_HAS_IT, "CompressData": "python zlib", "DecompressData": "python zlib",
        "EncodeDataBase64": "python base64", "DecodeDataBase64": "python base64",
        "ComputeCRC32": "python zlib", "ComputeMD5": "python hashlib", "ComputeSHA1": "python hashlib",
        "ComputeSHA256": "python hashlib", "LoadUTF8": PYTHON_HAS_IT, "UnloadUTF8": PYTHON_HAS_IT,
        "UnloadCodepoints": "load_codepoints returns a list", "CodepointToUTF8": "python chr()",
        "TextCopy": PYTHON_HAS_IT, "TextSubtext": PYTHON_HAS_IT, "TextReplace": PYTHON_HAS_IT,
        "TextReplaceAlloc": PYTHON_HAS_IT, "TextReplaceBetween": PYTHON_HAS_IT,
        "TextReplaceBetweenAlloc": PYTHON_HAS_IT, "TextInsert": PYTHON_HAS_IT,
        "TextInsertAlloc": PYTHON_HAS_IT, "TextJoin": PYTHON_HAS_IT, "TextSplit": PYTHON_HAS_IT,
        "TextAppend": PYTHON_HAS_IT, "TextToUpper": PYTHON_HAS_IT, "TextToLower": PYTHON_HAS_IT,
        "TextToPascal": PYTHON_HAS_IT, "TextToSnake": PYTHON_HAS_IT, "TextToCamel": PYTHON_HAS_IT,
        "TextToInteger": PYTHON_HAS_IT, "TextToFloat": PYTHON_HAS_IT, "TextIsEqual": PYTHON_HAS_IT,
        "TextLength": PYTHON_HAS_IT, "TextFindIndex": PYTHON_HAS_IT, "TextRemoveSpaces": PYTHON_HAS_IT,
        "GetTextBetween": PYTHON_HAS_IT, "FileTextReplace": PYTHON_HAS_IT,
        "FileTextFindIndex": PYTHON_HAS_IT,
        # raw GPU / CPU data: python wrappers with numpy later
        "UnloadImageColors": "load_image_colors returns an array",
        "UnloadImagePalette": "load_image_palette returns an array",
        "UnloadWaveSamples": "load_wave_samples returns an array",
        "LoadRandomSequence": "python random", "UnloadRandomSequence": "python random",
        "UnloadFontData": "load_font_data returns a list (unload_font frees the glyphs given to a font)",
        "LoadMusicStreamFromMemory": "TODO (keeps the buffer)",
        "LoadImageAnimFromMemory": "TODO",         "GetPixelColor": "raw pixel pointer: load_image_colors",
        "SetPixelColor": "raw pixel pointer: image_draw_pixel", "LoadMaterials": "TODO",
    },
    "raymath": {
        "Vector3ToFloatV": "tuple(v)", "MatrixToFloatV": "tuple(m)",
    },
    "rlgl": {"rlGetShaderLocsDefault": "TODO"},
    "raygui": {
        "GuiLoadIcons": "TODO", "GuiGetIcons": "TODO", "GuiLoadStyleFromMemory": "TODO",
        "GuiLoadIconsFromMemory": "TODO", "GuiTabBarEx": "TODO",
    },
    "rcamera": {},
}
# rlgl: low level GPU buffer / pointer functions
RLGL_SKIP_TYPES = {"const void *", "void *", "rlRenderBatch *", "rlRenderBatch", "unsigned char *"}


def snake(name):
    name = re.sub(r"(\d)D(?=[A-Z_]|$)", r"_\1d", name)  # Mode2D -> Mode_2d
    name = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name)
    name = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", "_", name)
    name = name.lower().replace("__", "_")
    return name + "_" if keyword.iskeyword(name) else name


def py_name(func, prefix):
    name = func[len(prefix):] if prefix and func.startswith(prefix) else func
    if func.startswith("rlgl"):
        name = "gl" + func[4:]
    return snake(name)


def c_string(text):
    return json.dumps(text or "")


class Generator:
    def __init__(self, module, data, structs):
        self.module = module
        self.data = data
        self.structs = structs  # all struct names known to C++ (registered somewhere)
        self.lines = []
        self.bound = []
        self.skipped = {}
        self.unhandled = []
        self.colors = []

    def emit(self, line=""):
        self.lines.append(line)

    # ---- structs, aliases, enums, defines -----------------------------------
    def field_kind(self, ftype):
        if ftype in SCALARS or ftype in self.structs:
            return "rw"
        if ftype == "unsigned short":
            return "rw"
        m = re.fullmatch(r"(\w+)\[(\d+)\]", ftype)
        if m and m.group(1) == "char":
            return "string"
        if m and (m.group(1) in SCALARS or m.group(1) in self.structs):
            return "array"
        return None  # pointers: not bound here

    def bind_structs(self, own):
        for s in self.data["structs"]:
            name = s["name"]
            if own is not None and name not in own:
                continue
            kinds = [(f, self.field_kind(f["type"])) for f in s["fields"]]
            self.emit(f'    auto {name}_ = nb::class_<{name}>(m, "{name}", {c_string(s["description"])});')
            if all(k == "rw" for _, k in kinds):
                # constructor with all fields as (keyword) arguments, zero by default (as in C)
                # (struct fields: None by default, no struct instance held by the function)
                is_struct = {f["name"]: f["type"] in self.structs for f, _ in kinds}
                params = ", ".join(
                    f"std::optional<{f['type']}> {f['name']}" if is_struct[f["name"]] else f"{f['type']} {f['name']}"
                    for f, _ in kinds
                )
                values = ", ".join(
                    f"{f['name']}.value_or({f['type']}{{}})" if is_struct[f["name"]] else f["name"] for f, _ in kinds
                )
                args = "".join(
                    f', nb::arg("{snake(f["name"])}")'
                    + (".none() = nb::none()" if is_struct[f["name"]] else f" = ({f['type']})0")
                    for f, _ in kinds
                )
                self.emit(f"    {name}_.def(\"__init__\", []({name}* self, {params}) {{ new (self) {name}{{{values}}}; }}{args});")
            else:
                self.emit(f"    {name}_.def(nb::init<>());")
            if name in SEQUENCE_STRUCTS:
                self.emit(f'    {name}_.def("__init__", &praylib::init_from_sequence<{name}, {SEQUENCE_STRUCTS[name]}>, nb::arg("values"));')
                self.emit(f"    nb::implicitly_convertible<nb::tuple, {name}>();")
                self.emit(f"    nb::implicitly_convertible<nb::list, {name}>();")
            for f, kind in kinds:
                fname, doc = snake(f["name"]), c_string(f["description"])
                if kind == "rw":
                    self.emit(f'    {name}_.def_rw("{fname}", &{name}::{f["name"]}, {doc});')
                elif kind == "string":
                    self.emit(f'    {name}_.def_prop_ro("{fname}", []({name}& s) {{ return std::string(s.{f["name"]}); }}, {doc});')
                elif kind == "array":
                    etype, n = re.fullmatch(r"(\w+)\[(\d+)\]", f["type"]).groups()
                    self.emit(f'    {name}_.def_prop_rw("{fname}", []({name}& s) {{ return std::vector<{etype}>(s.{f["name"]}, s.{f["name"]} + {n}); }}, '
                              f'[]({name}& s, std::array<{etype}, {n}> v) {{ std::copy(v.begin(), v.end(), s.{f["name"]}); }}, {doc});')
                elif (name, f["name"]) in POINTER_FIELDS:
                    self.bind_pointer_field(name, f, fname, doc)
            self.emit(f'    {name}_.attr("_fields") = nb::make_tuple({", ".join(c_string(snake(f["name"])) for f, k in kinds if k)});')
            self.emit(f"    praylib::add_struct_protocols({name}_);")
        for a in self.data.get("aliases", []):
            if a["type"] in self.structs and own is None:
                self.emit(f'    m.attr("{a["name"]}") = m.attr("{a["type"]}");')

    def bind_pointer_field(self, name, f, fname, doc):
        kind, length, columns = POINTER_FIELDS[(name, f["name"])]
        etype = f["type"].removesuffix("*").strip()
        get = f"auto& s = nb::cast<{name}&>(self); if (!s.{f['name']}) return nb::none();"
        if kind == "array":
            shape = f"{{size_t({length}), size_t({columns})}}" if columns else f"{{size_t({length})}}"
            ndim = 2 if columns else 1
            data = f"s.{f['name']}"
            if etype == "Matrix":  # rows of 16 floats
                etype, data = "float", f"reinterpret_cast<float*>({data})"
            body = (f"{get} size_t shape[{ndim}] = {shape}; "
                    f"return nb::cast(nb::ndarray<nb::numpy, {etype}>({data}, {ndim}, shape, self));")
        elif kind == "lists":
            item = "nb::cast(&s.{0}[i][j], nb::rv_policy::reference_internal, self)".format(f["name"])
            body = (f"{get} nb::list l; for (int i = 0; i < int({length}); ++i) {{ nb::list row; "
                    f"for (int j = 0; j < int({columns}); ++j) row.append({item}); l.append(row); }} return l;")
        else:
            body = (f"{get} nb::list l; for (int i = 0; i < int({length}); ++i) "
                    f"l.append(nb::cast(&s.{f['name']}[i], nb::rv_policy::reference_internal, self)); return l;")
        getter = f"[](nb::handle self) -> nb::object {{ {body} }}"
        if name == "Mesh":
            counts = {"vertices": "s.vertexCount = rows; if (!s.indices) s.triangleCount = rows / 3;",
                      "indices": "s.triangleCount = rows;"}.get(f["name"], "(void) rows;")
            setter = (f"[]({name}& s, nb::handle value) {{ int rows = praylib::set_pointer_array(s.{f['name']}, value, "
                      f"{columns}, \"{NUMPY_DTYPES[etype]}\"); {counts} }}")
            self.emit(f'    {name}_.def_prop_rw("{fname}", {getter}, {setter}, '
                      f'nb::for_setter(nb::arg("value").none()), {doc});')
        elif (name, f["name"]) in LIST_SETTERS:
            field = f"s.{f['name']}"
            setter = (f"[]({name}& s, std::vector<{etype}> v) {{ MemFree({field}); "
                      f"{field} = static_cast<{etype}*>(MemAlloc(static_cast<unsigned int>(v.size() * sizeof({etype})))); "
                      f"std::copy(v.begin(), v.end(), {field}); {LIST_SETTERS[(name, f['name'])]} = int(v.size()); }}")
            self.emit(f'    {name}_.def_prop_rw("{fname}", {getter}, {setter}, {doc});')
        else:
            self.emit(f'    {name}_.def_prop_ro("{fname}", {getter}, {doc});')

    def bind_enums(self):
        for e in self.data["enums"]:
            self.emit(f'    nb::enum_<{e["name"]}>(m, "{e["name"]}", {c_string(e["description"])}, nb::is_arithmetic())')
            for v in e["values"]:
                self.emit(f'        .value("{v["name"]}", {v["name"]}, {c_string(v["description"])})')
            self.emit("        .export_values();")

    def bind_defines(self):
        """constants; the colors go to python (praylib/_colors.py: no struct
        instances owned by the extension module)"""
        enum_values = {v["name"] for e in self.data["enums"] for v in e["values"]}
        self.colors = []
        for d in self.data["defines"]:
            name, value, kind = d["name"], d["value"], d["type"]
            if kind == "COLOR" and "{" in str(value):
                components = re.findall(r"\d+", str(value)[str(value).index("{"):])
                self.colors.append(f"{name} = Color({', '.join(components)})")
            elif kind in ("INT", "FLOAT", "DOUBLE") and isinstance(value, (int, float)):
                # the value itself (the macro may refer to another header's macros)
                literal = repr(value) if isinstance(value, int) else repr(float(value))
                self.emit(f'    m.attr("{name}") = nb::cast({literal});')
            elif kind in ("FLOAT_MATH", "STRING"):
                self.emit(f'    m.attr("{name}") = nb::cast({name});')
            elif kind == "UNKNOWN" and value in enum_values:
                self.emit(f'    m.attr("{name}") = m.attr("{value}");')

    # ---- functions ----------------------------------------------------------
    def param_kinds(self, params):
        """[(kind, param, extra)] or None if a parameter is not handled"""
        kinds, i = [], 0
        while i < len(params):
            p, t = params[i], params[i]["type"]
            nxt = params[i + 1] if i + 1 < len(params) else None
            base = t.removeprefix("const ").removesuffix(" *").removesuffix("*").strip()
            is_count = nxt is not None and nxt["type"] == "int" and COUNT_NAMES.search(nxt["name"])
            if t.endswith("*") and base in ARRAY_TYPES and is_count and (t.startswith("const") or base in self.structs):
                kinds.append(("array", p, base))
                i += 2
                continue
            if t.endswith("*") and base in self.structs and not t.startswith("const") and is_count:
                return None  # an array of structs to fill: by hand
            if t == "const char *":
                kinds.append(("cstr", p, None))
            elif t in SCALARS or t.removeprefix("const ") in self.structs:
                kinds.append(("value", p, None))
            elif t.endswith(" *") and base in self.structs and not t.startswith("const"):
                kinds.append(("ref", p, None))
            elif t in OUT_SCALARS:
                kinds.append(("out", p, OUT_SCALARS[t]))
            else:
                return None
            i += 1
        return kinds

    def bind_function(self, f, prefix):
        name, ret = f["name"], f["returnType"]
        params = f.get("params", [])
        if self.module == "rlgl" and (ret in RLGL_SKIP_TYPES or any(p["type"] in RLGL_SKIP_TYPES for p in params)):
            self.skipped[name] = "raw GPU data / render batch"
            return
        kinds = self.param_kinds(params)
        ret_ok = ret == "void" or ret in SCALARS or ret == "const char *" or ret in self.structs
        if kinds is None or not ret_ok:
            self.unhandled.append(name)
            return
        pname = py_name(name, prefix)
        doc = c_string(f["description"])
        args = []
        for kind, p, _ in kinds:
            arg = f'nb::arg("{snake(p["name"])}")'
            if kind == "cstr":
                arg += ".none()"  # None -> NULL (e.g. load_shader(None, "x.fs"))
            args.append(arg)
        args = "".join(", " + a for a in args)
        if RELEASES_GIL.search(name):
            args += ", nb::call_guard<nb::gil_scoped_release>()"
        if all(k == "value" or k == "ref" for k, _, _ in kinds):
            self.emit(f'    m.def("{pname}", &{name}, {doc}{args});')
        else:
            sig, call, outs = [], [], []
            for kind, p, extra in kinds:
                n = p["name"]
                if kind == "array":
                    sig.append(f"praylib::Array<{extra}> {n}")
                    call.append(f"{n}.data(), {n}.count()")
                elif kind == "out":
                    sig.append(f"{extra} {n}")
                    call.append(f"&{n}")
                    outs.append(n)
                elif kind == "cstr":
                    sig.append(f"praylib::CString {n}")
                    call.append(n)
                else:
                    sig.append(f'{p["type"]} {n}')
                    call.append(n)
            call = f"{name}({', '.join(call)})"
            if ret == "void":
                result = ("return " + (outs[0] if len(outs) == 1 else f"std::make_tuple({', '.join(outs)})")) if outs else ""
                body = f"{call}; {result};" if outs else f"{call};"
            else:
                body = (f"auto result = {call}; return std::make_tuple(result, {', '.join(outs)});"
                        if outs else f"return {call};")
            self.emit(f'    m.def("{pname}", []({", ".join(sig)}) {{ {body} }}, {doc}{args});')
        self.bound.append(pname)

    def bind_methods(self):
        """raymath functions on Vector2/3/4 / Matrix are also their methods (without
        the prefix: v.length(), m.transpose()), some python operators (v + w, v * 2)"""
        operators = {"Add": "__add__", "Subtract": "__sub__", "Negate": "__neg__",
                     "Scale": "__mul__", "Divide": "__truediv__", "Multiply": "__matmul__"}
        for f in self.data["functions"]:
            params = f.get("params", [])
            cls = next((c for c in ("Vector2", "Vector3", "Vector4", "Matrix") if f["name"].startswith(c)), None)
            if cls is None or not params or params[0]["type"].removeprefix("const ") != cls:
                continue
            if f["name"] in SKIP[self.module] or any(k != "value" for k, _, _ in self.param_kinds(params) or [("x",)*3]):
                continue
            rest = f["name"][len(cls):]
            names = [snake(rest)]
            if rest in operators and not (cls == "Matrix" and rest in ("Scale", "Divide", "Negate")) \
                    and not (cls != "Matrix" and rest == "Multiply"):
                names.append(operators[rest])
            for name in names:
                extra = ", nb::is_operator()" if name.startswith("__") else ""
                self.emit(f'    nb::type<{cls}>().attr("{name}") = nb::cpp_function(&{f["name"]}, '
                          f'nb::scope(nb::type<{cls}>()), nb::name("{name}"), nb::is_method(){extra}, {c_string(f["description"])});')

    def run(self):
        header, prefix = MODULES[self.module]
        manual, skip = MANUAL[self.module], SKIP[self.module]
        own = OWN_STRUCTS[self.module]
        self.bind_structs(own)
        if self.module not in NO_ENUMS:
            self.bind_enums()
        self.bind_defines()
        for f in self.data["functions"]:
            if f["name"] in manual:
                self.bound.append(py_name(f["name"], prefix))
            elif f["name"] in skip:
                self.skipped[f["name"]] = skip[f["name"]] or "not yet"
            else:
                self.bind_function(f, prefix)
        if self.module == "raymath":
            self.bind_methods()
        known = {f["name"] for f in self.data["functions"]}
        stale = (manual | set(skip)) - known
        if stale:
            raise SystemExit(f"{self.module}: MANUAL / SKIP name functions that do not exist: {sorted(stale)}")
        return header


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    datas = {m: json.loads((API / f"{m}_api.json").read_text()) for m in MODULES}
    raylib_structs = {s["name"] for s in datas["raylib"]["structs"]}
    raylib_structs |= {a["name"] for a in datas["raylib"]["aliases"] if a["type"] in raylib_structs}
    api, unhandled = {}, {}
    for module, data in datas.items():
        structs = raylib_structs | {s["name"] for s in data["structs"] if module == "raygui" and s["name"].startswith("Gui")}
        gen = Generator(module, data, structs)
        header = gen.run()
        if gen.unhandled:
            unhandled[module] = gen.unhandled
        api[module] = {"functions": sorted(gen.bound), "skipped": dict(sorted(gen.skipped.items()))}
        if module == "raylib":
            (REPO / "src" / "module" / "praylib" / "_colors.py").write_text(
                "# generated by scripts/generate_bindings.py: the colors of raylib.h\n"
                "from ._praylib.raylib import Color\n\n" + "\n".join(gen.colors) + "\n"
            )
        includes = '#include "raylib.h"\n' + (f'#include "{header}"\n' if header != "raylib.h" else "")
        if module == "raymath":  # (its C++ operators can not be in extern "C")
            includes = "#define RAYMATH_DISABLE_CPP_OPERATORS\n" + includes
        text = (
            f"// generated by scripts/generate_bindings.py from api/{module}_api.json: do not edit\n"
            "#include <algorithm>\n#include <array>\n#include <optional>\n#include <string>\n#include <vector>\n\n"
            "#include <nanobind/nanobind.h>\n#include <nanobind/stl/array.h>\n#include <nanobind/stl/optional.h>\n"
            "#include <nanobind/stl/string.h>\n"
            "#include <nanobind/stl/tuple.h>\n#include <nanobind/stl/vector.h>\n\n"
            f'extern "C" {{\n{includes}}}\n#include "helpers.hpp"\n\n'
            "namespace nb = nanobind;\n\n"
            f"void bind_{module}_generated(nb::module_& m)\n{{\n" + "\n".join(gen.lines) + "\n}\n"
        )
        (OUT / f"{module}.cpp").write_text(text)
    if unhandled:
        for module, names in unhandled.items():
            print(f"{module}: no rule and not in MANUAL / SKIP: {', '.join(names)}")
        raise SystemExit(1)
    (REPO / "src" / "module" / "praylib" / "_api.py").write_text(
        "# generated by scripts/generate_bindings.py: what is bound / skipped (and why)\n"
        f"API = {json.dumps(api, indent=4)}\n"
    )
    for module, entry in api.items():
        print(f"{module}: {len(entry['functions'])} functions bound, {len(entry['skipped'])} skipped")


if __name__ == "__main__":
    main()
