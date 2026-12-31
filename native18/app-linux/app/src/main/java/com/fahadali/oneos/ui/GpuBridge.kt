package com.fahadali.oneos.ui

import android.content.Context
import android.net.LocalSocket
import android.net.LocalSocketAddress
import android.os.Build
import android.os.SystemClock
import java.io.File
import java.util.UUID
import java.util.concurrent.TimeUnit

internal object GpuBridge {
    private const val KEY="virgl13"
    // Keep an unconsumed 1.6 trial on its original driver after an APK update.
    private fun radvKey(fallback:Boolean)=(if(fallback)"radv:" else "radv2:")+stamp
    fun radvTrial(c:Context,fallback:Boolean=false)=c.prefs.getString("x540Trial",null)==radvKey(fallback)
    fun armRadv(c:Context,fallback:Boolean)=c.prefs.edit().putString("x540Trial",radvKey(fallback)).remove(KEY).commit()
    fun nativeTrial(c:Context)=c.prefs.getString("x540Trial",null)==stamp
    fun arm(c:Context)=c.prefs.edit().putString("x540Trial",stamp).remove(KEY).commit()
    fun consume(c:Context)=c.prefs.edit().remove("x540Trial").commit()
    private val stamp get()="13:"+Build.FINGERPRINT
    fun enabled(c:Context)=c.prefs.getString(KEY,null)==stamp
    fun set(c:Context,on:Boolean){c.prefs.edit().remove("x540Trial").putString(KEY,if(on)stamp else "").apply()}

    // Unprivileged test. No su, chroot, network port, display takeover or guest installation.
    fun run(c:Context):String{
        DeviceGate.reason(c)?.let{error(it)}
        val gpu=GpuProbe.checkPixels()
        check(Vtest.isTarget(gpu)){"Unexpected EGL renderer • $gpu"}
        val libs=c.applicationInfo.nativeLibraryDir
        val folder=File(c.cacheDir,"v-"+UUID.randomUUID().toString().take(12))
        check(folder.mkdir()){"No private cache directory"}
        val sock=File(folder,"virgl")
        var proc:Process?=null
        try{
            val p=ProcessBuilder("$libs/liboestart.so",libs).directory(folder).redirectErrorStream(true).start()
            proc=p
            p.outputStream.close()
            val until=SystemClock.elapsedRealtime()+5000
            while(!sock.exists() && p.isAlive && SystemClock.elapsedRealtime()<until)Thread.sleep(35)
            check(sock.exists() && p.isAlive){"Android renderer could not start"}
            val renderer=LocalSocket().use { s->
                s.connect(LocalSocketAddress(sock.absolutePath,LocalSocketAddress.Namespace.FILESYSTEM))
                s.soTimeout=5000
                check(s.peerCredentials.uid==android.os.Process.myUid()){"Socket owner mismatch"}
                Vtest.verify(s.inputStream,s.outputStream)
            }
            check(Vtest.isTarget(renderer)){"VirGL drew 32 pixels with $renderer. Xclipse 540 required."}
            return "Passed • $renderer • 32 pixels verified via VirGL. Linux will verify the GLX renderer separately."
        }catch(e:Exception){
            val diagnostic=proc?.inputStream?.let{stream->
                runCatching{
                    val n=stream.available().coerceIn(0,480)
                    if(n==0)"" else String(ByteArray(n).also{stream.read(it)}).replace(libs,"[libs]").replace(folder.absolutePath,"[cache]").takeLast(180)
                }.getOrNull()
            }
            throw IllegalStateException((e.message?:e.javaClass.simpleName)+" "+diagnostic.orEmpty())
        }finally{
            proc?.let{p->
                if(p.isAlive)p.destroy()
                if(!runCatching{p.waitFor(750,TimeUnit.MILLISECONDS)}.getOrDefault(false))p.destroyForcibly()
                runCatching{p.inputStream.close()}
            }
            sock.delete();folder.delete()
        }
    }
}
