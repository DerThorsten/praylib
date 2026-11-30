#!/bin/bash
# api/*.json: the API of raylib, raymath, rlgl and raygui, written by raylib's own
# parser (tools/rlparser) from the sources cmake fetched (pixi run configure).
# Run after a raylib / raygui update, then pixi run generate.
set -e

REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
DEPS="$REPO/.pixi/build/_deps"
RAYLIB="$DEPS/raylib-src"
RAYGUI="$DEPS/raygui-src"
PARSER="$REPO/.pixi/build/rlparser"

cc -O1 -o "$PARSER" "$RAYLIB/tools/rlparser/rlparser.c"
mkdir -p "$REPO/api"
"$PARSER" -i "$RAYLIB/src/raylib.h"  -o "$REPO/api/raylib_api.json"  -f JSON -d RLAPI
"$PARSER" -i "$RAYLIB/src/raymath.h" -o "$REPO/api/raymath_api.json" -f JSON -d RMAPI
"$PARSER" -i "$RAYLIB/src/rlgl.h"    -o "$REPO/api/rlgl_api.json"    -f JSON -d RLAPI -t "RLGL IMPLEMENTATION"
"$PARSER" -i "$RAYLIB/src/rcamera.h" -o "$REPO/api/rcamera_api.json" -f JSON -d RLAPI -t "CAMERA IMPLEMENTATION"
"$PARSER" -i "$RAYGUI/src/raygui.h"  -o "$REPO/api/raygui_api.json"  -f JSON -d RAYGUIAPI -t "RAYGUI IMPLEMENTATION"
