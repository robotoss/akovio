package org.akovio.bench

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.IO
import kotlinx.coroutines.Job
import kotlinx.coroutines.MainScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.serialization.encodeToString
import kotlin.time.Duration.Companion.minutes
import kotlin.time.DurationUnit
import kotlin.time.TimeSource

/** An engine behind bench.h. */
interface Engine {
    val backend: String
    fun audio(path: String, paced: Boolean): String
    fun text(text: String): String
    fun close()
}

interface Phone {
    val name: String
    val system: String
    /** Folder with plan.json, models and audio; results go to its "results" folder. */
    val home: String
    fun health(): Health
    fun open(step: Step, models: String, threads: Int): Engine
    fun openLive(choice: LiveChoice, models: String, threads: Int): LiveEngine
    /** Raw 16-bit sound. */
    fun pcm(path: String): ShortArray
    fun read(path: String): String
    fun write(path: String, text: String)
}

data class State(val runs: List<String> = emptyList(), val run: String? = null, val status: String = "", val last: String = "", val busy: Boolean = false)

/** One run per launch: every model starts in a fresh process, and the peak memory is its own. */
class Bench(private val phone: Phone) {
    private val scope: CoroutineScope = MainScope()
    private val _state = MutableStateFlow(State())
    val state: StateFlow<State> = _state.asStateFlow()

    /** For Swift, which cannot collect a Flow by itself. */
    fun watch(onEach: (State) -> Unit): Job = scope.launch { state.collect { onEach(it) } }

    fun start(id: String?) {
        if (_state.value.busy) return
        val plan = try {
            json.decodeFromString<Plan>(phone.read("${phone.home}/plan.json"))
        } catch (e: Exception) {
            _state.value = State(status = "No plan: ${e.message}")
            return
        }
        val run = plan.runs.find { it.id == id }
        _state.value = State(plan.runs.map { it.id }, run?.id, if (id != null && run == null) "Unknown run $id" else "Ready", busy = run != null)
        if (run != null) scope.launch(Dispatchers.IO) { measure(run) }
    }

    private fun measure(run: Run) {
        var result = Result(run.id, phone.name, phone.system, run.threads, before = phone.health())
        val engines = mutableListOf<Engine>()
        fun show(status: String, last: String = "", busy: Boolean = true) {
            _state.value = _state.value.copy(status = status, last = last, busy = busy)
        }
        fun save() = phone.write("${phone.home}/results/${run.id}.json", json.encodeToString(result))
        try {
            save()  // if the system kills the app, this file without "finished" shows it
            for (step in run.steps) {
                show("Loading ${step.engine} ${step.lang}")
                val t = TimeSource.Monotonic.markNow()
                engines += phone.open(step, "${phone.home}/models", run.threads)
                result = result.copy(loadMs = result.loadMs + t.elapsedNow().toDouble(DurationUnit.MILLISECONDS), backends = result.backends + engines.last().backend)
            }
            val start = TimeSource.Monotonic.markNow()
            val lines = mutableListOf<Line>()
            var i = 0
            while (if (run.minutes > 0) start.elapsedNow() < run.minutes.minutes else i < run.items.size) {
                val item = run.items[i++ % run.items.size]
                val line = one(run, engines, item, start)
                lines += line
                show(if (run.minutes > 0) "${line.at.toInt() / 60} of ${run.minutes} min" else "$i of ${run.items.size}", line.outputs.last())
                if (i % 5 == 0) { result = result.copy(lines = lines.toList()); save() }
            }
            result = result.copy(lines = lines, after = phone.health(), finished = true)
        } catch (e: Exception) {
            result = result.copy(error = e.message ?: e.toString(), after = phone.health())
        } finally {
            engines.forEach { it.close() }
        }
        save()
        show(result.error?.let { "Failed: $it" } ?: "Done", busy = false)
    }

    private fun one(run: Run, engines: List<Engine>, item: Item, start: TimeSource.Monotonic.ValueTimeMark): Line {
        val outputs = mutableListOf<String>()
        val ms = mutableListOf<Double>()
        var heard: Heard? = null
        for ((step, engine) in run.steps.zip(engines)) {
            val t = TimeSource.Monotonic.markNow()
            if (outputs.isEmpty() && item.file.isNotEmpty()) {
                val h = json.decodeFromString<Heard>(engine.audio("${phone.home}/${item.file}", run.minutes > 0))
                h.error?.let { throw IllegalStateException(it) }
                heard = h
                outputs += plainText(step.engine, h.text)
                ms += h.ms
            } else {
                val input = outputs.lastOrNull() ?: item.text
                outputs += if (input.isBlank()) "" else engine.text(input)
                ms += t.elapsedNow().toDouble(DurationUnit.MILLISECONDS)
            }
        }
        val late = if (run.minutes > 0) heard?.let { it.late + ms.drop(1).sum() } else null
        return Line(item.id, outputs, ms, late, heard?.seconds ?: 0.0, start.elapsedNow().toDouble(DurationUnit.SECONDS), phone.health().heat)
    }
}
