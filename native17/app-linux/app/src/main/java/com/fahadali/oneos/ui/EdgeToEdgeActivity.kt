// Adapted from OneOS app-android (Apache 2.0) for Maven Central One UI.
package com.fahadali.oneos.ui
import android.os.Bundle
import android.view.*
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.WindowCompat
abstract class EdgeToEdgeActivity: AppCompatActivity() {
    override fun onCreate(savedInstanceState:Bundle?) {
        super.onCreate(savedInstanceState)
        WindowCompat.setDecorFitsSystemWindows(window,false)
    }
    protected fun applyEdgeToEdgeInsets(root:View) {
        val x=root.paddingLeft;val y=root.paddingTop
        val r=root.paddingRight;val b=root.paddingBottom
        root.setOnApplyWindowInsetsListener { v,i->
            val bars=i.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout() or WindowInsets.Type.ime())
            v.setPadding(x+bars.left,y+bars.top,r+bars.right,b+bars.bottom)
            WindowInsets.CONSUMED
        }
        root.requestApplyInsets()
    }
}
