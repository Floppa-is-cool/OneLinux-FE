package com.fahadali.oneos.ui
import android.app.Activity
import android.content.Intent
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import com.oneos.linux.model.StageStatus
import com.oneos.linux.root.BundleFiles
import com.oneos.linux.root.LinuxStageManager

internal fun Activity.gallery(){ startActivity(Intent(this,PicturesActivity::class.java)) }

internal fun Activity.cleanup(){
    val app=applicationContext
    fun perform(remove:Boolean) {
        Toast.makeText(app,if(remove)"Checking the installed image…" else "Checking temporary files…",Toast.LENGTH_SHORT).show()
        io.execute {
            val result=runCatching {
                check(handoff.idle()){"A switch is pending. No cleanup was started."}
                if(remove){
                    DeviceGate.reason(app)?.let{error(it)}
                    val r=LinuxStageManager(app).removeImage()
                    r.checked()
                    check(r.stdout.lineSequence().any{it=="OK:removed-image"}){"Could not confirm removal. Check setup."}
                    app.prefs.edit().putBoolean("installed",false).apply()
                    "Base image removed. Set up again from this APK to use your Linux home."
                }else{
                    val n=BundleFiles.clear(app.cacheDir)
                    if(n==0L)"No temporary setup files remain." else "Cleared "+StageStatus.formatBytes(n)+" of setup files."
                }
            }
            runOnUiThread{
                if(!isFinishing && !isDestroyed){
                    if(remove && result.isSuccess && this is SystemsActivity)recreate()
                    else notice(if(result.isSuccess)"Clean up" else "Cleanup stopped",result.getOrNull()?:result.exceptionOrNull().toString())
                }
                if(remove && result.isSuccess) Toast.makeText(app,result.getOrThrow(),Toast.LENGTH_LONG).show()
            }
        }
    }
    fun prompt(remove:Boolean){
        val dialog=AlertDialog.Builder(this).setTitle(if(remove)"Remove installed image?" else "Clear temporary files?")
            .setMessage(if(remove)"Use temporary root to verify and delete only /data/local/tmp/oneos/system.raw (391 MiB). Switch back to One UI first. Your Linux home, OneOS scripts and the desktop inside this APK will stay. Setup can reinstall the image."
                else "Remove incomplete desktop copies and temporary OneOS setup files from this app’s cache. Your installed desktop and Linux home will stay. No root needed.")
            .setNegativeButton(android.R.string.cancel,null)
            .setPositiveButton(if(remove)"Remove image" else "Clear files"){_,_->perform(remove)}.show()
        dialog.getButton(AlertDialog.BUTTON_POSITIVE).filterTouchesWhenObscured=true
        dialog.window?.setBackgroundBlurRadius(48)
    }
    AlertDialog.Builder(this).setTitle("Clean up")
        .setItems(arrayOf("Clear temporary setup files","Remove installed image  ·  391 MiB")){_,i->prompt(i==1)}
        .setNegativeButton(android.R.string.cancel,null).show()
}
