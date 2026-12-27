package com.fahadali.oneos.ui

import android.content.Context
import android.content.res.Configuration
import android.graphics.*
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.*
import android.widget.*
import com.oneos.linux.R

// Blur only the background layer. Keep text, images and touch targets sharp.
internal class Frost(c:Context,deep:Boolean=false):View(c){
    private val colors=if(deep) intArrayOf(0xff081837.toInt(),0xff312561.toInt(),0xff0a3f55.toInt())
        else if(resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK==Configuration.UI_MODE_NIGHT_YES)
            intArrayOf(0xff121320.toInt(),0xff172440.toInt(),0xff281d38.toInt())
        else intArrayOf(0xffeff5ff.toInt(),0xffc7e6fb.toInt(),0xffe6dcfc.toInt())
    private val brush=Paint()
    private var frame:Bitmap?=null
    init {
        val radius=32f*resources.displayMetrics.density
        setRenderEffect(RenderEffect.createBlurEffect(radius,radius,Shader.TileMode.CLAMP))
        importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO
    }
    fun showImage(id:Int){
        frame=BitmapFactory.decodeResource(resources,id,BitmapFactory.Options().apply{inSampleSize=8})
        invalidate()
    }
    override fun onDraw(canvas:Canvas){
        val w=width.toFloat(); val h=height.toFloat()
        brush.shader=LinearGradient(0f,0f,w*.8f,h,colors,null,Shader.TileMode.CLAMP)
        canvas.drawRect(0f,0f,w,h,brush)
        brush.shader=null
        brush.color=0x6a489aff
        canvas.drawCircle(w*.2f,h*.8f,w*.27f,brush)
        brush.color=0x53b784ff
        canvas.drawCircle(w*.86f,h*.45f,w*.23f,brush)
        brush.color=0x4950ede6
        canvas.drawCircle(w*.45f,h*.65f,w*.17f,brush)
        brush.color=0x28ffffff
        frame?.let{canvas.drawBitmap(it,null,RectF(-w*.32f,-h*.32f,w*1.32f,h*1.32f),brush)}
        brush.alpha=255
    }
}

class PicturesActivity:EdgeToEdgeActivity(){
    private var index=0
    override fun onSaveInstanceState(out:Bundle){super.onSaveInstanceState(out);out.putInt("picture",index)}
    override fun onCreate(savedInstanceState:Bundle?){
        super.onCreate(savedInstanceState)
        val shots=listOf(R.drawable.site_desktop to "Desktop",R.drawable.site_files to "Files",R.drawable.site_terminal to "Terminal",R.drawable.pantheon_files to "Files", R.drawable.pantheon_settings to "System Settings",R.drawable.pantheon_terminal to "Terminal")
        index=savedInstanceState?.getInt("picture")?.coerceIn(shots.indices)?:0
        fun dp(n:Int)=(n*resources.displayMetrics.density).toInt()
        fun pill()=GradientDrawable().apply{cornerRadius=dp(28).toFloat();setColor(0x690b1734);setStroke(dp(1),0x66ffffff)}
        val layout=FrameLayout(this)
        val frost=Frost(this,true)
        layout.addView(frost,-1,-1)
        val body=LinearLayout(this).apply{
            orientation=LinearLayout.VERTICAL
            gravity=Gravity.CENTER_HORIZONTAL
            setPadding(dp(16),dp(10),dp(16),dp(12))
        }
        layout.addView(body,-1,-1)
        val title=TextView(this).apply{
            setTextColor(Color.WHITE);textSize=21f;gravity=Gravity.CENTER
            setTypeface(Typeface.create("sans-serif-medium",0))
            accessibilityLiveRegion=View.ACCESSIBILITY_LIVE_REGION_POLITE
        }
        body.addView(title,-1,-2)
        val source=TextView(this).apply{textSize=14f;setTextColor(0xffe1eaff.toInt());gravity=Gravity.CENTER}
        body.addView(source,-1,-2)
        val image=ImageView(this).apply{scaleType=ImageView.ScaleType.FIT_CENTER;adjustViewBounds=true}
        body.addView(image,LinearLayout.LayoutParams(-1,0,1f).apply{setMargins(0,dp(12),0,dp(12))})
        fun show(i:Int){
            index=(i+shots.size)%shots.size
            val (id,label)=shots[index]
            source.text=if(index<3)"elementary.io  ·  Official screenshot" else "ARM64 host capture  ·  2304 × 1440"
            frost.showImage(id)
            title.text="elementary OS  ·  "+label
            image.contentDescription="Pantheon with "+label+". Tap for next picture."
            image.setImageResource(id)
            image.alpha=.45f;image.animate().alpha(1f).setDuration(220).start()
        }
        image.setOnClickListener{show(index+1)}
        val nav=LinearLayout(this).apply{gravity=Gravity.CENTER;background=pill()}
        fun action(label:String,task:()->Unit){
            val b=Button(this).apply{
                text=label;isAllCaps=false;textSize=15f
                setTextColor(Color.WHITE);background=null;minWidth=0
                setPadding(dp(4),0,dp(4),0);setOnClickListener{task()}
            }
            nav.addView(b,LinearLayout.LayoutParams(0,dp(52),1f))
        }
        action("Previous"){show(index-1)}
        action("Done"){finish()}
        action("Next"){show(index+1)}
        body.addView(nav,minOf(resources.displayMetrics.widthPixels-dp(40),dp(410)),-2)
        setContentView(layout)
        applyEdgeToEdgeInsets(body)
        show(index)
    }
}
