package org.akovio.bench

import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.boolean
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive

/** plan.json, written by prepare.py on the Mac. */
@Serializable
data class Plan(val runs: List<Run>)

/** One launch of the app. [minutes] > 0: speech without a break at the speed of real talk. */
@Serializable
data class Run(val id: String, val steps: List<Step>, val items: List<Item>, val threads: Int = 4, val minutes: Int = 0)

@Serializable
data class Step(val engine: String, val lang: String)

@Serializable
data class Item(val id: String, val file: String = "", val text: String = "")

/** What the phone says about itself. Unknown values are -1 or empty. */
@Serializable
data class Health(val heat: String, val batteryPercent: Int, val batteryCelsius: Double, val charging: Boolean, val peakMb: Double)

@Serializable
data class Line(
    val id: String,
    val outputs: List<String>,
    /** Work of each step, ms. */
    val ms: List<Double>,
    /** From the end of the sound to the last step's text, ms. Only in runs with minutes. */
    val late: Double? = null,
    val seconds: Double = 0.0,
    /** Since the start of the run, s. */
    val at: Double,
    val heat: String,
)

@Serializable
data class Result(
    val run: String,
    val phone: String,
    val system: String,
    val threads: Int,
    val backends: List<String> = emptyList(),
    val loadMs: List<Double> = emptyList(),
    val before: Health,
    val after: Health? = null,
    val lines: List<Line> = emptyList(),
    val error: String? = null,
    val finished: Boolean = false,
)

internal val json = Json { ignoreUnknownKeys = true }

@Serializable
internal data class Heard(val text: String = "", val ms: Double = 0.0, val late: Double = 0.0, val seconds: Double = 0.0, val error: String? = null)

/** TinyASR answers with lists of words or of streaming events; the other engines answer with plain text. */
internal fun plainText(engine: String, raw: String): String {
    if (!engine.startsWith("tinyasr")) return raw.trim()
    val words = mutableListOf<Pair<String, Boolean>>()
    fun read(list: kotlinx.serialization.json.JsonArray) = list.map {
        it.jsonObject.getValue("text").jsonPrimitive.content to (it.jsonObject["join"]?.jsonPrimitive?.boolean ?: false)
    }
    val root = json.parseToJsonElement(raw).jsonObject
    root["file"]?.jsonArray?.forEach { words += read(it.jsonArray) }
    root["live"]?.jsonArray?.forEach { events ->
        for (e in events.jsonArray) {
            val fields = e.jsonObject
            when (fields["type"]?.jsonPrimitive?.content) {
                "commit" -> words += read(fields.getValue("words").jsonArray)
                "replace" -> { words.clear(); words += read(fields.getValue("words").jsonArray) }
            }
        }
    }
    return words.joinToString("") { (text, join) -> if (join) text else " $text" }.trim()
}
