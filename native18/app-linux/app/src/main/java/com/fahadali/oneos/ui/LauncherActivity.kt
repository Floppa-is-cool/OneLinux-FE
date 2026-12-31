// One Elementary. Isolated local HTML front end to the native OneOS flow.
package com.fahadali.oneos.ui
import android.annotation.SuppressLint
import android.content.Intent
import android.os.Bundle
import android.webkit.*
import android.widget.FrameLayout
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AlertDialog
import com.oneos.linux.ui.LogViewerActivity
import java.io.ByteArrayInputStream
import java.util.concurrent.atomic.AtomicBoolean

class LauncherActivity:EdgeToEdgeActivity(){
    private lateinit var web:WebView
    private val busy=AtomicBoolean(false)
    private val base="https://appassets.androidplatform.net/"
    private val allowed=setOf("pictures","elementary","hardware","gpu","setup","logs","rate","cleanup","return")
    private inner class Bridge{
        @JavascriptInterface fun tablet():String = org.json.JSONObject()
            .put("model",android.os.Build.MODEL)
            .put("build",android.os.Build.DISPLAY.substringAfterLast('.'))
            .put("renderer",rendererIndex()).put("hz",options.refreshHz).toString()
        @JavascriptInterface fun open(action:String):Boolean{
            if(action !in allowed || !busy.compareAndSet(false,true))return false
            runOnUiThread{
                try{
                    if(!isFinishing && !isDestroyed && hasWindowFocus() && web.url==base+"index.html"){
                        when(action){
                            "pictures"->gallery()
                            "hardware"->startActivity(Intent(this@LauncherActivity,HardwareActivity::class.java))
                            "cleanup"->cleanup()
                            "gpu"->rendererSetting()
                            "rate"->chooseRate{syncRate()}
                            "logs"->reports()
                            "return"->notice("Return to One UI","Before switching, use Back. During the guest session, open Applications → Switch to One UI, then confirm. You can also hold both volume buttons for 3 seconds. If the tablet stays frozen, hold Side and Volume Down for more than 7 seconds. Unsaved work can be lost.")
                            "setup","elementary"->{
                                val why=DeviceGate.reason(this@LauncherActivity)
                                if(why!=null)notice("Unsupported tablet",why)
                                else startActivity(Intent(this@LauncherActivity,SetupProgressActivity::class.java))
                            }
                        }
                    }
                }finally{
                    busy.set(false)
                    if(action=="elementary" && !isDestroyed)web.evaluateJavascript("window.androidReturn()",null)
                }
            }
            return true
        }
    }
    private fun rendererIndex()=when {
        GpuBridge.radvTrial(this) -> 3
        GpuBridge.radvTrial(this,true) -> 4
        GpuBridge.nativeTrial(this) -> 2
        GpuBridge.enabled(this) -> 1
        else -> 0
    }
    private fun syncRenderer(){
        web.evaluateJavascript("window.feRenderer && window.feRenderer("+rendererIndex()+")",null)
    }
    private fun rendererSetting(){
        DeviceGate.reason(this)?.let{notice("Unsupported tablet",it);return}
        val choices=arrayOf("llvmpipe · Software", "VirGL · Test and enable",
            "RadeonSI · One desktop start", "RADV 2.0.0 + Zink · Experimental",
            "RADV 1.9.5 + Zink · 1.6 fallback")
        AlertDialog.Builder(this).setTitle("Select GPU renderer")
            .setSingleChoiceItems(choices,rendererIndex()){dialog,index->
                dialog.dismiss()
                when(index){
                    0 -> { GpuBridge.set(this,false); syncRenderer() }
                    1 -> startActivity(Intent(this,HardwareActivity::class.java)
                        .putExtra("gpuTest","virgl"))
                    2 -> radeonSetting()
                    3, 4 -> radvSetting(fallback=index==4)
                }
            }.setNegativeButton("Cancel",null).show()
    }
    private fun radvSetting(fallback:Boolean){
        val armed=GpuBridge.radvTrial(this,fallback)
        val version=if(fallback)"1.9.5" else "2.0.0"
        val warning=if(fallback)"This is the 1.6 driver. A freeze was reported on SM-X520."
            else "This Linux driver has not been verified on SM-X520."
        AlertDialog.Builder(this).setTitle(if(armed)"Disable RADV $version + Zink?" else "Start with RADV $version + Zink?")
            .setMessage(if(armed)"Use software for the next desktop start." else
                "$warning Both drivers have a known synchronization risk. Save work before starting. OneOS temporarily requests permissive SELinux. Checks may take a minute. A failure ends the session. Do not retry a hang.")
            .setNegativeButton("Cancel",null)
            .setPositiveButton(if(armed)"Disable" else "Enable once"){_,_->
                val ok=if(armed)GpuBridge.consume(this) else GpuBridge.armRadv(this,fallback)
                if(!ok)notice("Settings","Could not save your selection.")
                syncRenderer()
            }.show()
    }
    private fun radeonSetting(){
        val armed=GpuBridge.nativeTrial(this)
        AlertDialog.Builder(this).setTitle(if(armed)"Disable RadeonSI?" else "Enable RadeonSI?")
            .setMessage(if(armed)"Use software for the next desktop start." else
                "Use native Xclipse 540 for one OneOS desktop start. This turns off VirGL. Linux checks buffers, EGL and GLX before starting Pantheon. A failure stops the session. Save work first. The tablet may freeze. Never repeat a hung trial.")
            .setPositiveButton(if(armed)"Disable" else "Enable once"){_,_->
                val ok=if(armed)GpuBridge.consume(this) else GpuBridge.arm(this)
                if(!ok)notice("Settings","Could not save your selection.")
                syncRenderer()
            }.setNegativeButton("Cancel",null).show()
    }
    private fun reports(){
        AlertDialog.Builder(this).setTitle("Last session")
            .setItems(arrayOf("Hardware report","OneLinux-FE logs • temporary root")){_,i->
                if(i==0)notice("Hardware report",prefs.getString("report",null)?:"Run This tablet first.")
                else DeviceGate.reason(this)?.let{notice("Device",it)}?:startActivity(Intent(this,LogViewerActivity::class.java))
            }.show()
    }
    private fun response(r:WebResourceRequest):WebResourceResponse{
        val uri=r.url
        fun deny()=WebResourceResponse("text/plain","UTF-8",403,"Denied",emptyMap(),ByteArrayInputStream(byteArrayOf()))
        if(uri.scheme!="https" || uri.authority!="appassets.androidplatform.net" || r.method!="GET")return deny()
        val path=uri.path?.removePrefix("/")?:return deny()
        if(!path.matches(Regex("(assets/)?[a-zA-Z0-9_-]+[.][a-zA-Z0-9]+")) || (r.isForMainFrame && path!="index.html"))return deny()
        val type=mapOf("html" to "text/html","js" to "application/javascript","css" to "text/css","png" to "image/png","jpg" to "image/jpeg","svg" to "image/svg+xml","woff2" to "font/woff2","webmanifest" to "application/manifest+json")[path.substringAfterLast('.')]?:return deny()
        return try{
            val data=assets.open("home/"+path).use{it.readBytes()}
            val bytes=if(path=="switcher.js")assets.open("native.js").use{it.readBytes()}+data else data
            WebResourceResponse(type,if(path.endsWith(".woff2") || type.startsWith("image/"))null else "UTF-8",200,"OK",
              mapOf("Cache-Control" to "no-store","Content-Security-Policy" to "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; manifest-src 'self'; frame-src 'none'; base-uri 'none'; form-action 'none'"),ByteArrayInputStream(bytes))
        }catch(e:Exception){deny()}
    }
    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState:Bundle?){
        super.onCreate(savedInstanceState)
        val frame=FrameLayout(this)
        frame.setBackgroundColor(0xff0b1120.toInt())
        web=WebView(this)
        web.setBackgroundColor(0xff0b1120.toInt())
        web.filterTouchesWhenObscured=true
        web.settings.apply{
            javaScriptEnabled=true;domStorageEnabled=true
            allowFileAccess=false;allowContentAccess=false
            mixedContentMode=WebSettings.MIXED_CONTENT_NEVER_ALLOW
            cacheMode=WebSettings.LOAD_NO_CACHE
        }
        web.addJavascriptInterface(Bridge(),"AndroidPort")
        web.webViewClient=object:WebViewClient(){
            override fun shouldOverrideUrlLoading(v:WebView,r:WebResourceRequest)=true
            override fun shouldInterceptRequest(v:WebView,r:WebResourceRequest)=response(r)
            override fun onRenderProcessGone(v:WebView,detail:RenderProcessGoneDetail):Boolean{
                frame.removeView(v);finish();return true
            }
        }
        frame.addView(web,-1,-1);setContentView(frame);applyEdgeToEdgeInsets(frame)
        onBackPressedDispatcher.addCallback(this,object:OnBackPressedCallback(true){
            override fun handleOnBackPressed(){
                web.evaluateJavascript("!!(window.androidBack && window.androidBack())"){if(it!="true")finish()}
            }
        })
        web.loadUrl(base+"index.html")
    }
    private fun syncRate(){
        web.evaluateJavascript("window.androidRate && window.androidRate("+options.refreshHz+")",null)
    }
    override fun onResume(){
        super.onResume()
        syncRate()
        syncRenderer()
    }
    override fun onDestroy(){
        (web.parent as? android.view.ViewGroup)?.removeView(web)
        web.destroy()
        super.onDestroy()
    }
}
