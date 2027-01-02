@file:OptIn(kotlinx.cinterop.ExperimentalForeignApi::class, kotlinx.cinterop.BetaInteropApi::class)

package org.akovio.bench

import kotlinx.cinterop.ByteVar
import kotlinx.cinterop.CPointer
import kotlinx.cinterop.allocArray
import kotlinx.cinterop.memScoped
import kotlinx.cinterop.addressOf
import kotlinx.cinterop.toKString
import kotlinx.cinterop.toLong
import kotlinx.cinterop.usePinned
import org.akovio.bench.native.ab_audio
import org.akovio.bench.native.ab_close
import cnames.structs.ab_engine
import cnames.structs.ab_live
import org.akovio.bench.native.ab_info
import org.akovio.bench.native.ab_live_close
import org.akovio.bench.native.ab_live_event
import org.akovio.bench.native.ab_live_open
import org.akovio.bench.native.ab_live_push
import org.akovio.bench.native.ab_open
import org.akovio.bench.native.ab_peak_mb
import org.akovio.bench.native.ab_string_free
import org.akovio.bench.native.ab_text
import platform.Foundation.NSData
import platform.Foundation.NSDocumentDirectory
import platform.Foundation.NSFileManager
import platform.Foundation.NSProcessInfo
import platform.Foundation.NSProcessInfoThermalState
import platform.Foundation.NSSearchPathForDirectoriesInDomains
import platform.Foundation.NSString
import platform.Foundation.NSUTF8StringEncoding
import platform.Foundation.NSUserDomainMask
import platform.Foundation.create
import platform.Foundation.dataWithContentsOfFile
import platform.Foundation.stringByDeletingLastPathComponent
import platform.Foundation.stringWithContentsOfFile
import platform.Foundation.thermalState
import platform.Foundation.writeToFile
import platform.UIKit.UIDevice
import platform.UIKit.UIDeviceBatteryState
import platform.posix.memcpy

private class NativeEngine(private val p: CPointer<ab_engine>) : Engine {
    override val backend = ab_info(p)?.toKString().orEmpty()
    override fun audio(path: String, paced: Boolean) = take(ab_audio(p, path, if (paced) 1 else 0))
    override fun text(text: String) = take(ab_text(p, text))
    override fun close() = ab_close(p)
    private fun take(s: CPointer<ByteVar>?): String {
        checkNotNull(s) { "no translation" }
        return s.toKString().also { ab_string_free(s) }
    }
}

private class NativeLive(private val p: CPointer<ab_live>) : LiveEngine {
    override val handle = p.toLong()
    override fun push(pcm: ShortArray, count: Int) { if (count > 0) pcm.usePinned { ab_live_push(p, it.addressOf(0), count) } }
    override fun event(): String? = ab_live_event(p)?.let { s -> s.toKString().also { ab_string_free(s) } }
    override fun close() = ab_live_close(p)
}

class ApplePhone : Phone {
    override val name = "${UIDevice.currentDevice.model} ${NSProcessInfo.processInfo.environment["SIMULATOR_MODEL_IDENTIFIER"] ?: ""}".trim()
    override val system = "iOS ${NSProcessInfo.processInfo.operatingSystemVersionString}"
    override val home = NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, true).first() as String

    init { UIDevice.currentDevice.batteryMonitoringEnabled = true }

    override fun health(): Health {
        val heat = when (NSProcessInfo.processInfo.thermalState) {
            NSProcessInfoThermalState.NSProcessInfoThermalStateNominal -> "none"
            NSProcessInfoThermalState.NSProcessInfoThermalStateFair -> "light"
            NSProcessInfoThermalState.NSProcessInfoThermalStateSerious -> "severe"
            else -> "critical"
        }
        val d = UIDevice.currentDevice
        val charging = d.batteryState == UIDeviceBatteryState.UIDeviceBatteryStateCharging || d.batteryState == UIDeviceBatteryState.UIDeviceBatteryStateFull
        return Health(heat, (d.batteryLevel * 100).toInt(), -1.0, charging, ab_peak_mb())
    }

    override fun open(step: Step, models: String, threads: Int): Engine = memScoped {
        val err = allocArray<ByteVar>(500)
        NativeEngine(checkNotNull(ab_open(step.engine, step.lang, models, threads, err, 500)) { err.toKString() })
    }

    override fun openLive(choice: LiveChoice, models: String, threads: Int): LiveEngine = memScoped {
        val err = allocArray<ByteVar>(500)
        NativeLive(checkNotNull(ab_live_open(choice.recognizer, choice.from, choice.target, models, threads, err, 500)) { err.toKString() })
    }

    override fun pcm(path: String): ShortArray {
        val data = NSData.dataWithContentsOfFile(path) ?: throw IllegalStateException("cannot read $path")
        val out = ShortArray((data.length / 2u).toInt())
        if (out.isNotEmpty()) out.usePinned { memcpy(it.addressOf(0), data.bytes, out.size.toULong() * 2u) }
        return out
    }

    override fun read(path: String) =
        NSString.stringWithContentsOfFile(path, NSUTF8StringEncoding, null) ?: throw IllegalStateException("cannot read $path")

    override fun write(path: String, text: String) {
        NSFileManager.defaultManager.createDirectoryAtPath(NSString.create(string = path).stringByDeletingLastPathComponent, true, null, null)
        check(NSString.create(string = text).writeToFile(path, true, NSUTF8StringEncoding, null)) { "cannot write $path" }
    }
}
