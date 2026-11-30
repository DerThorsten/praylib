#version 300 es
precision highp float;
#define MAX_BONE_NUM 128

// Input vertex attributes
in vec3 vertexPosition;
in vec2 vertexTexCoord;
in vec4 vertexColor;
in vec3 vertexNormal;
in vec4 vertexBoneIndices;
in vec4 vertexBoneWeights;

// Input uniform values
uniform mat4 mvp;
uniform mat4 matNormal;
uniform mat4 boneMatrices[MAX_BONE_NUM];

// Output vertex attributes (to fragment shader)
out vec2 fragTexCoord;
out vec4 fragColor;
out vec3 fragNormal;

void main()
{
    // NOTE: raylib on OpenGL ES (WebGL) uploads the bone matrices without transposing
    // them (WebGL refuses the transpose flag): transposed here
    mat4 boneMatrix0 = transpose(boneMatrices[int(vertexBoneIndices.x)]);
    mat4 boneMatrix1 = transpose(boneMatrices[int(vertexBoneIndices.y)]);
    mat4 boneMatrix2 = transpose(boneMatrices[int(vertexBoneIndices.z)]);
    mat4 boneMatrix3 = transpose(boneMatrices[int(vertexBoneIndices.w)]);

    vec4 skinnedPosition =
        vertexBoneWeights.x*(boneMatrix0*vec4(vertexPosition, 1.0)) +
        vertexBoneWeights.y*(boneMatrix1*vec4(vertexPosition, 1.0)) +
        vertexBoneWeights.z*(boneMatrix2*vec4(vertexPosition, 1.0)) +
        vertexBoneWeights.w*(boneMatrix3*vec4(vertexPosition, 1.0));

    vec4 skinnedNormal =
        vertexBoneWeights.x*(boneMatrix0*vec4(vertexNormal, 0.0)) +
        vertexBoneWeights.y*(boneMatrix1*vec4(vertexNormal, 0.0)) +
        vertexBoneWeights.z*(boneMatrix2*vec4(vertexNormal, 0.0)) +
        vertexBoneWeights.w*(boneMatrix3*vec4(vertexNormal, 0.0));
    skinnedNormal.w = 0.0;

    fragTexCoord = vertexTexCoord;
    fragColor = vertexColor;
    fragNormal = normalize(vec3(matNormal*skinnedNormal));

    gl_Position = mvp*skinnedPosition;
}