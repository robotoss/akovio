#include <jni.h>

#include <string>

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
FN(jdouble, peakMb)(JNIEnv *, jobject) { return ab_peak_mb(); }
