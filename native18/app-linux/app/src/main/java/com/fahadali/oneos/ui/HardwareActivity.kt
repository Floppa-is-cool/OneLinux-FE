package com.fahadali.oneos.ui

import android.bluetooth.BluetoothManager
import android.content.*
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.hardware.*
import android.media.*
import android.net.*
import android.opengl.EGL14
import android.opengl.GLES20
import android.os.*
import android.view.*
import android.widget.*
import java.io.File
import java.nio.ByteBuffer
import java.util.concurrent.Executors

// Live checks use documented Android APIs only. No radio changes, identifiers or scans.
class HardwareActivity:EdgeToEdgeActivity(),SensorEventListener{
    private val worker=Executors.newSingleThreadExecutor()
    private lateinit var body:LinearLayout
    private lateinit var report:TextView
    private lateinit var pad:TextView
    private lateinit var sensors:SensorManager
    private val lines=linkedMapOf<String,String>()
    private var tone:ToneGenerator?=null
    private val rotations=mutableSetOf<Int>()
    private val handler=Handler(Looper.getMainLooper())
    private var generation=0
    private var testing=false
    private fun radvTest(){
        if(testing)return
        DeviceGate.reason(this)?.let{notice("Unsupported tablet",it);return}
        val modes=listOf("device","compute","triangle","zink","x11")
        val labels=arrayOf("1 · Device only","2 · Upload, fences and compute","3 · Vulkan triangle","4 · Zink offscreen","5 · Zink X11 and X4FB")
        androidx.appcompat.app.AlertDialog.Builder(this).setTitle("RADV 2.0.0 + Zink diagnostics")
            .setItems(labels){_,index->
                androidx.appcompat.app.AlertDialog.Builder(this).setTitle(labels[index])
                    .setMessage("Save your work. Requires the installed 0.20 image and temporary root. Android stays active with SELinux enforcing. Includes preceding checks. RADV 2.0.0 is experimental and can freeze the tablet. Stop after any failure. This does not enable desktop acceleration.")
                    .setNegativeButton("Cancel",null)
                    .setPositiveButton("Run once"){_,_->
                        testing=RadvDiagnostic.start(this,modes[index]){text->
                            runOnUiThread{testing=false;put("RADV",text)}
                        }
                        if(testing)put("RADV","Running "+labels[index])
                        else notice("Trial blocked",RadvDiagnostic.report(this)?:"Unable to save trial state")
                    }.show()
            }.show()
    }
    private val testState get()=if(GpuBridge.radvTrial(this))"RADV 2.0.0 + Zink • next start only" else if(GpuBridge.radvTrial(this,true))"RADV 1.9.5 + Zink • next start only" else if(GpuBridge.nativeTrial(this))"RadeonSI • next start only" else if(GpuBridge.enabled(this))"Try VirGL with verified fallback" else "Software only"
    private fun bridgeTest(){
        if(testing)return
        testing=true
        GpuBridge.set(applicationContext,false)
        put("Linux renderer",testState)
        put("VirGL bridge","Testing in app sandbox…")
        val app=applicationContext
        worker.execute{
            val result=runCatching{GpuBridge.run(app)}
            runOnUiThread{
                testing=false
                if(isDestroyed || isFinishing)return@runOnUiThread
                val output=result.getOrElse{"Unavailable • "+(it.message?:it.javaClass.simpleName)}
                put("VirGL bridge",output)
                if(!hasWindowFocus())return@runOnUiThread
                if(result.isSuccess){
                    androidx.appcompat.app.AlertDialog.Builder(this).setTitle("Try Xclipse for Linux?")
                        .setMessage(output+" This only saves a preference. It does not start Linux. If the guest GPU check fails before startup, the session tests llvmpipe instead.")
                        .setPositiveButton("Use automatic selection"){_,_->GpuBridge.set(app,true);put("Linux renderer",testState)}
                        .setNegativeButton("Keep software",null).show()
                }else notice("Using software rendering",output)
            }
        }
    }
    private fun dp(n:Int)=(n*resources.displayMetrics.density).toInt()
    private fun put(name:String,value:String){
        if(isDestroyed || isFinishing)return
        lines[name]=value
        report.text=lines.entries.joinToString("\n\n"){it.key+"   "+it.value}
        prefs.edit().putString("report",report.text.toString()).apply()
    }
    private fun probe(name:String,block:()->String){
        put(name,runCatching(block).getOrElse{"Unavailable • "+it.javaClass.simpleName})
    }
    private fun action(title:String,fn:()->Unit){
        body.addView(Button(this).apply{text=title;isAllCaps=false;filterTouchesWhenObscured=true;setOnClickListener{fn()}},-1,-2)
    }
    override fun onCreate(state:Bundle?){
        super.onCreate(state)
        sensors=getSystemService(SensorManager::class.java)!!
        val scroll=ScrollView(this)
        body=LinearLayout(this).apply{
            orientation=LinearLayout.VERTICAL
            val p=dp(18);setPadding(p,p,p,p)
        }
        scroll.addView(body)
        body.addView(TextView(this).apply{text="OneLinux-FE  ·  Hardware";textSize=23f})
        body.addView(TextView(this).apply{text="Android checks. Rotate the tablet, draw below, and connect or disconnect the charger. Only Linux diagnostics require temporary root.";textSize=16f})
        pad=TextView(this).apply{
            gravity=Gravity.CENTER;textSize=16f;setTextColor(-1);setBackgroundColor(0xff174374.toInt())
            text="Touch or draw with S Pen"
            setOnTouchListener{v,e->
                v.parent.requestDisallowInterceptTouchEvent(e.actionMasked!=MotionEvent.ACTION_UP && e.actionMasked!=MotionEvent.ACTION_CANCEL)
                val pen=e.getToolType(0)==MotionEvent.TOOL_TYPE_STYLUS
                if(e.actionMasked==MotionEvent.ACTION_MOVE || e.actionMasked==MotionEvent.ACTION_DOWN || e.actionMasked==MotionEvent.ACTION_POINTER_DOWN){
                    val label=if(pen)"S Pen" else if(e.isFromSource(android.view.InputDevice.SOURCE_MOUSE))"Mouse" else "Touch"
                    val value="n="+e.pointerCount+"  "+e.x.toInt()+", "+e.y.toInt()+"   pressure %.3f  tilt %.1f°".format(e.pressure,Math.toDegrees(e.getAxisValue(MotionEvent.AXIS_TILT).toDouble()))
                    text=label+"  "+value
                    lines[label]=value
                }
                if(e.actionMasked==MotionEvent.ACTION_UP || e.actionMasked==MotionEvent.ACTION_CANCEL){
                    put("Input","Android motion events received");v.performClick()
                }
                true
            }
        }
        body.addView(pad,-1,dp(126))
        action("Test RADV + Zink · enforcing"){radvTest()}
        action("Test Xclipse bridge · no root"){bridgeTest()}
        action("Enable RadeonSI · next start only"){
            if(!testing)androidx.appcompat.app.AlertDialog.Builder(this).setTitle("Experimental RadeonSI desktop")
                .setMessage("Save all work. Test software first. This runs live EGL and GLX checks before starting Gala and apps with native RadeonSI. X11 copies frames on the CPU. The tablet may freeze or reboot. The standard OneOS switch requests permissive SELinux during the session. Do not retry a failed or hung trial.")
                .setPositiveButton("Enable once"){_,_->if(GpuBridge.arm(this))put("Linux renderer",testState) else notice("Trial unavailable","Preference was not saved.")}
                .setNegativeButton("Cancel",null).show()
        }
        action("Use software rendering"){if(!testing){GpuBridge.set(this,false);put("Linux renderer",testState)}}
        action("Refresh checks"){scan()}
        action("Read Bluetooth status"){
            if(checkSelfPermission(android.Manifest.permission.BLUETOOTH_CONNECT)==PackageManager.PERMISSION_GRANTED)bluetooth()
            else requestPermissions(arrayOf(android.Manifest.permission.BLUETOOTH_CONNECT),17)
        }
        action("Play a short test tone at current volume"){
            probe("Audio test"){
                tone?.release();tone=ToneGenerator(AudioManager.STREAM_MUSIC,20)
                check(tone!!.startTone(ToneGenerator.TONE_PROP_BEEP,200))
                "Tone requested. Confirm by ear."
            }
        }
        action("Copy report"){
            getSystemService(ClipboardManager::class.java)?.setPrimaryClip(ClipData.newPlainText("OneLinux-FE",report.text))
        }
        action("Back to switcher"){finish()}
        report=TextView(this).apply{textSize=16f;setTextIsSelectable(true)}
        body.addView(report)
        setContentView(scroll);applyEdgeToEdgeInsets(scroll)
        if(state==null) when(intent.getStringExtra("gpuTest")){
            "virgl" -> bridgeTest()
        }
        state?.getIntArray("rotations")?.let{rotations.addAll(it.toList())}
        state?.getBundle("lines")?.let{b->for(k in b.keySet())lines[k]=b.getString(k,"")}
    }
    override fun onSaveInstanceState(out:Bundle){
        super.onSaveInstanceState(out)
        out.putIntArray("rotations",rotations.toIntArray())
        out.putBundle("lines",Bundle().apply{lines.forEach{(k,v)->putString(k,v)}})
    }
    override fun onResume(){
        super.onResume();scan()
        RadvDiagnostic.report(this)?.let{put("RADV",it)}
        val sensor=sensors.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)
        if(sensor==null || !sensors.registerListener(this,sensor,SensorManager.SENSOR_DELAY_UI))put("Accelerometer","Unavailable")
        handler.post(poll)
    }
    private val poll=object:Runnable{
        override fun run(){battery();rotation();handler.postDelayed(this,3500)}
    }
    override fun onPause(){
        handler.removeCallbacks(poll);sensors.unregisterListener(this)
        tone?.release();tone=null;super.onPause()
    }
    override fun onDestroy(){worker.shutdownNow();super.onDestroy()}
    override fun onSensorChanged(e:SensorEvent){
        put("Accelerometer","%.1f, %.1f, %.1f m/s²".format(e.values[0],e.values[1],e.values[2]))
        sensors.unregisterListener(this)
    }
    override fun onAccuracyChanged(s:Sensor?,a:Int){}
    private fun rotation(){
        val d=display?:return
        rotations.add(d.rotation*90)
        put("Rotation","Observed "+rotations.joinToString(" / ")+"° • "+if(rotations.size>1)"changed" else "rotate to test")
    }
    private fun battery()=probe("Charging"){
        val b=registerReceiver(null,IntentFilter(Intent.ACTION_BATTERY_CHANGED))?:error("Battery")
        val n=b.getIntExtra("level",-1);val scale=b.getIntExtra("scale",0)
        check(n>=0 && scale>0)
        val mode=when(b.getIntExtra("status",-1)){2->"charging";3->"discharging";4->"not charging";5->"full";else->"unknown"}
        "${n*100/scale}% • $mode • plug code "+b.getIntExtra("plugged",-1)
    }
    override fun onRequestPermissionsResult(code:Int,p:Array<out String>,results:IntArray){
        super.onRequestPermissionsResult(code,p,results)
        if(code==17)bluetooth()
    }
    private fun bluetooth()=probe("Bluetooth"){
        if(checkSelfPermission(android.Manifest.permission.BLUETOOTH_CONNECT)!=PackageManager.PERMISSION_GRANTED)"Permission optional • status unread"
        else getSystemService(BluetoothManager::class.java)?.adapter?.let{if(it.isEnabled)"Adapter on" else "Adapter off"}?:"Adapter unavailable"
    }
    private fun scan(){
        val gen=++generation
        put("Linux renderer",testState)
        put("Build",Build.MODEL+" • "+Build.DISPLAY+" • "+(DeviceGate.reason(this)?:"target matches"))
        probe("Panel"){
            val d=display!!
            "${d.mode.physicalWidth} × ${d.mode.physicalHeight}, %.1f Hz".format(d.refreshRate)+" • modes "+d.supportedModes.map{it.refreshRate.toInt()}.distinct().joinToString()
        }
        rotation();battery();bluetooth()
        probe("Wi-Fi"){
            val cm=getSystemService(ConnectivityManager::class.java)!!
            val wi=cm.allNetworks.mapNotNull{cm.getNetworkCapabilities(it)}.filter{it.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)}
            when{wi.isEmpty()->"No Wi-Fi network visible";wi.any{it.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED)}->"Wi-Fi network validated by Android";else->"Wi-Fi present, internet unverified"}
        }
        probe("Audio outputs"){
            val list=getSystemService(AudioManager::class.java)!!.getDevices(AudioManager.GET_DEVICES_OUTPUTS)
            "Count ${list.size} • speaker "+list.any{it.type==AudioDeviceInfo.TYPE_BUILTIN_SPEAKER}+" • Bluetooth "+list.any{it.type in listOf(7,8,26,27)}
        }
        put("GPU","Testing EGL and GLES…")
        worker.execute{
            val g=runCatching{GpuProbe.checkPixels()}.getOrElse{"Failed • "+it.message}
            val s=runCatching{
                val f=File.createTempFile("oe-test",".tmp",cacheDir)
                try{
                    val data=ByteArray(65536){(it*31).toByte()}
                    f.outputStream().use{it.write(data);it.fd.sync()}
                    check(f.readBytes().contentEquals(data))
                }finally{check(f.delete())}
                "64 KiB write, sync, read and delete passed • %.1f GiB free".format(DeviceGate.space(this)/1073741824.0)
            }.getOrElse{"Failed • "+it.message}
            runOnUiThread{if(gen==generation){put("GPU",g);put("Storage",s)}}
        }
        pad.postDelayed({
            if(gen==generation && pad.isAttachedToWindow)runCatching{
                val pos=IntArray(2);pad.getLocationInWindow(pos)
                val bitmap=Bitmap.createBitmap(8,8,Bitmap.Config.ARGB_8888)
                val rect=android.graphics.Rect(pos[0]+4,pos[1]+4,pos[0]+20,pos[1]+20)
                PixelCopy.request(window,rect,bitmap,{rc->
                    val c=bitmap.getPixel(4,4)
                    put("Display",if(rc==PixelCopy.SUCCESS && kotlin.math.abs(android.graphics.Color.blue(c)-116)<12 && kotlin.math.abs(android.graphics.Color.green(c)-67)<12)"Window pixel readback matched" else "Inconclusive • scroll to the top and refresh ($rc)")
                    bitmap.recycle()
                },handler)
            }.onFailure{put("Display","PixelCopy unavailable")}
        },500)
    }
}

internal object GpuProbe{
    fun checkPixels():String{
        val egl=EGL14.eglGetDisplay(EGL14.EGL_DEFAULT_DISPLAY)
        check(egl!=EGL14.EGL_NO_DISPLAY && EGL14.eglInitialize(egl,IntArray(2),0,IntArray(2),0)){"EGL initialization"}
        var ctx=EGL14.EGL_NO_CONTEXT
        var surf=EGL14.EGL_NO_SURFACE
        try{
            val cfg=arrayOfNulls<android.opengl.EGLConfig>(1)
            val attr=intArrayOf(EGL14.EGL_SURFACE_TYPE,EGL14.EGL_PBUFFER_BIT,EGL14.EGL_RENDERABLE_TYPE,4,EGL14.EGL_RED_SIZE,8,EGL14.EGL_GREEN_SIZE,8,EGL14.EGL_BLUE_SIZE,8,EGL14.EGL_NONE)
            check(EGL14.eglChooseConfig(egl,attr,0,cfg,0,1,IntArray(1),0) && cfg[0]!=null){"No GLES2 config"}
            ctx=EGL14.eglCreateContext(egl,cfg[0],ctx,intArrayOf(EGL14.EGL_CONTEXT_CLIENT_VERSION,2,EGL14.EGL_NONE),0)
            surf=EGL14.eglCreatePbufferSurface(egl,cfg[0],intArrayOf(EGL14.EGL_WIDTH,4,EGL14.EGL_HEIGHT,4,EGL14.EGL_NONE),0)
            check(ctx!=EGL14.EGL_NO_CONTEXT && surf!=EGL14.EGL_NO_SURFACE && EGL14.eglMakeCurrent(egl,surf,surf,ctx)){"EGL surface"}
            GLES20.glClearColor(1f,0f,1f,1f);GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT)
            val p=ByteBuffer.allocateDirect(4)
            GLES20.glReadPixels(0,0,1,1,GLES20.GL_RGBA,GLES20.GL_UNSIGNED_BYTE,p)
            check(GLES20.glGetError()==0 && p[0].toInt()==-1 && p[1].toInt()==0 && p[2].toInt()==-1){"GLES readback mismatch"}
            return GLES20.glGetString(GLES20.GL_RENDERER)+" • Android GLES pixel passed"
        }finally{
            EGL14.eglMakeCurrent(egl,EGL14.EGL_NO_SURFACE,EGL14.EGL_NO_SURFACE,EGL14.EGL_NO_CONTEXT)
            if(surf!=EGL14.EGL_NO_SURFACE)EGL14.eglDestroySurface(egl,surf)
            if(ctx!=EGL14.EGL_NO_CONTEXT)EGL14.eglDestroyContext(egl,ctx)
            EGL14.eglReleaseThread();EGL14.eglTerminate(egl)
        }
    }
}
