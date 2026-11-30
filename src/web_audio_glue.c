// Emscripten only. miniaudio's (raudio's) WebAudio backend calls three of its C
// functions from JavaScript by their global names (_ma_device_...). In a side
// module these are not JavaScript names (the dynamic linker keeps side module
// exports to itself), so the first audio callback threw "... is not defined".
// At load time we publish them as globals, from their function table entries.
#include <emscripten.h>

void ma_device__on_notification_unlocked(void* device);
void ma_device_process_pcm_frames_playback__webaudio(void* device, int frame_count, float* frames);
void ma_device_process_pcm_frames_capture__webaudio(void* device, int frame_count, float* frames);

EM_JS(void, praylib_publish_miniaudio, (void* unlocked, void* playback, void* capture), {
    globalThis._ma_device__on_notification_unlocked = wasmTable.get(unlocked);
    globalThis._ma_device_process_pcm_frames_playback__webaudio = wasmTable.get(playback);
    globalThis._ma_device_process_pcm_frames_capture__webaudio = wasmTable.get(capture);
});

__attribute__((constructor)) static void praylib_web_audio_glue(void)
{
    praylib_publish_miniaudio((void*) ma_device__on_notification_unlocked,
                              (void*) ma_device_process_pcm_frames_playback__webaudio,
                              (void*) ma_device_process_pcm_frames_capture__webaudio);
}
