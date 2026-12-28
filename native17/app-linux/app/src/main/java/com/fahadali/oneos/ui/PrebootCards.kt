package com.fahadali.oneos.ui

import android.view.View
import android.view.ViewGroup
import android.widget.LinearLayout
import com.oneos.linux.R


/** Figma's grouped pre-boot cards, built from the existing SESL components. */
internal object PrebootCards {
    fun section(parent:LinearLayout,title:String?=null,gap:Boolean=parent.childCount>0)= Cards.section(parent,title,rows=true,gapAbove=gap)
    fun row(card:LinearLayout,title:CharSequence,summary:CharSequence?=null,chevron:Boolean=false,enabled:Boolean=true,onClick:((View)->Unit)?=null):View =
        Cards.row(card,0,title,summary,onClick).also { v->
            v.isEnabled=enabled
            if(chevron)v.findViewById<android.widget.ImageView>(R.id.oneos_row_end).apply{setImageResource(android.R.drawable.ic_media_next); visibility=View.VISIBLE}
        }
}
