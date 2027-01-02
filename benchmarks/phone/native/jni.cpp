#include <jni.h>

#include <string>
#include <vector>

#include "bench.h"

// Text crosses as UTF-8 bytes: the JNI string functions use a modified UTF-8.
static std::string str(JNIEnv *e, jbyteArray a) {
    std::string s(e->GetArrayLength(a), '\0');
    e->GetByteArrayRegion(a, 0, jsize(s.size()), reinterpret_cast<jbyte *>(s.data()));
    return s;
}
static jbyteArray bytes(JNIEnv *e, const std::string &s) {
    jbyteArray a = e->NewByteArray(jsize(s.size()));
    e->SetByteArrayRegion(a, 0, jsize(s.size()), reinterpret_cast<const jbyte *>(s.data()));
    return a;
}
static jbyteArray take(JNIEnv *e, char *s) {
    if (!s) return nullptr;
    jbyteArray a = bytes(e, s);
    ab_string_free(s);
    return a;
}
#define FN(ret, name) extern "C" JNIEXPORT ret JNICALL Java_org_akovio_bench_Native_##name
static ab_engine *eng(jlong p) { return reinterpret_cast<ab_engine *>(p); }

FN(jlong, open)(JNIEnv *e, jobject, jbyteArray kind, jbyteArray lang, jbyteArray models, jint threads) {
    char err[500] = "";
    auto *p = ab_open(str(e, kind).c_str(), str(e, lang).c_str(), str(e, models).c_str(), threads, err, sizeof err);
    if (!p) e->ThrowNew(e->FindClass("java/lang/IllegalStateException"), err);
    return reinterpret_cast<jlong>(p);
}
FN(jbyteArray, audio)(JNIEnv *e, jobject, jlong p, jbyteArray path, jboolean paced) { return take(e, ab_audio(eng(p), str(e, path).c_str(), paced)); }
FN(jbyteArray, text)(JNIEnv *e, jobject, jlong p, jbyteArray text) { return take(e, ab_text(eng(p), str(e, text).c_str())); }
FN(jbyteArray, info)(JNIEnv *e, jobject, jlong p) { return bytes(e, ab_info(eng(p))); }
FN(void, close)(JNIEnv *, jobject, jlong p) { ab_close(eng(p)); }
FN(jlong, liveOpen)(JNIEnv *e, jobject, jbyteArray kind, jbyteArray src, jbyteArray tgt, jbyteArray models, jint threads) {
    char err[500] = "";
    auto *p = ab_live_open(str(e, kind).c_str(), str(e, src).c_str(), str(e, tgt).c_str(), str(e, models).c_str(), threads, err, sizeof err);
    if (!p) e->ThrowNew(e->FindClass("java/lang/IllegalStateException"), err);
    return reinterpret_cast<jlong>(p);
}
static ab_live *live(jlong p) { return reinterpret_cast<ab_live *>(p); }
// Each sound thread keeps its own buffer, so that nothing is allocated while the sound runs
static int16_t *buffer(jsize n) {
    thread_local std::vector<int16_t> b;
    if (b.size() < size_t(n)) b.resize(size_t(n));
    return b.data();
}
FN(void, livePush)(JNIEnv *e, jobject, jlong p, jshortArray pcm, jint count) {
    int16_t *b = buffer(count);
    e->GetShortArrayRegion(pcm, 0, count, b);
    ab_live_push(live(p), b, count);
}
FN(jint, livePull)(JNIEnv *e, jobject, jlong p, jshortArray pcm) {
    jsize n = e->GetArrayLength(pcm);
    int16_t *b = buffer(n);
    int speech = ab_live_pull(live(p), b, n);
    e->SetShortArrayRegion(pcm, 0, n, b);
    return speech;
}
FN(jbyteArray, liveEvent)(JNIEnv *e, jobject, jlong p) { return take(e, ab_live_event(live(p))); }
FN(void, liveClose)(JNIEnv *, jobject, jlong p) { ab_live_close(live(p)); }
FN(jdouble, peakMb)(JNIEnv *, jobject) { return ab_peak_mb(); }
