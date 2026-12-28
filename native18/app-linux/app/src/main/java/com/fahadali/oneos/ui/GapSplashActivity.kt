// X520 compatibility adaptation from OneOS, Apache 2.0
package com.fahadali.oneos.ui

import android.annotation.SuppressLint
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.WindowInsets
import android.view.WindowInsetsController
import android.view.WindowManager
import android.widget.TextView
import com.oneos.linux.R

/**
 * The Figma handoff frame: OneOS icon and the target system name.
 * The optional root renderer takes over with live process events during teardown.
 * The switch script waits for this activity's first frame before freezing surfaceflinger.
 * All content is bound synchronously and the real handoff has no animation.
 * The debug preview only shows this UI for five seconds, then returns.
 */
// Not a launch screen: root starts it in the middle of a switch.
@SuppressLint("CustomSplashScreen")
class GapSplashActivity : EdgeToEdgeActivity() {
    private val main = Handler(Looper.getMainLooper())

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        setContentView(R.layout.splash_gap)
        val demo=intent.getBooleanExtra("preview",false)
        findViewById<TextView>(R.id.splash_wordmark).text=getString(R.string.splash_launching_into,"elementary OS")
        findViewById<TextView>(R.id.splash_starting).text=if(demo)"Preview only • One UI remains active" else getString(R.string.splash_shutdown)
        findViewById<TextView>(R.id.splash_preview).apply{visibility=if(demo)android.view.View.VISIBLE else android.view.View.GONE;text="Preview"}
        if(demo) main.postDelayed({if(hasWindowFocus() && !isFinishing)gallery();finish()},3000L)
        window.insetsController?.let { c ->
            c.hide(WindowInsets.Type.systemBars())
            c.systemBarsBehavior = WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        }
        if (!demo) main.postDelayed(::finish, GIVE_UP_MS)
    }

    override fun onDestroy() {
        main.removeCallbacksAndMessages(null)
        super.onDestroy()
    }

    override fun finish() {
        super.finish()
        if (Build.VERSION.SDK_INT >= 34) {
            overrideActivityTransition(OVERRIDE_TRANSITION_CLOSE, 0, 0)
        } else {
            @Suppress("DEPRECATION")
            overridePendingTransition(0, 0)
        }
    }

    private companion object {
        // The IMS gate alone can wait 90 s before the freeze.
        const val GIVE_UP_MS = 180_000L

        // The launch is committed just before root runs, and root starts this
        // screen early in the switch (its gates included), well inside this.
        const val FRESH_MS = 10 * 60_000L

    }
}
