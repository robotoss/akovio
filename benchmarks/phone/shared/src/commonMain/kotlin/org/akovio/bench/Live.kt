package org.akovio.bench

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.IO
import kotlinx.coroutines.Job
import kotlinx.coroutines.MainScope
import kotlinx.coroutines.cancelAndJoin
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.serialization.Serializable
import kotlinx.serialization.encodeToString
import kotlin.time.Clock
import kotlin.time.Duration.Companion.milliseconds
import kotlin.time.Duration.Companion.minutes
import kotlin.time.Duration.Companion.seconds
import kotlin.time.DurationUnit
import kotlin.time.ExperimentalTime
import kotlin.time.TimeSource

/** The ab_live_* part of bench.h. The sound callbacks of a phone take [handle] and call push and pull themselves. */
interface LiveEngine {
    val handle: Long
    fun push(pcm: ShortArray, count: Int)
    fun event(): String?
    fun close()
}

/** Either [info], what the phone plays to and hears with, or [error]. */
data class SoundStart(val info: String = "", val error: String? = null)

/** Microphone and headphones of a phone. */
interface LiveSound {
    /** Why it cannot start now, or null. */
    fun problem(microphone: Boolean): String?
    /** [stopped] is called with the reason if the system takes the sound away. */
    fun start(handle: Long, microphone: Boolean, stopped: (String) -> Unit): SoundStart
    /** After it returns nothing touches the handle. */
    fun stop()
}

/** As text: "KIND SRC TGT SOURCE MINUTES VOICE", such as "tinyasr el ru mic 0 roman". SOURCE is mic or recordings; 0 minutes is no limit. */
data class LiveChoice(val recognizer: String, val from: String, val to: String, val source: String = MIC, val minutes: Int = 0, val voice: String = voices(to).firstOrNull().orEmpty()) {
    val problem: String?
        get() = when {
            recognizer !in LANGUAGES -> "Unknown recognizer $recognizer"
            from !in languages(recognizer) -> "$recognizer does not know $from"
            to !in ALL || to == from -> "Cannot translate $from to $to"
            source != MIC && source != RECORDINGS -> "Unknown source $source"
            minutes < 0 -> "Bad number of minutes"
            voice !in voices(to) -> "No voice $voice in $to"
            else -> null
        }
    /** What bench.h calls tgt. */
    val target get() = "$to-${VOICES.getValue(to)[voice]}"
    val name get() = "live_${recognizer}_$from-${to}_$source"

    companion object {
        const val MIC = "mic"
        const val RECORDINGS = "recordings"
        private val ALL = listOf("el", "ru", "en", "es")
        private val LANGUAGES = mapOf("tinyasr" to ALL, "cohere-nano" to listOf("el", "en", "es"), "gigaam-v4" to listOf("ru", "en"), "gigaam-multi" to listOf("ru", "en", "es"))
        private val VOICES = mapOf(
            "ru" to mapOf("ekaterina" to 16, "roman" to 43),
            "el" to mapOf("male" to 8, "female" to 4),
            "en" to mapOf("female" to 3, "male" to 5),
            "es" to mapOf("male" to 8, "female" to 4),
        )
        fun voices(to: String): List<String> = VOICES[to]?.keys?.toList().orEmpty()
        val recognizers get() = LANGUAGES.keys.toList()
        fun languages(recognizer: String): List<String> = LANGUAGES[recognizer].orEmpty()
        fun targets(from: String): List<String> = ALL - from
        fun parse(text: String): LiveChoice? {
            val p = text.trim().split(Regex("\\s+"))
            if (p.size !in 3..6) return null
            return LiveChoice(p[0], p[1], p[2], p.getOrElse(3) { MIC }, p.getOrElse(4) { "0" }.toIntOrNull() ?: return null, p.getOrElse(5) { voices(p[2]).firstOrNull().orEmpty() })
        }
    }
}

data class LiveState(
    val status: String = "Ready",
    val running: Boolean = false,
    val heard: String = "",
    val said: String = "",
    /** From the end of the last word to the first sound in the headphones, ms; -1 before the first phrase. */
    val lateMs: Int = -1,
    val waitingMs: Int = 0,
    val seconds: Int = 0,
)

@Serializable
internal data class LiveEvent(
    /** Since the start of the sound, s. */
    val at: Double = 0.0,
    val heard: String = "",
    val said: String = "",
    val pieceSeconds: Double = 0.0,
    val asrMs: Double = 0.0,
    val mtMs: Double = 0.0,
    val voiceMs: Double = 0.0,
    val lateMs: Double = 0.0,
    val waitingMs: Double = 0.0,
    val error: String? = null,
)

@Serializable
internal data class LiveHealth(val at: Double, val health: Health)

@Serializable
internal data class LiveLog(
    val run: String,
    val phone: String,
    val system: String,
    val recognizer: String,
    val from: String,
    val to: String,
    val source: String,
    val minutes: Int,
    val voice: String,
    val threads: Int,
    /** UTC. */
    val started: String,
    val loadMs: Double = 0.0,
    val sound: String = "",
    val seconds: Double = 0.0,
    val events: List<LiveEvent> = emptyList(),
    val health: List<LiveHealth> = emptyList(),
    val error: String? = null,
    /** Reached the last minute or was stopped by hand. */
    val finished: Boolean = false,
)

/** The whole translation as a person would use it: speech in, speech out. */
@OptIn(ExperimentalTime::class)
class Live(private val phone: Phone, private val sound: LiveSound) {
    private val scope: CoroutineScope = MainScope()
    private val _state = MutableStateFlow(LiveState())
    val state: StateFlow<LiveState> = _state.asStateFlow()
    private val end = MutableStateFlow<End?>(null)

    private data class End(val reason: String, val byHand: Boolean)

    /** For Swift, which cannot collect a Flow by itself. */
    fun watch(onEach: (LiveState) -> Unit): Job = scope.launch { state.collect { onEach(it) } }

    /** Call from the main thread. */
    fun start(choice: LiveChoice) {
        if (_state.value.running) return
        val problem = choice.problem ?: sound.problem(choice.source == LiveChoice.MIC)
        if (problem != null) {
            _state.value = LiveState(problem)
            return
        }
        end.value = null
        _state.value = LiveState("Loading", running = true)
        scope.launch(Dispatchers.IO) { run(choice) }
    }

    fun stop() = finish("Stopped", true)

    /** The screen is gone or the system took the sound: the run is over, but not as planned. */
    fun interrupt(reason: String) = finish(reason, false)

    private fun finish(reason: String, byHand: Boolean) {
        if (_state.value.running) end.compareAndSet(null, End(reason, byHand))
    }

    private suspend fun run(choice: LiveChoice) {
        val path = "${phone.home}/results/${choice.name}.json"
        var log = LiveLog(choice.name, phone.name, phone.system, choice.recognizer, choice.from, choice.to, choice.source, choice.minutes, choice.voice, THREADS, Clock.System.now().toString())
        val events = mutableListOf<LiveEvent>()
        val health = mutableListOf<LiveHealth>()
        fun save() = phone.write(path, json.encodeToString(log.copy(events = events.toList(), health = health.toList())))
        var engine: LiveEngine? = null
        var sounding = false
        var status = "Stopped"
        try {
            keepPrevious(choice, path)
            save()  // if the system kills the app, this file without "finished" shows it
            val files = if (choice.source == LiveChoice.RECORDINGS) recordings(choice.from) else emptyList()
            val loading = TimeSource.Monotonic.markNow()
            engine = phone.openLive(choice, "${phone.home}/models", THREADS)
            log = log.copy(loadMs = loading.elapsedNow().toDouble(DurationUnit.MILLISECONDS))
            val begin = TimeSource.Monotonic.markNow()
            fun at() = begin.elapsedNow().toDouble(DurationUnit.SECONDS)
            if (end.value == null) {
                sounding = true
                val started = sound.start(engine.handle, choice.source == LiveChoice.MIC) { interrupt(it) }
                check(started.error == null) { started.error.orEmpty() }
                log = log.copy(sound = started.info)
            }
            _state.value = _state.value.copy(status = if (files.isEmpty()) "Listening" else "Playing recordings")
            coroutineScope {
                val feeder = if (files.isEmpty()) null else launch(Dispatchers.IO) { feed(engine, files) }
                var checked = -CHECK
                while (end.value == null) {
                    while (true) {
                        val e = json.decodeFromString<LiveEvent>(engine.event() ?: break).copy(at = at())
                        events += e
                        _state.value = if (e.error != null) _state.value.copy(status = "Error: ${e.error}")
                            else _state.value.copy(heard = e.heard, said = e.said, lateMs = e.lateMs.toInt(), waitingMs = e.waitingMs.toInt())
                    }
                    val now = at()
                    _state.value = _state.value.copy(seconds = now.toInt())
                    if (now - checked >= CHECK) {
                        checked = now
                        health += LiveHealth(now, phone.health())
                        log = log.copy(seconds = now)
                        save()
                    }
                    if (choice.minutes > 0 && begin.elapsedNow() >= choice.minutes.minutes) finish("Done", true)
                    delay(100.milliseconds)
                }
                feeder?.cancelAndJoin()
            }
            val over = checkNotNull(end.value)
            status = over.reason
            health += LiveHealth(at(), phone.health())
            log = log.copy(seconds = at(), finished = over.byHand, error = if (over.byHand) null else over.reason)
        } catch (e: Exception) {
            status = "Failed: ${e.message ?: e}"
            log = log.copy(error = e.message ?: e.toString())
        } finally {
            if (sounding) sound.stop()
            engine?.close()
        }
        try { save() } catch (e: Exception) { status += ". The log is not saved: ${e.message}" }
        _state.value = _state.value.copy(status = status, running = false)
    }

    /** The last log always has the same name; the one before it gets its start time added. */
    private fun keepPrevious(choice: LiveChoice, path: String) {
        val old = try { phone.read(path) } catch (_: Exception) { return }
        val started = Regex("\"started\":\"([^\"]+)\"").find(old)?.groupValues?.get(1) ?: return
        phone.write("${phone.home}/results/${choice.name}_${started.substringBefore('.').filter { it.isLetterOrDigit() }}.json", old)
    }

    private fun recordings(lang: String): List<String> {
        val files = json.decodeFromString<Plan>(phone.read("${phone.home}/plan.json")).runs
            .filter { it.steps.first().lang == lang }.flatMap { it.items }.map { it.file }.filter { it.isNotEmpty() }.distinct()
        check(files.isNotEmpty()) { "No recordings in $lang" }
        return files
    }

    /** At the speed of speech: a piece is given when it would have been spoken. */
    private suspend fun feed(engine: LiveEngine, files: List<String>) = coroutineScope {
        val begin = TimeSource.Monotonic.markNow()
        var given = 0L
        var i = 0
        while (isActive) {
            val pcm = phone.pcm("${phone.home}/${files[i++ % files.size]}")
            check(pcm.isNotEmpty()) { "An empty recording" }
            for (from in pcm.indices step PIECE) {
                val piece = pcm.copyOfRange(from, minOf(from + PIECE, pcm.size))
                given += piece.size
                delay((given * 1000 / 16000).milliseconds - begin.elapsedNow())
                engine.push(piece, piece.size)
            }
        }
    }

    private companion object {
        const val THREADS = 4
        const val PIECE = 320  // 20 ms, like a microphone
        val CHECK = 30.seconds.toDouble(DurationUnit.SECONDS)
    }
}
