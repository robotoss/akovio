pub use {tinyasr, tinytranslate};

use pokka_core::audio::filter_silence_stop;
use pokka_core::{GenParams, Runtime, SilenceStopMonitor};
use std::ffi::{c_char, CStr};

/// Pokka has no C interface of its own. These three functions are declared again in bench.cpp.
pub struct Voice {
    runtime: Runtime,
    latents: Vec<f32>,
}

unsafe fn text<'a>(p: *const c_char) -> &'a str {
    CStr::from_ptr(p).to_str().unwrap_or("")
}

#[no_mangle]
pub unsafe extern "C" fn bench_pokka_open(dir: *const c_char, voice: *const c_char) -> *mut Voice {
    // The Python package runs the CPU with the 8-bit flow head too
    let Ok(runtime) = Runtime::new(text(dir), true, "cpu") else { return std::ptr::null_mut() };
    let Ok(latents) = runtime.resolve_voice(text(voice), None).map(|(_, v)| v.to_vec()) else { return std::ptr::null_mut() };
    Box::into_raw(Box::new(Voice { runtime, latents }))
}

/// `emit` gets every piece of sound as soon as it is ready. Longer silence than `max_silence` samples
/// ends the phrase; 0 means no limit. Returns false on failure.
#[no_mangle]
pub unsafe extern "C" fn bench_pokka_speak(
    v: *const Voice,
    ids: *const u32,
    count: usize,
    max_steps: usize,
    max_silence: usize,
    emit: extern "C" fn(*mut std::ffi::c_void, *const f32, usize),
    user: *mut std::ffi::c_void,
) -> bool {
    let v = &*v;
    let params = GenParams { max_steps, ..GenParams::default() };
    let mut monitor = (max_silence > 0).then(|| SilenceStopMonitor::new(max_silence));
    v.runtime
        .stream(std::slice::from_raw_parts(ids, count), &v.latents, &params, |pcm| {
            let (keep, go_on) = filter_silence_stop(&mut monitor, pcm);
            emit(user, keep.as_ptr(), keep.len());
            go_on
        })
        .is_ok()
}

#[no_mangle]
pub unsafe extern "C" fn bench_pokka_close(v: *mut Voice) {
    drop(Box::from_raw(v));
}
