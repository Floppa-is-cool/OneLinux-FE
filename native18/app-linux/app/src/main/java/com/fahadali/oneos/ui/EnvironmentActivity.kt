// OneOS Android full edition, X520-specific checks and Linux actions. Apache 2.0.
package com.fahadali.oneos.ui
import android.app.KeyguardManager
import android.content.*
import android.os.*
import android.view.*
import android.widget.*
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.widget.Toolbar
import androidx.fragment.app.Fragment
import com.oneos.linux.R
import com.oneos.linux.root.LinuxStageManager
import com.oneos.linux.model.StageStatus
import com.oneos.linux.ui.LogViewerActivity
import dev.oneuiproject.oneui.layout.ToolbarLayout

internal fun Context.conditions():Conditions{
    val lock=runCatching{getSystemService(KeyguardManager::class.java)?.isDeviceSecure}.getOrNull()
    val b=registerReceiver(null,IntentFilter(Intent.ACTION_BATTERY_CHANGED))
    val raw=b?.getIntExtra(BatteryManager.EXTRA_LEVEL,-1)?:-1
    val scale=b?.getIntExtra(BatteryManager.EXTRA_SCALE,0)?:0
    return Conditions(lock,if(scale>0 && raw>=0)raw*100/scale else null,
        b?.getIntExtra(BatteryManager.EXTRA_STATUS,0) in listOf(BatteryManager.BATTERY_STATUS_CHARGING,BatteryManager.BATTERY_STATUS_FULL),
        b?.takeIf{it.hasExtra(BatteryManager.EXTRA_TEMPERATURE)}?.getIntExtra(BatteryManager.EXTRA_TEMPERATURE,0))
}
internal fun Context.localCheck():String?=DeviceGate.reason(this) ?: conditions().refusal()

class EnvironmentActivity:EdgeToEdgeActivity(){
    private lateinit var art:OsArtworkView
    private lateinit var boot:Button
    private var ready=false
    private var generation=0
    override fun onCreate(savedInstanceState:Bundle?){
        super.onCreate(savedInstanceState)
        ArtworkTransitions.prepare(this)
        setContentView(R.layout.activity_environment)
        applyEdgeToEdgeInsets(findViewById(R.id.environment_window))
        art=findViewById(R.id.environment_artwork)
        ArtworkTransitions.bindTarget(this,art)
        findViewById<TextView>(R.id.environment_title).text="elementary OS"
        findViewById<Toolbar>(R.id.environment_toolbar)?.apply{
            setNavigationIcon(dev.oneuiproject.oneui.R.drawable.ic_oui_back)
            setNavigationOnClickListener{finishAfterTransition()}
        }
        findViewById<ToolbarLayout>(R.id.environment_toolbar_layout)?.apply{
            setTitle("elementary OS");setNavigationButtonAsBack()
            setNavigationButtonOnClickListener{finishAfterTransition()}
        }
        findViewById<View>(R.id.environment_scroll).apply{setPadding(paddingLeft,paddingTop,paddingRight,(112*resources.displayMetrics.density).toInt())}
        boot=findViewById(R.id.environment_boot)
        boot.filterTouchesWhenObscured=true
        boot.setOnClickListener{ if(ready)SwitchConfirm.show(this) else refresh() }
    }
    override fun onResume(){super.onResume();refresh()}
    private fun refresh(){
        val g=++generation
        ready=false
        boot.isEnabled=false;boot.text="Checking…"
        val ctx=applicationContext
        val reason=DeviceGate.reason(ctx)
        if(reason!=null){render(null,reason);return}
        io.execute{
            var st:StageStatus?=null
            val result=runCatching{
                val m=LinuxStageManager(ctx)
                val status=m.readStatus();st=status
                check(status.readyToLaunch){status.errorMessage?:"The install is incomplete or already mounted."}
                val response=m.preflight()
                response.checked()
                check(response.stdout.lineSequence().any{it=="OK:preflight"}){"Unexpected preflight response"}
            }
            runOnUiThread{
                if(!isDestroyed && !isFinishing && generation==g)render(st,result.exceptionOrNull()?.let{it.message?:it.toString()})
            }
        }
    }
    private fun render(st:StageStatus?,error:String?){
        val battery=conditions()
        val refusal=error?:battery.refusal()
        val col=findViewById<LinearLayout>(R.id.environment_cards)
        col.removeAllViews()
        val checks=PrebootCards.section(col)
        val pad=(resources.displayMetrics.density*10).toInt()
        checks.setPadding(pad,pad,pad,pad)
        val charge=battery.battery?.let{"$it%"+(if(battery.charging)" • Charging" else "")} ?: "Unknown"
        val temperature=battery.tenths?.let{" • ${it/10f} °C"}.orEmpty()
        Cards.tileGrid(checks,listOf(
            Cards.Tile(R.drawable.ic_oneos_check_root,"Root",if(st?.rootGranted==true)"Granted" else "Unavailable",if(st?.rootGranted==true)Level.OK else Level.BLOCK),
            Cards.Tile(R.drawable.ic_oneos_check_space,"Storage",StageStatus.formatBytes(DeviceGate.space(this))+" free",Level.INFO),
            Cards.Tile(R.drawable.ic_oneos_check_battery,"Battery",charge+temperature,Level.INFO),
            Cards.Tile(R.drawable.ic_oneos_check_lock,"Screen lock",when(battery.secure){true->"On";false->"Off";else->"Unknown"},if(battery.secure==false)Level.OK else Level.BLOCK)))
        if(refusal!=null)PrebootCards.row(PrebootCards.section(col),"Switch unavailable",refusal)
        val system=PrebootCards.section(col,"System")
        PrebootCards.row(system,"Pantheon",if(GpuBridge.radvTrial(this))"RADV + Zink • next start only" else if(GpuBridge.nativeTrial(this))"RadeonSI trial • next boot only • X11 copy" else if(GpuBridge.enabled(this))"Xclipse via VirGL if verified • llvmpipe fallback • Sharing off" else "Software rendering • Android storage sharing off")
        PrebootCards.row(system,"Refresh rate","${options.refreshHz} Hz requested",true){chooseRate{refresh()}}
        PrebootCards.row(system,"Preview boot screens","No switch or root actions during the preview",true){SwitchConfirm.preview(this,art)}
        Presets.more(col,this)
        ready=refusal==null && st?.readyToLaunch==true
        boot.text=if(ready)getString(R.string.environment_boot,"elementary OS") else "Check again"
        boot.isEnabled=true
    }
    fun startCheckedBoot(){
        if(!ready || isFinishing || isDestroyed)return
        localCheck()?.let{notice("Switch unavailable",it);return}
        if(!handoff.authorize()){notice("Switch already requested","Review Last session before reopening the controller.");return}
        ready=false;boot.isEnabled=false
        try{ArtworkTransitions.start(this,Intent(this,BootProgressActivity::class.java),art)}
        catch(e:Exception){handoff.cancel();notice("Cannot open boot screen",e.toString());refresh()}
    }
}
internal fun EdgeToEdgeActivity.chooseRate(done:()->Unit){
    AlertDialog.Builder(this).setTitle("Refresh rate").setSingleChoiceItems(arrayOf("90 Hz","60 Hz"),if(options.refreshHz==90)0 else 1){d,i->
        prefs.edit().putInt("hz",if(i==0)90 else 60).apply();d.dismiss();done()
    }.setNegativeButton(android.R.string.cancel,null).show()
}
internal fun EdgeToEdgeActivity.preview(art:OsArtworkView?=null){
    ArtworkTransitions.start(this,Intent(this,BootProgressActivity::class.java).putExtra("preview",true),art)
}
private object Presets {
    fun more(col:LinearLayout,a:EdgeToEdgeActivity){
        val card=PrebootCards.section(col,"Diagnostics")
        PrebootCards.row(card,"Last session","Read the OneLinux-FE logs with root",true){
            DeviceGate.reason(a)?.let{a.notice("Device",it)}?:a.startActivity(Intent(a,LogViewerActivity::class.java))
        }
        PrebootCards.row(card,"How to return","Press both volume keys for 3 seconds",true){
            a.notice("Return to One UI","Open Applications → Switch to One UI and confirm, or hold both volume buttons for three seconds. If the device is unresponsive, hold Side and Volume Down for more than seven seconds to force a restart. Unsaved data can be lost.")
        }
    }
}
class AdvancedActivity:ToolbarActivity(){
    override val screenTitle:CharSequence get()="Settings"
    override fun createFragment()=SettingsFragment()
}
class SettingsFragment:Fragment(){
    override fun onCreateView(inflater:LayoutInflater,container:ViewGroup?,state:Bundle?):View{
        val a=requireActivity() as AdvancedActivity
        val scroll=ScrollView(a)
        val c=LinearLayout(a).apply{orientation=LinearLayout.VERTICAL;val p=(16*resources.displayMetrics.density).toInt();setPadding(p,p,p,p)}
        scroll.addView(c)
        val card=PrebootCards.section(c,"OneLinux-FE • SM-X520")
        PrebootCards.row(card,"This tablet",DeviceGate.reason(a)?:"Galaxy Tab S10 FE • X520XXUBDZJA")
        PrebootCards.row(card,"Desktop pictures","Explore the ARM64 host screenshots",true){a.gallery()}
        PrebootCards.row(card,"Clean up","Clear temporary files or remove the installed image",true){a.cleanup()}
        PrebootCards.row(card,"Preview boot screens","No switch or root request",true){SwitchConfirm.preview(a)}
        PrebootCards.row(card,"Refresh rate","Choose 60 or 90 Hz",true){a.chooseRate{}}
        PrebootCards.row(card,"Check setup","Check or install the desktop image",true){
            DeviceGate.reason(a)?.let{a.notice("Device",it)}?:startActivity(Intent(a,SetupProgressActivity::class.java))
        }
        val radios=PrebootCards.section(c,"Before switching")
        fun radio(title:String,subtitle:String,action:String) {
            PrebootCards.row(radios,title,subtitle,true){
                try { startActivity(Intent(action)) }
                catch (_:ActivityNotFoundException){ a.notice(title,"Open One UI Settings to connect.") }
            }
        }
        radio("Wi-Fi","Enable before switching • join WPA2 in the Linux session window",android.provider.Settings.ACTION_WIFI_SETTINGS)
        radio("Bluetooth","Linux pairing needs an idle controller • One UI connections may drop",android.provider.Settings.ACTION_BLUETOOTH_SETTINGS)
        Presets.more(c,a)
        PrebootCards.row(PrebootCards.section(c),"About","OneLinux-FE 0.20 RADV 1.8 • Mayo • Independent engineering build",true){
            a.notice("OneLinux-FE • elementary OS","SM-X520 compatibility fork of crisazas/OneOS, based on OneLineage by WeWaffles. Experimental. Host tests only. OneOS Authors, Apache 2.0. The elementary icon and license are in assets/credits.")
        }
        return scroll
    }
}
