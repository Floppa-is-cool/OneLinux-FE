// Adapted from OneOS app-android full BootProgressActivity. Apache 2.0.
package com.fahadali.oneos.ui
import android.content.Intent
import android.os.*
import android.view.*
import android.widget.*
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.widget.Toolbar
import androidx.appcompat.app.AlertDialog
import com.oneos.linux.R
import com.oneos.linux.root.LinuxStageManager
class BootProgressActivity:EdgeToEdgeActivity(){
    private var preview=false
    private var cancelled=false
    private var committed=false
    private val handler=Handler(Looper.getMainLooper())
    private val status get()=findViewById<TextView>(R.id.boot_status)
    private val cancel get()=findViewById<Button>(R.id.boot_cancel)
    override fun onCreate(savedInstanceState:Bundle?){
        super.onCreate(savedInstanceState)
        preview=intent.getBooleanExtra("preview",false)
        if(!preview && (savedInstanceState!=null || !handoff.begin())){finish();return}
        ArtworkTransitions.prepare(this)
        setContentView(R.layout.activity_boot_progress)
        findViewById<View>(R.id.boot_window).setOnApplyWindowInsetsListener { root, insets ->
            val bars = insets.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout())
            root.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            insets
        }
        ArtworkTransitions.bindTarget(this, findViewById(R.id.boot_artwork))
        // The ways back, said once more on the last screen before One UI closes (0.4.43, UX audit).
        findViewById<TextView>(R.id.boot_back).text = "Return to One UI by holding both volume buttons for 3 seconds."
        findViewById<TextView>(R.id.boot_title).apply {
            text = "elementary OS"
            if (!resources.getBoolean(R.bool.home_two_pane)) visibility = View.GONE
        }
        findViewById<Toolbar>(R.id.boot_toolbar).apply {
            setNavigationIcon(dev.oneuiproject.oneui.R.drawable.ic_oui_back)
            setNavigationContentDescription(androidx.appcompat.R.string.abc_action_bar_up_description)
            if (!resources.getBoolean(R.bool.home_two_pane)) title = "elementary OS"
            if (preview) subtitle = getString(R.string.environment_preview)
            setNavigationOnClickListener { cancelBoot() }
        }
        findViewById<Button>(R.id.boot_cancel).setOnClickListener { cancelBoot() }
        onBackPressedDispatcher.addCallback(this,object:OnBackPressedCallback(true){
            override fun handleOnBackPressed()=cancelBoot()
        })
        findViewById<View>(R.id.boot_apps).visibility=View.GONE
        if(preview){
            status.text="Preview only • Checking elementary OS"
            handler.postDelayed({
                if(!cancelled && !isFinishing && !isDestroyed){
                    if(!hasWindowFocus()){cancelBoot();return@postDelayed}
                    startActivity(Intent(this,GapSplashActivity::class.java).putExtra("preview",true))
                    finish()
                }
            },3200)
            return
        }
        status.text="Checking the system image, tablet and root access…"
        val ctx=applicationContext
        io.execute{
            val m=LinuxStageManager(ctx)
            val checked=runCatching{
                ctx.localCheck()?.let{error(it)}
                check(m.readStatus().readyToLaunch){"The system is no longer ready."}
                val response=m.preflight()
                response.checked()
                check(response.stdout.lineSequence().any{it=="OK:preflight"}){"Unexpected preflight response"}
            }
            runOnUiThread{
                if(cancelled || isDestroyed || isFinishing)return@runOnUiThread
                val why=checked.exceptionOrNull()?.toString()?:localCheck()
                if(why!=null){fail(why);return@runOnUiThread}
                status.text="Checks passed. Preparing to switch…"
                handler.postDelayed({commit(m)},2000)
            }
        }
    }
    private fun commit(m:LinuxStageManager){
        if(cancelled || isDestroyed || isFinishing)return
        if(!hasWindowFocus() || !lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)){
            fail("Keep OneLinux-FE in the foreground to switch.");return
        }
        localCheck()?.let{fail(it);return}
        if(!handoff.send()){fail("Switch authorization expired.");return}
        committed=true
        cancel.isEnabled=false;cancel.setText(R.string.boot_cannot_cancel)
        status.text="Requesting the switch to elementary OS…"
        val opts=options
        io.execute{
            val result=runCatching{
                if(opts.gpuMode==com.oneos.linux.model.GpuMode.RADEONSI || opts.gpuMode==com.oneos.linux.model.GpuMode.ZINK || opts.gpuMode==com.oneos.linux.model.GpuMode.ZINK2)check(GpuBridge.consume(applicationContext)){"Could not consume trial"}
                m.launchLinux(opts).checked()
            }
            runOnUiThread{
                if(!isDestroyed && !isFinishing){
                    if(result.isFailure){
                        fail("The controller could not confirm dispatch. Check Last session before retrying.\n"+result.exceptionOrNull().toString())
                    }else{
                        status.text="Launching elementary OS…"
                        handler.postDelayed({checkLog(m)},5000)
                    }
                }
            }
        }
    }
    private fun checkLog(m:LinuxStageManager){
        io.execute{
            val log=runCatching{m.readLog("takeover").stdout}.getOrDefault("")
            val refused=log.lineSequence().lastOrNull{it.contains("PREFLIGHT REFUSED")||it.contains("ERROR:")}
            runOnUiThread{
                if(!isDestroyed && !isFinishing){
                    if(refused!=null)fail(refused)
                    else {
                        status.text="Awaiting handoff. If One UI stays open, check Last session before trying again."
                        cancel.isEnabled=true; cancel.text="Close this screen"
                        cancel.setOnClickListener{finish()}
                    }
                }
            }
        }
    }
    private fun fail(detail:String){
        if(!committed){handoff.cancel();cancelled=true}
        status.text="Switch stopped"
        AlertDialog.Builder(this).setTitle("Check the session").setMessage(detail).setCancelable(false)
            .setPositiveButton(android.R.string.ok){_,_->finish()}.show()
    }
    private fun cancelBoot(){
        if(committed)return
        cancelled=true
        handler.removeCallbacksAndMessages(null)
        if(!preview)handoff.cancel()
        finishAfterTransition()
    }
    override fun onStop(){
        super.onStop()
        if(!committed&&!isFinishing&&!cancelled){cancelled=true;if(!preview)handoff.cancel();finish()}
    }
    override fun onDestroy(){handler.removeCallbacksAndMessages(null);super.onDestroy()}
}
