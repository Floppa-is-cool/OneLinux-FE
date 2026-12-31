// Adapted from OneOS app-android full SystemsActivity. Apache 2.0.
package com.fahadali.oneos.ui
import android.content.*
import android.os.Bundle
import android.view.*
import android.widget.*
import androidx.appcompat.app.AlertDialog
import androidx.fragment.app.Fragment
import androidx.recyclerview.widget.*
import com.oneos.linux.R
import com.oneos.linux.ui.LogViewerActivity
import com.oneos.linux.model.LinuxOptions
import com.oneos.linux.root.ShellResult
import java.util.concurrent.Executors

internal val io=Executors.newSingleThreadExecutor()
internal val Context.prefs get()=getSharedPreferences("entry",0)
internal val Context.options get()=LinuxOptions(refreshHz=prefs.getInt("hz",90),gpuMode=if(GpuBridge.radvTrial(this))com.oneos.linux.model.GpuMode.ZINK2 else if(GpuBridge.radvTrial(this,true))com.oneos.linux.model.GpuMode.ZINK else if(GpuBridge.nativeTrial(this))com.oneos.linux.model.GpuMode.RADEONSI else if(GpuBridge.enabled(this))com.oneos.linux.model.GpuMode.VIRGL else com.oneos.linux.model.GpuMode.SW)
internal fun ShellResult.checked() {
    check(ok){stderr.ifBlank{stdout.ifBlank{"Root request failed ($exitCode)"}}.takeLast(900)}
}
internal fun Context.notice(title:String,message:String) {
    AlertDialog.Builder(this).setTitle(title).setMessage(message).setPositiveButton(android.R.string.ok,null).show()
}

open class SystemsActivity: ToolbarActivity(){
    override val screenTitle: CharSequence get()=getString(R.string.systems_title)
    override val layoutRes get()=R.layout.activity_systems
    override fun createFragment():Fragment=SystemsFragment()
    override fun redirect()=if(prefs.getBoolean("seen",false))null else Intent(this,OnboardingActivity::class.java)
    override fun onCreate(savedInstanceState:Bundle?){
        super.onCreate(savedInstanceState)
        if(!isFinishing) ArtworkTransitions.prepare(this)
    }
}
class SystemsFragment:Fragment(){
    override fun onCreateView(i:LayoutInflater,c:ViewGroup?,s:Bundle?)=FrameLayout(i.context).apply{
        addView(Frost(i.context).apply{showImage(R.drawable.pantheon_settings)},-1,-1)
        i.inflate(R.layout.systems_screen,this,true)
    }
    private var known=false
    private var selected=0
    private var cardWidth=0
    private var cardHeight=0
    private fun dp(v:Int)=(v*resources.displayMetrics.density).toInt()
    private class Holder(val card:View):RecyclerView.ViewHolder(card)
    override fun onViewCreated(view:View,s:Bundle?){
        val a=requireActivity()
        selected=s?.getInt("selection")?:0
        view.findViewById<TextView>(R.id.systems_hero_subtitle).visibility=View.VISIBLE
        view.findViewById<TextView>(R.id.systems_hero_subtitle).text=DeviceGate.reason(a)?:"Choose a system for your Galaxy Tab S10 FE"
        view.findViewById<View>(R.id.systems_update_banner).visibility=View.GONE
        val carousel=view.findViewById<RecyclerView>(R.id.systems_carousel)
        val manager=LinearLayoutManager(a,RecyclerView.HORIZONTAL,false)
        carousel.layoutManager=manager
        carousel.itemAnimator=null
        carousel.clipToPadding=false
        val snap=PagerSnapHelper()
        snap.attachToRecyclerView(carousel)
        val adapter=object:RecyclerView.Adapter<Holder>(){
            override fun getItemCount()=2
            override fun getItemViewType(position:Int)=position
            override fun onCreateViewHolder(parent:ViewGroup,type:Int)=Holder(layoutInflater.inflate(R.layout.systems_card,parent,false))
            override fun onBindViewHolder(holder:Holder,position:Int){
                val v=holder.card
                val side=dp(if(resources.getBoolean(R.bool.home_two_pane))8 else 4)
                v.layoutParams=RecyclerView.LayoutParams(cardWidth,cardHeight).apply{setMargins(side,0,side,0)}
                val art=v.findViewById<OsArtworkView>(R.id.systems_artwork)
                val host=position==1
                if(host)art.host()
                val name=if(host)"One UI 9" else "elementary OS"
                v.findViewById<TextView>(R.id.systems_badge).apply{
                    visibility=View.VISIBLE
                    text=if(host)"Host" else if(known)"Set up" else "Experimental"
                    setBackgroundResource(R.drawable.oneos_systems_badge_bg)
                }
                v.findViewById<Button>(R.id.systems_features).apply{
                    visibility=if(host || cardHeight<dp(370))View.GONE else View.VISIBLE
                    text="Desktop pictures"
                    setOnClickListener{a.gallery()}
                }
                val primary=v.findViewById<Button>(R.id.systems_primary)
                fun open(){
                    if(host){a.notice(name,"One UI is running. It remains the host when you switch systems.");return}
                    val why=DeviceGate.reason(a)
                    if(why!=null){a.notice("Unsupported tablet",why);return}
                    val next=if(known)EnvironmentActivity::class.java else SetupProgressActivity::class.java
                    ArtworkTransitions.start(a,Intent(a,next),art)
                }
                primary.text=if(host)"Current system" else if(known)"Open" else getString(R.string.catalog_set_up)
                primary.isEnabled=!host
                primary.setOnClickListener{open()}
                v.setOnClickListener{open()}
                v.contentDescription=name
                v.findViewById<View>(R.id.systems_more).setOnClickListener{anchor->
                    PopupMenu(a,anchor).apply{
                        menu.add("Details").setOnMenuItemClickListener{
                            a.notice(name,if(host)"Android 17 • SM-X520" else "Pantheon • ARM64 • 2304 × 1440\nSoftware by default. RADV + Zink and RadeonSI available for one start.\nThe original switcher stops Android apps and temporarily weakens SELinux protection.")
                            true
                        }
                        if(!host)menu.add("Desktop pictures").setOnMenuItemClickListener{a.gallery();true}
                        if(!host)menu.add("Clean up").setOnMenuItemClickListener{a.cleanup();true}
                        if(!host)menu.add("Preview switch").setOnMenuItemClickListener{
                            SwitchConfirm.preview(a as SystemsActivity,art);true
                        }
                        if(!host)menu.add("Check installed system").setOnMenuItemClickListener{
                            ArtworkTransitions.start(a,Intent(a,SetupProgressActivity::class.java),art);true
                        }
                        show()
                    }
                }
            }
        }
        carousel.addOnLayoutChangeListener{_,_,_,_,_,_,_,_,_->
            val wide=resources.getBoolean(R.bool.home_two_pane)
            val h=carousel.height-carousel.paddingTop-carousel.paddingBottom
            if(h<=0 || carousel.width==0)return@addOnLayoutChangeListener
            val aspect=if(wide)1050f/1548 else 730f/1464
            val w=minOf((h*aspect).toInt(),(carousel.width*.78f).toInt())
            if(cardWidth==w&&carousel.adapter!=null)return@addOnLayoutChangeListener
            cardWidth=w;cardHeight=(w/aspect).toInt().coerceIn(1,h)
            carousel.post{
                if(!isAdded)return@post
                val pad=((carousel.width-w)/2-dp(if(wide)8 else 4)).coerceAtLeast(0)
                carousel.setPadding(pad,carousel.paddingTop,pad,carousel.paddingBottom)
                carousel.adapter=adapter
                manager.scrollToPositionWithOffset(selected,0)
                carousel.post{scaleCards(carousel)}
            }
        }
        carousel.addOnScrollListener(object:RecyclerView.OnScrollListener(){
            override fun onScrolled(rv:RecyclerView,dx:Int,dy:Int)=scaleCards(rv)
            override fun onScrollStateChanged(rv:RecyclerView,state:Int){
                if(state==RecyclerView.SCROLL_STATE_IDLE)snap.findSnapView(manager)?.let{selected=manager.getPosition(it).coerceIn(0,1)}
            }
        })
    }
    override fun onSaveInstanceState(out:Bundle){super.onSaveInstanceState(out);out.putInt("selection",selected)}
    override fun onResume(){
        super.onResume()
        known=requireContext().prefs.getBoolean("installed",false)
        view?.findViewById<RecyclerView>(R.id.systems_carousel)?.adapter?.notifyDataSetChanged()
    }
    private fun scaleCards(carousel: androidx.recyclerview.widget.RecyclerView) {
        val centre = carousel.paddingLeft + (carousel.width - carousel.paddingLeft - carousel.paddingRight) / 2f
        for (index in 0 until carousel.childCount) {
            val child = carousel.getChildAt(index)
            if (child.width == 0) continue
            val params = child.layoutParams as androidx.recyclerview.widget.RecyclerView.LayoutParams
            val step = child.width + params.leftMargin + params.rightMargin
            val distance = (kotlin.math.abs((child.left + child.right) / 2f - centre) / step).coerceIn(0f, 1f)
            val eased = distance * distance * (3f - 2f * distance)
            val scale = 1f - .08f * eased
            child.pivotX = child.width / 2f
            child.pivotY = child.height / 2f
            child.scaleX = scale
            child.scaleY = scale
        }
    }

}
