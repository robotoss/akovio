package org.akovio.bench.app

import android.app.Activity
import android.content.Intent
import android.os.Bundle
import android.view.View
import android.view.WindowManager
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.ListView
import android.widget.TextView
import kotlinx.coroutines.Job
import org.akovio.bench.AndroidPhone
import org.akovio.bench.Bench

/**
 * `adb shell am start -n org.akovio.bench/.app.MainActivity --es run ID` starts a run at once,
 * `--es live "tinyasr el ru mic 0"` the live translation, see LiveChoice.
 */
class MainActivity : Activity() {
    private var watching: Job? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.main)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        val bench = Bench(AndroidPhone(applicationContext))
        val list = findViewById<ListView>(R.id.runs)
        list.setOnItemClickListener { parent, _, i, _ -> bench.start(parent.getItemAtPosition(i) as String) }
        val live = findViewById<Button>(R.id.live)
        fun openLive(choice: String?) = startActivity(Intent(this, LiveActivity::class.java).putExtra("live", choice))
        live.setOnClickListener { openLive(null) }
        var shown = emptyList<String>()
        watching = bench.watch { s ->
            findViewById<TextView>(R.id.run).text = s.run ?: "Akovio Bench"
            findViewById<TextView>(R.id.status).text = s.status
            findViewById<TextView>(R.id.last).text = s.last
            list.visibility = if (s.busy) View.GONE else View.VISIBLE
            live.visibility = list.visibility
            if (s.runs != shown) {
                shown = s.runs
                list.adapter = ArrayAdapter(this, android.R.layout.simple_list_item_1, shown)
            }
        }
        bench.start(intent.getStringExtra("run"))
        if (savedInstanceState == null) intent.getStringExtra("live")?.let { openLive(it) }
    }

    override fun onDestroy() {
        watching?.cancel(null)
        super.onDestroy()
    }
}
