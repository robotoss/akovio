package org.akovio.bench.app

import android.Manifest
import android.app.Activity
import android.content.pm.PackageManager
import android.os.Bundle
import android.view.View
import android.view.WindowManager
import android.widget.AdapterView
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.Spinner
import android.widget.TextView
import kotlinx.coroutines.Job
import org.akovio.bench.AndroidPhone
import org.akovio.bench.AndroidSound
import org.akovio.bench.Live
import org.akovio.bench.LiveChoice

class LiveActivity : Activity() {
    private lateinit var live: Live
    private var watching: Job? = null
    private var asked: LiveChoice? = null
    private val spinners by lazy { listOf(R.id.recognizer, R.id.from, R.id.to, R.id.source, R.id.minutes, R.id.voice).map { findViewById<Spinner>(it) } }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.live)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        live = Live(AndroidPhone(applicationContext), AndroidSound(applicationContext))
        val (recognizer, from, to, source, minutes) = spinners
        val voice = spinners[5]
        fill(recognizer, LiveChoice.recognizers)
        fill(source, listOf(LiveChoice.MIC, LiveChoice.RECORDINGS))
        fill(minutes, listOf("0", "10", "60")) { if (it == "0") "no limit" else "$it min" }
        fun voices() = fill(voice, LiveChoice.voices(to.value))
        fun targets() { fill(to, LiveChoice.targets(from.value)); voices() }
        fun languages() { fill(from, LiveChoice.languages(recognizer.value)); targets() }
        languages()
        recognizer.onPick { languages() }
        from.onPick { targets() }
        to.onPick { voices() }

        val button = findViewById<Button>(R.id.start)
        var running = false
        button.setOnClickListener {
            if (running) live.stop()
            else begin(LiveChoice(recognizer.value, from.value, to.value, source.value, minutes.value.toInt(), voice.value))
        }
        watching = live.watch { s ->
            running = s.running
            button.text = if (s.running) "Stop" else "Start"
            findViewById<View>(R.id.choices).visibility = if (s.running) View.GONE else View.VISIBLE
            show(R.id.status, if (s.seconds > 0) "${s.status}, ${s.seconds / 60}:${(s.seconds % 60).toString().padStart(2, '0')}" else s.status)
            show(R.id.lag, if (s.lateMs < 0) "" else "Behind ${s.lateMs / 100 / 10.0} s, still to say ${s.waitingMs / 100 / 10.0} s")
            show(R.id.heard, s.heard)
            show(R.id.said, s.said)
        }
        if (savedInstanceState == null) intent.getStringExtra("live")?.let { text ->
            val choice = LiveChoice.parse(text)
            if (choice == null) show(R.id.status, "Cannot read \"$text\"") else begin(choice)
        }
    }

    private fun begin(choice: LiveChoice) {
        if (choice.source == LiveChoice.MIC && checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            asked = choice
            requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 1)
        } else live.start(choice)
    }

    /** Without the permission, Live itself says so. */
    override fun onRequestPermissionsResult(code: Int, permissions: Array<out String>, results: IntArray) {
        asked?.let { live.start(it) }
        asked = null
    }

    /** In the background Android silences the microphone without a word. */
    override fun onStop() {
        live.interrupt("Stopped: the app left the screen")
        super.onStop()
    }

    override fun onDestroy() {
        watching?.cancel(null)
        super.onDestroy()
    }

    private fun show(id: Int, text: String) {
        val v = findViewById<TextView>(id)
        if (v.text.toString() != text) v.text = text
    }

    private class Choice(val value: String, val label: String) { override fun toString() = label }

    private val Spinner.value get() = (selectedItem as Choice).value

    private fun fill(s: Spinner, values: List<String>, label: (String) -> String = { it }) {
        val before = (s.selectedItem as? Choice)?.value
        s.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_item, values.map { Choice(it, label(it)) })
            .apply { setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item) }
        s.setSelection(maxOf(0, values.indexOf(before)))
    }

    private fun Spinner.onPick(then: () -> Unit) {
        onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onItemSelected(parent: AdapterView<*>?, view: View?, position: Int, id: Long) = then()
            override fun onNothingSelected(parent: AdapterView<*>?) = Unit
        }
    }
}
