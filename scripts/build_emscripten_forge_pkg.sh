#!/bin/bash
# Build the emscripten-forge package of the local checkout:
#   scripts/build_emscripten_forge_pkg.sh [wasm32|wasm64] [--out DIR] [rattler-build args]
# (--out: another output dir / local channel than emscripten_forge/output)
set -e

THIS_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
REPO_ROOT=$(cd "$THIS_DIR/.." && pwd)
ARCH=${1:-wasm32}
shift || true

EMSCRIPTEN_FORGE_DIR=$REPO_ROOT/emscripten_forge
RECIPE_DIR="$EMSCRIPTEN_FORGE_DIR/recipe"
OUTPUT_DIR="$EMSCRIPTEN_FORGE_DIR/output"
if [ "$1" == "--out" ]; then
    OUTPUT_DIR=$2
    shift 2
fi

# only the relevant parts of the repo are the source of the package
RECIPE_SRC_DIR="$EMSCRIPTEN_FORGE_DIR/recipe_src"
rm -rf "$RECIPE_SRC_DIR"
mkdir -p "$RECIPE_SRC_DIR"
cp -r "$REPO_ROOT/src"            "$RECIPE_SRC_DIR/src"
cp    "$REPO_ROOT/CMakeLists.txt" "$RECIPE_SRC_DIR/"
cp    "$REPO_ROOT/LICENSE"        "$RECIPE_SRC_DIR/"
cp    "$REPO_ROOT/pyproject.toml" "$RECIPE_SRC_DIR/"
cp    "$REPO_ROOT/README.md"      "$RECIPE_SRC_DIR/"  # (pyproject.toml's readme)
cp -r "$REPO_ROOT/licenses"       "$RECIPE_SRC_DIR/licenses"  # (pyproject.toml's license-files)
# no native in-place builds in the package
find "$RECIPE_SRC_DIR" -name "*.so" -delete

VERSION=$(sed -n 's/^version = "\(.*\)"/\1/p' "$REPO_ROOT/pyproject.toml" | head -n 1)
echo "praylib version: $VERSION"

sed -e "s|PATH_PLACEHOLDER_TO_BE_REPLACED|$RECIPE_SRC_DIR|g" \
    -e "s|VERSION_PLACEHOLDER_TO_BE_REPLACED|$VERSION|g" \
    "$RECIPE_DIR/recipe.yaml.template" > "$RECIPE_DIR/recipe.yaml"

# pinnings from the emscripten-6x branch of the recipes repo
VARIANT_FILE="$EMSCRIPTEN_FORGE_DIR/variant-6x.yaml"
if [ ! -f "$VARIANT_FILE" ]; then
    curl -o "$VARIANT_FILE" "https://raw.githubusercontent.com/emscripten-forge/recipes/refs/heads/emscripten-6x/variant.yaml"
fi

rattler-build build \
    --package-format tar-bz2 \
    -c https://repo.prefix.dev/emscripten-forge/6x \
    -c microsoft \
    -c conda-forge \
    --target-platform "emscripten-$ARCH" \
    -m "$VARIANT_FILE" \
    --recipe "$RECIPE_DIR" \
    --output-dir "$OUTPUT_DIR" \
    "$@"
