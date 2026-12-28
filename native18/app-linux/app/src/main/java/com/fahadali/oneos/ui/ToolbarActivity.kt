// SM-X520 adaptation of OneOS app-android, Apache 2.0
package com.fahadali.oneos.ui

import android.content.Intent
import android.os.Bundle
import android.view.View
import android.view.WindowInsets
import androidx.annotation.LayoutRes
import androidx.appcompat.app.AppCompatActivity
import androidx.fragment.app.Fragment
import com.oneos.linux.R
import dev.oneuiproject.oneui.layout.ToolbarLayout

/**
 * One screen = One UI collapsing [ToolbarLayout] + one preference fragment.
 * Uses Twidget's SESL9 floating-toolbar bridge and preference-list insets.
 */
abstract class ToolbarActivity : EdgeToEdgeActivity() {
    protected lateinit var toolbarLayout: ToolbarLayout
        private set

    /** Title shown in the collapsing toolbar. */
    protected abstract val screenTitle: CharSequence

    /** False on the home screen (no back arrow). */
    protected open val showBack: Boolean = true

    /** Layout holding [R.id.toolbar_layout] and [R.id.fragment_container]. */
    @get:LayoutRes
    protected open val layoutRes: Int get() = R.layout.activity_toolbar

    protected open val preferenceInsets: Boolean = false

    protected abstract fun createFragment(): Fragment

    /** Non-null: open that screen instead and close this one without drawing it. */
    protected open fun redirect(): Intent? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        redirect()?.let {
            startActivity(it)
            finish()
            return
        }
        setContentView(layoutRes)
        toolbarLayout = findViewById(R.id.toolbar_layout)
        applyEdgeToEdgeInsets(toolbarLayout)
        toolbarLayout.setTitle(screenTitle)
        if(showBack) toolbarLayout.setNavigationButtonAsBack() else toolbarLayout.setNavigationButtonVisible(false)
        if (showBack) toolbarLayout.setNavigationButtonOnClickListener { onBackPressedDispatcher.onBackPressed() }
        if (savedInstanceState == null) {
            supportFragmentManager.beginTransaction()
                .replace(R.id.fragment_container, createFragment())
                .commit()
        }
    }

    fun setExpandedSubtitle(text: CharSequence) {
        toolbarLayout.setExpandedSubtitle(text)
    }

}
