// SM-X520 adaptation of OneOS app-android, Apache 2.0
package com.fahadali.oneos.ui

import android.content.Intent
import android.os.Bundle
import android.view.View
import android.view.WindowInsets
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.activity.OnBackPressedCallback
import com.oneos.linux.R
import dev.oneuiproject.oneui.R as OuiIcons

/** Figma's welcome → prerequisites → before-you-start flow. It never relaxes the switching gates. */
class OnboardingActivity : EdgeToEdgeActivity() {
    private var hasResumed = false
    private var page = 0
    private val stepBack = object : OnBackPressedCallback(false) {
        override fun handleOnBackPressed() { page--; render(animate = true) }
    }
    private var welcomeSpring: androidx.dynamicanimation.animation.SpringAnimation? = null
    private var welcomeFade: android.animation.ObjectAnimator? = null
    private val animationHandler = android.os.Handler(android.os.Looper.getMainLooper())
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        page = savedInstanceState?.getInt("page") ?: 0
        setContentView(R.layout.activity_onboarding)
        findViewById<View>(R.id.onboarding_root).setOnApplyWindowInsetsListener { v, insets ->
            val b = insets.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout())
            v.setPadding(b.left, b.top, b.right, b.bottom)
            insets
        }
        onBackPressedDispatcher.addCallback(this, stepBack)
        findViewById<Button>(R.id.onboarding_next).setOnClickListener {
            if (page < 2) { page++; render(animate = true) }
            else {
                getSharedPreferences("entry",0).edit().putBoolean("seen",true).apply()
                startActivity(Intent(this, LauncherActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP))
                finish()
            }
        }
        render()
    }
    override fun onResume() {
        super.onResume()
        if (page != 0 || hasResumed) render()
        hasResumed = true
    }
    override fun onStop() {
        findViewById<AnimatedTitleView>(R.id.onboarding_title).cancel()
        animationHandler.removeCallbacksAndMessages(null)
        welcomeSpring?.cancel(); welcomeFade?.cancel()
        super.onStop()
    }
    override fun onSaveInstanceState(outState: Bundle) { outState.putInt("page", page); super.onSaveInstanceState(outState) }
    private fun render(animate: Boolean = false) {
        val rows = findViewById<LinearLayout>(R.id.onboarding_rows)
        rows.removeAllViews()
        findViewById<View>(R.id.onboarding_icon).visibility = if (page == 0) View.VISIBLE else View.GONE
        stepBack.isEnabled = page > 0
        rows.visibility = if (page == 0) View.GONE else View.VISIBLE
        val body = findViewById<LinearLayout>(R.id.onboarding_body)
        val density = resources.displayMetrics.density
        body.setPadding(0, if (page == 0) 0 else (94 * density).toInt(), 0, 0)
        body.layoutParams = (body.layoutParams as android.widget.FrameLayout.LayoutParams).apply {
            width = minOf((480 * density).toInt(), resources.displayMetrics.widthPixels - (48 * density).toInt())
            height = if (page == 0) android.view.ViewGroup.LayoutParams.MATCH_PARENT else android.view.ViewGroup.LayoutParams.WRAP_CONTENT
            gravity = android.view.Gravity.TOP or android.view.Gravity.CENTER_HORIZONTAL
        }
        body.gravity = if (page == 0) android.view.Gravity.CENTER else android.view.Gravity.CENTER_HORIZONTAL
        findViewById<AnimatedTitleView>(R.id.onboarding_title).setTitle(getString(when(page) {
            0 -> R.string.onboarding_welcome
            1 -> R.string.onboarding_prerequisites
            else -> R.string.before_title
        }))
        findViewById<Button>(R.id.onboarding_next).setText(if (page == 0) R.string.onboarding_start else R.string.before_continue)
        animatePage(animate)
        if (page == 0) return
        fun row(title: Int, summary: CharSequence, icon: Int, status: CharSequence? = null, action: (() -> Unit)? = null) {
            val item = Cards.row(rows,icon,getString(title),listOfNotNull(summary,status).joinToString("\n"))
            if (action!=null) item.setOnClickListener { action() }
        }
        if (page == 1) {
            row(R.string.onboarding_root, "Owner-approved temporary root is requested only when you check the tablet or set up elementary OS.", R.drawable.ic_oneos_check_root)
            row(R.string.onboarding_tablet, DeviceGate.reason(this) ?: "SM-X520 • One UI 9 • X520XXUBDZJA", R.drawable.ic_catalog_device)
            row(R.string.onboarding_files, "Choose the separate 0.20 ARM64 .raw file during first setup. Allow 12 GiB free and about 25 MB for OneLinux-FE files from GitHub.", R.drawable.ic_oneos_check_space)
        } else {
            row(R.string.onboarding_experimental, getString(R.string.onboarding_experimental_summary), R.drawable.ic_oneos_mark)
            row(R.string.onboarding_backup, getString(R.string.onboarding_backup_summary), R.drawable.ic_oneos_check_space)
            row(R.string.onboarding_data, getString(R.string.onboarding_data_summary), R.drawable.ic_oneos_check_lock)
        }
        findViewById<ScrollView>(R.id.onboarding_card_scroll).scrollTo(0, 0)
    }

    /** Reused from Twidget: per-letter title reveal, spring button entrance, and quiet step fades. */
    private fun animatePage(animate: Boolean) {
        val title = findViewById<AnimatedTitleView>(R.id.onboarding_title)
        val button = findViewById<Button>(R.id.onboarding_next)
        val overlay = findViewById<View>(R.id.onboarding_settle_overlay)
        animationHandler.removeCallbacksAndMessages(null)
        welcomeSpring?.cancel(); welcomeFade?.cancel()
        overlay.animate().cancel()
        if (page == 2) {
            if (animate) { overlay.alpha = 0f; overlay.animate().alpha(1f).setStartDelay(150).setDuration(1100).setInterpolator(android.view.animation.DecelerateInterpolator()).start() }
            else overlay.alpha = 1f
        } else overlay.alpha = 0f
        if (page == 0) {
            title.prepare()
            button.alpha = 0f; button.visibility = View.INVISIBLE
            title.onAnimationFinished = {
                animationHandler.postDelayed({
                    if (page != 0 || isFinishing || isDestroyed) return@postDelayed
                    val offset = findViewById<View>(R.id.onboarding_root).height * .08f
                    button.visibility = View.VISIBLE; button.translationY = offset
                    welcomeSpring = androidx.dynamicanimation.animation.SpringAnimation(button, androidx.dynamicanimation.animation.DynamicAnimation.TRANSLATION_Y, 0f).apply {
                        spring = androidx.dynamicanimation.animation.SpringForce(0f).apply { stiffness = 100f; dampingRatio = .65f }
                        setStartValue(offset); start()
                    }
                    welcomeFade = android.animation.ObjectAnimator.ofFloat(button, View.ALPHA, 0f, 1f).apply {
                        duration = 667; interpolator = android.view.animation.PathInterpolator(.17f, .17f, .83f, .83f); start()
                    }
                }, 180)
            }
            title.post { if (page == 0 && !isFinishing && !isDestroyed) title.play() }
        } else {
            title.finish(); title.onAnimationFinished = null
            button.visibility = View.VISIBLE; button.alpha = 1f; button.translationY = 0f
            if (animate) {
                val content = findViewById<View>(R.id.onboarding_card_scroll)
                content.alpha = 0f; content.translationY = 18 * resources.displayMetrics.density
                content.animate().alpha(1f).translationY(0f).setDuration(320).setInterpolator(android.view.animation.DecelerateInterpolator()).start()
                button.alpha = 0f; button.translationY = 12 * resources.displayMetrics.density
                button.animate().alpha(1f).translationY(0f).setStartDelay(60).setDuration(280).setInterpolator(android.view.animation.DecelerateInterpolator()).start()
            }
        }
    }

}
