package org.akovio.bench

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.media.AudioAttributes
import android.media.AudioDeviceCallback
import android.media.AudioDeviceInfo
import android.media.AudioFocusRequest
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioRecord
import android.media.AudioTrack
import android.media.MediaRecorder
import android.os.Handler
import android.os.Looper
import android.os.Process
import kotlin.concurrent.thread

/** The phone's own microphone and whatever headphones are connected. The two threads only push and pull. */
class AndroidSound(private val context: Context) : LiveSound {
    private val audio = context.getSystemService(AudioManager::class.java)
    private val main = Handler(Looper.getMainLooper())
    @Volatile private var running = false
    private var threads = emptyList<Thread>()
    private var record: AudioRecord? = null
    private var track: AudioTrack? = null
    private var focus: AudioFocusRequest? = null
    private var devices: AudioDeviceCallback? = null

    private fun headphones() = audio.getDevices(AudioManager.GET_DEVICES_OUTPUTS).firstOrNull { it.type in HEADPHONES }

    override fun problem(microphone: Boolean): String? = when {
        !microphone -> null
        context.checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED -> "No permission for the microphone"
        headphones() == null -> NO_HEADPHONES
        else -> null
    }

    override fun start(handle: Long, microphone: Boolean, stopped: (String) -> Unit): SoundStart = try {
        SoundStart(open(handle, microphone, stopped))
    } catch (e: Exception) {
        SoundStart(error = e.message ?: e.toString())
    }

    private fun open(handle: Long, microphone: Boolean, stopped: (String) -> Unit): String {
        problem(microphone)?.let { throw IllegalStateException(it) }
        running = true
        val media = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()
        val request = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setAudioAttributes(media).setOnAudioFocusChangeListener({ change ->
            if (running && (change == AudioManager.AUDIOFOCUS_LOSS || change == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT)) stopped("Another app or a call took the sound")
        }, main).build()
        check(audio.requestAudioFocus(request) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED) { "Another app holds the sound" }
        focus = request

        val least = AudioTrack.getMinBufferSize(OUT_RATE, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT)
        val out = AudioTrack.Builder().setAudioAttributes(media)
            .setAudioFormat(AudioFormat.Builder().setSampleRate(OUT_RATE).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build())
            .setPerformanceMode(AudioTrack.PERFORMANCE_MODE_LOW_LATENCY).setTransferMode(AudioTrack.MODE_STREAM).setBufferSizeInBytes(least).build()
        track = out
        headphones()?.let { out.preferredDevice = it }
        var info = ""
        if (microphone) {
            val mic = try { microphone() } catch (e: SecurityException) { throw IllegalStateException("No permission for the microphone", e) }
            record = mic
            mic.startRecording()
            check(mic.recordingState == AudioRecord.RECORDSTATE_RECORDING) { "The microphone is busy" }
            info = ", mic ${name(mic.routedDevice)}"
        }
        out.play()
        val player = thread(name = "live-out") {
            Process.setThreadPriority(Process.THREAD_PRIORITY_URGENT_AUDIO)
            val pcm = ShortArray(OUT_RATE / 100)
            while (running) {
                Native.livePull(handle, pcm)
                if (out.write(pcm, 0, pcm.size) < 0) {
                    if (running) stopped("The headphones stopped playing")
                    break
                }
            }
        }
        val listener = record?.let { mic ->
            thread(name = "live-in") {
                Process.setThreadPriority(Process.THREAD_PRIORITY_URGENT_AUDIO)
                val pcm = ShortArray(IN_RATE / 50)
                while (running) {
                    val n = mic.read(pcm, 0, pcm.size)
                    if (n > 0) Native.livePush(handle, pcm, n)
                    else if (n < 0) {
                        if (running) stopped("The microphone stopped")
                        break
                    }
                }
            }
        }
        threads = listOfNotNull(player, listener)
        val watcher = object : AudioDeviceCallback() {
            override fun onAudioDevicesRemoved(removed: Array<out AudioDeviceInfo>) {
                if (running && microphone && headphones() == null) stopped("The headphones are disconnected")
            }
        }
        audio.registerAudioDeviceCallback(watcher, main)
        devices = watcher
        return "out ${name(headphones() ?: out.routedDevice)}, buffer ${out.bufferSizeInFrames * 1000 / OUT_RATE} ms, " +
            (if (out.performanceMode == AudioTrack.PERFORMANCE_MODE_LOW_LATENCY) "low latency" else "usual latency") + info
    }

    @Throws(SecurityException::class)
    private fun microphone(): AudioRecord {
        val least = AudioRecord.getMinBufferSize(IN_RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
        val r = AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION, IN_RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, maxOf(least, IN_RATE / 5 * 2))
        check(r.state == AudioRecord.STATE_INITIALIZED) { "The microphone does not open" }
        // Otherwise a headset would bring its own microphone, and Bluetooth would drop to the quality of a call
        audio.getDevices(AudioManager.GET_DEVICES_INPUTS).firstOrNull { it.type == AudioDeviceInfo.TYPE_BUILTIN_MIC }?.let { r.preferredDevice = it }
        return r
    }

    override fun stop() {
        running = false
        track?.run { pause(); flush() }
        record?.run { if (recordingState == AudioRecord.RECORDSTATE_RECORDING) stop() }
        threads.forEach { it.join() }
        threads = emptyList()
        track?.release()
        track = null
        record?.release()
        record = null
        devices?.let { audio.unregisterAudioDeviceCallback(it) }
        devices = null
        focus?.let { audio.abandonAudioFocusRequest(it) }
        focus = null
    }

    private fun name(d: AudioDeviceInfo?) = d?.let { "${it.productName} (type ${it.type})" } ?: "unknown"

    private companion object {
        const val IN_RATE = 16000
        const val OUT_RATE = 48000
        const val NO_HEADPHONES = "Connect headphones first: without them the phone would hear its own voice"
        val HEADPHONES = setOf(AudioDeviceInfo.TYPE_WIRED_HEADPHONES, AudioDeviceInfo.TYPE_WIRED_HEADSET, AudioDeviceInfo.TYPE_USB_HEADSET, AudioDeviceInfo.TYPE_USB_DEVICE,
            AudioDeviceInfo.TYPE_BLUETOOTH_A2DP, AudioDeviceInfo.TYPE_HEARING_AID, 26 /* TYPE_BLE_HEADSET, Android 12 */)
    }
}
