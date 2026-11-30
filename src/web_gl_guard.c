// Emscripten only. rlgl sets vertex attributes a shader does not have
// (location -1, e.g. the normals of the default shader). Plain GL / WebGL
// ignores that with GL_INVALID_VALUE, but the client side buffer emulation of
// a runtime linked with -sFULL_ES2 / -sFULL_ES3 (pyjs) throws a JS TypeError.
// raylib is linked statically into this side module, so its calls bind to
// these guards, which forward to the runtime.
#include <GLES2/gl2.h>

void emscripten_glVertexAttribPointer(GLuint, GLint, GLenum, GLboolean, GLsizei, const void*);
void emscripten_glEnableVertexAttribArray(GLuint);
void emscripten_glDisableVertexAttribArray(GLuint);

void glVertexAttribPointer(GLuint index, GLint size, GLenum type, GLboolean normalized, GLsizei stride, const void* pointer)
{
    if ((GLint) index >= 0) emscripten_glVertexAttribPointer(index, size, type, normalized, stride, pointer);
}

void glEnableVertexAttribArray(GLuint index)
{
    if ((GLint) index >= 0) emscripten_glEnableVertexAttribArray(index);
}

void glDisableVertexAttribArray(GLuint index)
{
    if ((GLint) index >= 0) emscripten_glDisableVertexAttribArray(index);
}
