// OneOS catalogue card for the two environments on this tablet.
package com.fahadali.oneos.ui
import android.content.Context
import android.graphics.*
import android.util.AttributeSet
import androidx.appcompat.widget.AppCompatImageView
import com.oneos.linux.R
class OsArtworkView @JvmOverloads constructor(c:Context,a:AttributeSet?=null): AppCompatImageView(c,a) {
    var artworkFamily="elementary"
        private set
    private val mark=c.getDrawable(R.drawable.elementary_mark)!!
    private val brush=Paint(Paint.ANTI_ALIAS_FLAG)
    private val face=Typeface.create("sans-serif-medium",Typeface.NORMAL)
    init {
        scaleType=ScaleType.CENTER_CROP
        setImageResource(R.drawable.oe_dome)
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO
        setBackgroundResource(R.drawable.catalog_card_bg)
        foreground=c.getDrawable(R.drawable.catalog_card_outline)
        clipToOutline=true
    }
    fun host(){
        artworkFamily="oneui"
        setImageResource(R.drawable.oe_tablet)
    }
    override fun onDraw(canvas:Canvas){
        if(artworkFamily=="oneui"){super.onDraw(canvas);return}
        val w=width.toFloat(); val h=height.toFloat()
        if(w==0f || h==0f)return
        super.onDraw(canvas)
        brush.shader=LinearGradient(0f,0f,0f,h,0x0f061024,0xeb050914.toInt(),Shader.TileMode.CLAMP)
        canvas.drawRect(0f,0f,w,h,brush)
        brush.shader=null;brush.color=Color.WHITE;brush.typeface=face
        val s=minOf(w,h*1.1f)
        val left=w*.085f
        val baseline=h*.63f
        val d=s*.18f
        val bottom=baseline-s*.135f
        mark.setBounds(left.toInt(),(bottom-d).toInt(),(left+d).toInt(),bottom.toInt())
        mark.draw(canvas)
        brush.textSize=s*.09f
        canvas.drawText("elementary OS",left,baseline,brush)
    }
}
