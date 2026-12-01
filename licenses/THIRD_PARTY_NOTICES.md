# Third-party notices

praylib's extension module (`_praylib`) is built with these libraries compiled in.
Their full license texts are in this folder.

| Library | License | File |
| --- | --- | --- |
| [raylib](https://github.com/raysan5/raylib) 6.2 | zlib | `LICENSE_raylib.txt` |
| [raygui](https://github.com/raysan5/raygui) 5.0 | zlib | `LICENSE_raygui.txt` |
| [GLFW](https://www.glfw.org) (bundled with raylib; native builds) | zlib | `LICENSE_glfw.txt` |
| [nanobind](https://github.com/wjakob/nanobind) | BSD-3-Clause | `LICENSE_nanobind.txt` |

raylib bundles further single-file libraries (`raylib/src/external`), compiled in
with it:

| Library | License |
| --- | --- |
| miniaudio, dr_wav, dr_mp3, dr_flac | public domain or MIT-0 (public domain used) |
| stb_image, stb_image_write, stb_image_resize2, stb_truetype, stb_rect_pack, stb_vorbis, stb_perlin | public domain or MIT (public domain used) |
| sdefl, sinfl | public domain or MIT (public domain used) |
| jar_xm, jar_mod | public domain / WTFPL |
| rprand, rltexgpu, pep, win32_clipboard (raylib's own) | zlib (raylib's license) |
| cgltf (with jsmn), tinyobj_loader_c, par_shapes, m3d, vox_loader, qoi, qoa, qoaplay | MIT, notices below |
| glad (with khrplatform.h; native builds) | MIT-style (Khronos), notice below |
| dirent.h (Windows builds) | permission notice below |

nanobind bundles robin_map (MIT, notice below).

## MIT License

The following components are distributed under the MIT License:

- cgltf: Copyright (c) 2018-2021 Johannes Kuhlmann
- jsmn (in cgltf): Copyright (c) 2010 Serge A. Zaitsev
- tinyobj_loader_c: Copyright (c) 2016 - 2019 Syoyo Fujita and many contributors
- par_shapes: Copyright (c) 2019 Philip Rideout
- m3d: Copyright (C) 2020 bzt (bztsrc@gitlab)
- vox_loader: Copyright (c) 2021 Johann Nadalutti
- qoi: Copyright (c) 2021, Dominic Szablewski - https://phoboslab.org
- qoa: Copyright (c) 2023, Dominic Szablewski - https://phoboslab.org
- qoaplay: Copyright (c) 2023 Dominic Szablewski (@phoboslab), reviewed by Ramon Santamaria (@raysan5)
- robin_map (in nanobind): Copyright (c) 2017 Thibaut Goetghebuer-Planchon <tessil@gmx.com>

```
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## glad / khrplatform.h

```
Copyright (c) 2008-2018 The Khronos Group Inc.

Permission is hereby granted, free of charge, to any person obtaining a
copy of this software and/or associated documentation files (the
"Materials"), to deal in the Materials without restriction, including
without limitation the rights to use, copy, modify, merge, publish,
distribute, sublicense, and/or sell copies of the Materials, and to
permit persons to whom the Materials are furnished to do so, subject to
the following conditions:

The above copyright notice and this permission notice shall be included
in all copies or substantial portions of the Materials.

THE MATERIALS ARE PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY
CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,
TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE
MATERIALS OR THE USE OR OTHER DEALINGS IN THE MATERIALS.
```

## dirent.h

```
Copyright Kevlin Henney, 1997, 2003. All rights reserved.

Permission to use, copy, modify, and distribute this software and its
documentation for any purpose is hereby granted without fee, provided
that this copyright and permissions notice appear in all copies and
derivatives.

This software is supplied "as is" without express or implied warranty.
```
