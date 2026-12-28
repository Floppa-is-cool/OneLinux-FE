// SM-X520 adaptation of OneOS app-android, Apache 2.0
package com.fahadali.oneos.ui

import android.content.res.ColorStateList
import android.view.LayoutInflater
import android.view.View
import android.widget.Button
import android.widget.CheckBox
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import androidx.annotation.DrawableRes
import androidx.appcompat.app.AlertDialog
import androidx.fragment.app.FragmentActivity
import com.oneos.linux.R

internal object SwitchConfirm {
    fun show(a:EnvironmentActivity) = sheet(a,false){a.startCheckedBoot()}
    fun preview(a:EdgeToEdgeActivity,art:OsArtworkView?=null) = sheet(a,true){a.preview(art)}
    private fun sheet(a:EdgeToEdgeActivity,demo:Boolean,proceed:()->Unit) {
        val system="elementary OS"
        val inflater = LayoutInflater.from(a)
        val view = inflater.inflate(R.layout.dialog_switch, null)
        val title = if(demo)"Preview the switch" else a.getString(R.string.confirm_switch_title, system)
        view.findViewById<TextView>(R.id.switch_title).text = title
        view.accessibilityPaneTitle = title
        view.findViewById<TextView>(R.id.switch_message).text=if(demo)"This preview shows the boot screens without root or changes to your tablet." else "One UI and your Android apps will close. Save your work first."
        val notes=if(demo)emptyList() else listOf("Experimental SM-X520 build. Android recovery is unverified. A black screen, forced restart or lost work is possible.", "The switcher changes system properties and attempts to make SELinux permissive for the session.")
        view.findViewById<TextView>(R.id.switch_notes).apply {
            // A list, one point per line (0.5.15: one paragraph read as a wall of text).
            text = notes.joinToString("\n") { "•  $it" }
            visibility = if (notes.isEmpty()) View.GONE else View.VISIBLE
        }

        // The ways back to One UI, always listed.
        val ways = buildList {
            add(Way(R.drawable.ic_home_back_app,"Switch to One UI","Find it in Applications or the Pantheon session window",true))
            add(Way(R.drawable.ic_home_back_keys, a.getString(R.string.home_sheet_back_keys), a.getString(R.string.home_sheet_back_keys_line)))
            add(Way(R.drawable.ic_home_back_power, a.getString(R.string.home_sheet_back_stuck), a.getString(R.string.home_sheet_back_stuck_line)))
        }
        view.findViewById<TextView>(R.id.switch_ways_title)
            .setText(if (ways.size == 3) R.string.home_sheet_ways_three else R.string.home_sheet_ways_two)
        val wayList = view.findViewById<LinearLayout>(R.id.switch_ways)
        for (w in ways) {
            val tile = inflater.inflate(R.layout.home_way_tile, wayList, false)
            tile.findViewById<View>(R.id.way_chip).setBackgroundResource(if (w.primary) R.drawable.home_way_chip_primary_bg else R.drawable.home_way_chip_bg)
            tile.findViewById<ImageView>(R.id.way_icon).apply {
                setImageResource(w.icon)
                imageTintList = ColorStateList.valueOf(a.getColor(if (w.primary) R.color.home_way_icon_on_primary else R.color.home_way_icon))
            }
            tile.findViewById<TextView>(R.id.way_title).text = w.title
            tile.findViewById<TextView>(R.id.way_line).text = w.line
            wayList.addView(tile)
        }

        // A box for every warning not ticked before (the One UI check box).
        val ackList = view.findViewById<LinearLayout>(R.id.switch_acks)
        val boxes = (if(demo)emptyList() else listOf("I have a backup and accept the risk of data loss.", "I authorize this switch and know how to restart the tablet.")).map { g ->
            (inflater.inflate(R.layout.home_switch_ack, ackList, false) as CheckBox).apply {
                text = g
                isSaveEnabled=false; filterTouchesWhenObscured=true
                ackList.addView(this)
            }
        }
        ackList.visibility = if (boxes.isEmpty()) View.GONE else View.VISIBLE

        val dialog = AlertDialog.Builder(a)
            .setView(view)
            .create()
        val go = view.findViewById<Button>(R.id.switch_go)
        if(demo) go.text="Preview"
        fun update() {
            go.isEnabled = boxes.all { it.isChecked }
        }
        boxes.forEach { b -> b.setOnCheckedChangeListener { _, _ -> update() } }
        update()
        view.findViewById<Button>(R.id.switch_cancel).setOnClickListener { dialog.dismiss() }
        go.setOnClickListener {
            if (!boxes.all { it.isChecked }) return@setOnClickListener
            go.isEnabled=false
            dialog.dismiss()
            proceed()
        }
        go.filterTouchesWhenObscured=true
        dialog.show()
    }

    /** One way back to One UI: its icon, what to do, and one line. The first (the app) has the blue chip. */
    private class Way(@DrawableRes val icon: Int, val title: String, val line: String, val primary: Boolean = false)
}
