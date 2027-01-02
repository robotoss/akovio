package org.akovio.bench

import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.os.BatteryManager
import android.os.Build
import android.os.PowerManager
import java.io.File

internal object Native {
    init { System.loadLibrary("bench") }
    external fun open(kind: ByteArray, lang: ByteArray, models: ByteArray, threads: Int): Long
    external fun audio(engine: Long, path: ByteArray, paced: Boolean): ByteArray?
    external fun text(engine: Long, text: ByteArray): ByteArray?
    external fun info(engine: Long): ByteArray
    external fun close(engine: Long)
    external fun peakMb(): Double
}

private class NativeEngine(private val p: Long) : Engine {
    override val backend = Native.info(p).decodeToString()
    override fun audio(path: String, paced: Boolean) = checkNotNull(Native.audio(p, path.encodeToByteArray(), paced)).decodeToString()
    override fun text(text: String) = checkNotNull(Native.text(p, text.encodeToByteArray())) { "no translation" }.decodeToString()
    override fun close() = Native.close(p)
}

class AndroidPhone(private val context: Context) : Phone {
    override val name = "${Build.MANUFACTURER} ${Build.MODEL}"
    override val system = "Android ${Build.VERSION.RELEASE} ${Build.VERSION.INCREMENTAL}"
    override val home: String = checkNotNull(context.getExternalFilesDir(null)).path

    override fun health(): Health {
        val battery = context.registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
        val heat = when (context.getSystemService(PowerManager::class.java).currentThermalStatus) {
            PowerManager.THERMAL_STATUS_NONE -> "none"
            PowerManager.THERMAL_STATUS_LIGHT -> "light"
            PowerManager.THERMAL_STATUS_MODERATE -> "moderate"
            PowerManager.THERMAL_STATUS_SEVERE -> "severe"
            else -> "critical"
        }
        return Health(heat, battery?.getIntExtra(BatteryManager.EXTRA_LEVEL, -1) ?: -1,
            battery?.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, -10)?.div(10.0) ?: -1.0,
            (battery?.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) ?: 0) != 0, Native.peakMb())
    }

    override fun open(step: Step, models: String, threads: Int): Engine =
        NativeEngine(Native.open(step.engine.encodeToByteArray(), step.lang.encodeToByteArray(), models.encodeToByteArray(), threads))

    override fun read(path: String) = File(path).readText()
    override fun write(path: String, text: String) { File(path).apply { parentFile?.mkdirs() }.writeText(text) }
}
