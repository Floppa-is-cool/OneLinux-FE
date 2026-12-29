package com.fahadali.oneos.ui

import android.content.Context
import com.oneos.linux.root.RootShell
import java.io.File
import java.util.concurrent.Executors

/** Runs in the foreground Android session. Never arms a desktop renderer. */
internal object RadvDiagnostic {
    private val worker = Executors.newSingleThreadExecutor()
    private val modes = listOf("device", "compute", "triangle", "zink", "x11")
    private fun state(context: Context) = context.getSharedPreferences("radv1", Context.MODE_PRIVATE)
    fun report(context: Context) = state(context).getString("report", null)

    @Synchronized fun start(context: Context, mode: String, done: (String) -> Unit): Boolean {
        val app = context.applicationContext
        val prefs = state(app)
        if (mode !in modes || DeviceGate.reason(app) != null || prefs.getBoolean("stop", false)) return false
        if (!prefs.edit().putBoolean("stop",true)
                .putString("report","$mode started or interrupted. Do not retry.").commit()) return false
        worker.execute {
            val result = runCatching {
                val dir = File(app.cacheDir, "radv1")
                val payload = File(dir, "out")
                check(payload.mkdirs() || payload.isDirectory)
                val entries = requireNotNull(app.assets.list("radv/out"))
                check(entries.isNotEmpty())
                for (file in entries.map { "out/$it" } + "run.sh") {
                    app.assets.open("radv/$file").use { input ->
                        File(dir,file).outputStream().use { input.copyTo(it) }
                    }
                }
                val script = RootShell.shellQuote(File(dir,"run.sh").absolutePath)
                val proc = ProcessBuilder("su","-c","/system/bin/sh -e $script $mode")
                    .redirectErrorStream(true).start()
                proc.outputStream.close()
                val output = StringBuilder()
                proc.inputStream.bufferedReader().useLines { lines ->
                    lines.forEach { line ->
                        output.appendLine(line.take(500))
                        if (output.length > 24000) output.delete(0, 4000)
                    }
                }
                val code = proc.waitFor()
                val ok = code == 0 && output.lines().contains("OE_GPU diagnostic complete $mode")
                ok to "RADV + Zink · $mode · exit $code\n${output.takeLast(8000)}"
            }.getOrElse { false to it.toString() }
            val text = if (result.first) result.second else "Stopped. Do not retry.\n"+result.second
            prefs.edit().putBoolean("stop", !result.first).putString("report",text).commit()
            done(text)
        }
        return true
    }
}
