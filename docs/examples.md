# Examples

**Live:** <a href="../">the examples page</a> runs every example in your
browser, with the code next to it to change and re-run.

All of [raylib's examples](https://www.raylib.com/examples.html) are ported, in
`examples/` of the repository, named as in raylib:

| category | |
| --- | --- |
| `core_*` | windows, input, cameras, timing, VR, automation events |
| `shapes_*` | 2D drawing, collisions, easings, splines |
| `textures_*` | images, textures, sprites, image processing |
| `text_*` | fonts, SDF fonts, unicode, text layout |
| `models_*` | 3D models, meshes, animation, skinning, decals, voxels |
| `shaders_*` | post-processing, lighting, PBR, shadow maps, deferred rendering |
| `audio_*` | sounds, music, streams, Python audio callbacks |
| `praylib_*` | praylib's own |

Run one natively:

```bash
pixi run example shapes_bouncing_ball
```

Build the examples page yourself (the page from {doc}`web`):

```bash
pixi run web-dev          # wasm build, page + docs, server on http://localhost:8000
```

A few examples differ from C where a platform lacks something:
`shaders_rlgl_compute` needs OpenGL 4.3 (not in browsers, not on macOS) and shows
a message instead; in the browser `models_point_rendering` draws tiny triangles
(no point mode in OpenGL ES). How the examples were ported, and the conventions
used, is in `examples/PORTING.md`.
