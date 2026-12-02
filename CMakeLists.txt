cmake_minimum_required(VERSION 3.22)
project(praylib)
include(FetchContent)

# native: conda-forge has no raylib, fetch and build it.
# emscripten: raylib-static of emscripten-forge ($PREFIX/lib/libraylib.a)
option(FETCH_RAYLIB "Download and build raylib" OFF)

if(EMSCRIPTEN)
    find_package(Python COMPONENTS Interpreter Development REQUIRED)
else()
    find_package(Python 3.9
        REQUIRED COMPONENTS Interpreter Development.Module
        OPTIONAL_COMPONENTS Development.SABIModule)
endif()

if(FETCH_RAYLIB)
    set(CMAKE_POSITION_INDEPENDENT_CODE ON)
    set(BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
    FetchContent_Declare(
        raylib
        GIT_REPOSITORY "https://github.com/raysan5/raylib.git"
        GIT_TAG "6.2"
        GIT_SHALLOW TRUE
        GIT_PROGRESS TRUE
    )
    # raygui: a single header (SOURCE_SUBDIR: nothing to add_subdirectory)
    FetchContent_Declare(
        raygui
        GIT_REPOSITORY "https://github.com/raysan5/raygui.git"
        GIT_TAG "5.0"
        GIT_SHALLOW TRUE
        SOURCE_SUBDIR none
    )
    FetchContent_MakeAvailable(raylib raygui)
    # HDR images (.hdr, float data): off in raylib's config.h, on as in the
    # emscripten-forge raylib-static
    target_compile_definitions(raylib PRIVATE SUPPORT_FILEFORMAT_HDR=1)
elseif(NOT EMSCRIPTEN)
    find_package(raylib REQUIRED)
endif()

if(NOT nanobind_DIR)
    execute_process(
        COMMAND "${Python_EXECUTABLE}" -m nanobind --cmake_dir
        OUTPUT_STRIP_TRAILING_WHITESPACE OUTPUT_VARIABLE nanobind_DIR)
endif()
find_package(nanobind CONFIG REQUIRED)

set(PY_SOURCES
    src/main.cpp
    # scripts/generate_bindings.py
    src/generated/raylib.cpp
    src/generated/raymath.cpp
    src/generated/rlgl.cpp
    src/generated/raygui.cpp
    src/generated/rcamera.cpp
    src/manual/raylib.cpp
    src/manual/raygui.cpp
    src/manual/rlgl.cpp
    src/raygui_impl.c
)

if(EMSCRIPTEN)
    # a side module of the pyjs runtime (which has GL + GLFW, pyjs >= 6.2).
    # NOSTRIP: stripping removes the dylink section
    nanobind_add_module(_praylib NOSTRIP ${PY_SOURCES} src/web_gl_guard.c src/web_audio_glue.c)
    target_compile_definitions(_praylib PRIVATE PLATFORM_WEB)
    # -Bsymbolic: our nanobind binds to itself, not to the (other) nanobind
    # the pyjs runtime exports
    target_link_options(_praylib PRIVATE "SHELL: -sSIDE_MODULE=1" "-Wl,-Bsymbolic")
    # the emscripten env with raylib-static / raygui (cached: re-configures by ninja
    # run without the PREFIX of the first configure)
    set(WASM_PREFIX "$ENV{PREFIX}" CACHE PATH "the emscripten environment with raylib-static")
    target_link_libraries(_praylib PRIVATE ${WASM_PREFIX}/lib/libraylib.a)
    target_include_directories(_praylib PRIVATE ${WASM_PREFIX}/include)
else()
    nanobind_add_module(_praylib STABLE_ABI ${PY_SOURCES})
    target_link_libraries(_praylib PRIVATE raylib)
    if(FETCH_RAYLIB)
        target_include_directories(_praylib PRIVATE ${raygui_SOURCE_DIR}/src)
    endif()
endif()
target_include_directories(_praylib PRIVATE ${CMAKE_SOURCE_DIR}/src/)

if(DEFINED SKBUILD)
    # component python: the wheel gets only these (pyproject.toml install.components),
    # not the install rules of the fetched raylib (headers, libraylib.a)
    install(TARGETS _praylib LIBRARY DESTINATION ${SKBUILD_PROJECT_NAME} COMPONENT python)
    # the browser package: without the tools that build a page (deploy.py, web/)
    set(NOT_IN_BROWSER "")
    if(EMSCRIPTEN)
        set(NOT_IN_BROWSER PATTERN "deploy.py" EXCLUDE PATTERN "web" EXCLUDE)
    endif()
    install(DIRECTORY ${CMAKE_SOURCE_DIR}/src/module/praylib/ DESTINATION ${SKBUILD_PROJECT_NAME}
            COMPONENT python
            PATTERN "_praylib*.so" EXCLUDE
            PATTERN "__pycache__" EXCLUDE
            ${NOT_IN_BROWSER})
elseif(NOT EMSCRIPTEN)
    # in-place build: the extension next to the python sources (the wasm build
    # stays in its build dir: deploy.py --praylib <build dir>)
    add_custom_command(TARGET _praylib POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy $<TARGET_FILE:_praylib> ${CMAKE_SOURCE_DIR}/src/module/praylib
        COMMENT "Copying _praylib to python package directory"
    )
endif()
