// Adapted from OneOS app-android full setup screen, Apache 2.0.
package com.fahadali.oneos.ui
import android.content.*
import android.net.Uri
import android.os.Bundle
import android.view.*
import android.widget.*
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts.OpenDocument
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.widget.Toolbar
import androidx.appcompat.widget.SeslProgressBar
import androidx.lifecycle.*
import com.oneos.linux.R
import com.oneos.linux.root.LinuxStageManager
import com.oneos.linux.model.StageStatus

enum class Step { CHECK, PROJECT, IMAGE, READY }
data class SetupState(val step:Step=Step.CHECK,val detail:String="Check for an existing installation with temporary root. This check leaves your Linux files untouched.",val busy:Boolean=false,val percent:Int=0,val failure:Boolean=false,val offer:String="")
class SetupJob:ViewModel(){
    val state=MutableLiveData(SetupState())
    private var running=false
    fun run(c:Context,uri:Uri?=null,approved:String="",image:Uri?=null){
        if(running||state.value?.step==Step.READY)return
        running=true
        val app=c.applicationContext
        state.value=SetupState(Step.CHECK,"Checking tablet and root access…",true)
        io.execute{
            var at=Step.CHECK
            val next=try{
                DeviceGate.reason(app)?.let{error(it)}
                check(handoff.idle()){"A switch is pending."}
                val manager=LinuxStageManager(app)
                fun read():StageStatus{
                    val status=manager.readStatus()
                    check(status.rootGranted){status.errorMessage?:"Root access was not granted."}
                    check(!status.mounted){"Linux is mounted. Return to One UI first."}
                    check(!status.imageExists || status.readyToLaunch){"Another or incomplete image is present. It has been preserved."}
                    return status
                }
                val detected=manager.inspectStage().also{it.checked()}.stdout.trim()
                check(detected in setOf("LEGACY-11","LEGACY-12","LEGACY-13","LEGACY-15","LEGACY-16","LEGACY-17","LEGACY-171","LEGACY-180","LEGACY-190","LEGACY-201","LEGACY-202","LEGACY-203","LEGACY-204","LEGACY-205","LEGACY-206","LEGACY-207","LEGACY-208","LEGACY-209","LEGACY-210","LEGACY-194","LEGACY-192","IMAGE-16","CURRENT","EMPTY")){"Unrecognized inspection result. No changes made."}
                val action=if(uri!=null)"EMPTY" else approved
                check(action.isEmpty() || detected==action){"The installation changed. Check again."}
                val legacy=detected.startsWith("LEGACY-")
                if(legacy && action.isEmpty()){
                    val version=when(detected){"LEGACY-210"->"0.20 RADV 1.7";"LEGACY-209"->"0.20 RADV 1.6";"LEGACY-208"->"0.20 RADV 1.5";"LEGACY-207"->"0.20 RADV 1.4";"LEGACY-206"->"0.20 RADV 1.3";"LEGACY-205"->"0.20 RADV 1.2";"LEGACY-204"->"0.20 RADV 1.1";"LEGACY-203"->"0.20 alpha3";"LEGACY-202"->"0.20 alpha2";"LEGACY-201"->"0.20 alpha1";"LEGACY-194"->"0.19 alpha4";"LEGACY-192"->"0.19 alpha2 or alpha3";"LEGACY-190"->"0.19 alpha1";"LEGACY-180"->"0.18";"LEGACY-171"->"0.17.1";"LEGACY-17"->"0.17.0";"LEGACY-16"->"0.16";"LEGACY-15"->"0.15";"LEGACY-13"->"0.13–0.14";"LEGACY-12"->"0.12";else->"0.09–0.11"}
                    SetupState(detail="Verified One Elementary $version. A local update is available. Your Linux files are unchanged.",offer=detected)
                }else{
                    if(legacy){
                        state.postValue(SetupState(Step.CHECK,"Backing up and verifying the compatibility files…",true))
                        manager.updateStage(detected).checked()
                    }
                    if ((legacy && manager.inspectStage().also{it.checked()}.stdout.trim()=="IMAGE-16") ||
                        (detected=="IMAGE-16" && action.isEmpty())) {
                        SetupState(detail="The expanded elementary OS image is ready to install. Your home and apps in the writable layer are kept.",offer="IMAGE-16")
                    } else {
                    if(detected=="IMAGE-16"){
                        at=Step.IMAGE
                        check(DeviceGate.space(app)>=(2L shl 30)){"Set aside at least 2 GiB for the image update."}
                        manager.installSelected(requireNotNull(image),replace=true){n->
                            state.postValue(SetupState(at,"Updating the verified desktop image…",true,n))
                        }.checked()
                    }
                    var status=read()
                    if(!status.readyToLaunch && (action.isEmpty() || legacy)){
                        val msg=if(detected=="EMPTY")"No OneLinux-FE installation found." else "Compatibility files verified. The Linux image is missing."
                        SetupState(detail="$msg Installation needs 12 GiB free.",offer=if(legacy)"CURRENT" else detected)
                    }else{
                        if(!status.scriptsReady){
                            check(detected=="EMPTY"){"Existing files preserved. Check script permissions."}
                            check(DeviceGate.space(app)>=(12L shl 30)){"Set aside at least 12 GiB before setup."}
                            at=Step.PROJECT
                            state.postValue(SetupState(at,if(uri==null)"Getting OneLinux-FE files from GitHub…" else "Verifying the project ZIP…",true))
                            (if(uri==null)manager.fromGitHub() else manager.fromProject(uri)).checked()
                            status=read()
                        }
                        check(status.scriptsReady){"The OneLinux-FE files are incomplete."}
                        if(!status.imageExists){
                            at=Step.IMAGE
                            check(DeviceGate.space(app)>=(11L shl 30)){"Set aside 11 GiB before installing the desktop."}
                            manager.installSelected(requireNotNull(image){ "Choose the ARM64 .raw image after checking setup." }){n->
                                state.postValue(SetupState(at,if(n==100)"Installing the verified image…" else "Verifying the selected desktop…",true,n))
                            }.checked()
                            status=read()
                        }
                        check(status.readyToLaunch){"Could not confirm the installed image."}
                        app.prefs.edit().putBoolean("installed",true).apply()
                        SetupState(Step.READY,"Installation verified. Preflight checks your tablet. A switch requires separate confirmation.")
                    }
                }
                }
            }catch(e:Exception){SetupState(at,e.message?:e.toString(),failure=true)}
            android.os.Handler(android.os.Looper.getMainLooper()).post {running=false; state.value=next}
        }
    }
}

class SetupProgressActivity:EdgeToEdgeActivity(){
    private lateinit var job:SetupJob
    private val picker=registerForActivityResult(OpenDocument()){uri->if(uri!=null)job.run(this,uri)}
    private val imagePicker=registerForActivityResult(OpenDocument()){uri->
        if(uri!=null){
            val offer=job.state.value?.offer.orEmpty()
            if(offer in setOf("CURRENT","EMPTY","IMAGE-16")) job.run(this,approved=offer,image=uri)
        }
    }
    private val hold=object:OnBackPressedCallback(false){
        override fun handleOnBackPressed(){Toast.makeText(this@SetupProgressActivity,"Finishing the current step…",Toast.LENGTH_SHORT).show()}
    }
    override fun onCreate(savedInstanceState:Bundle?){
        super.onCreate(savedInstanceState)
        ArtworkTransitions.prepare(this)
        setContentView(R.layout.activity_setup_progress)
        applyEdgeToEdgeInsets(findViewById(R.id.setup_window))
        layoutInflater.inflate(R.layout.setup_progress_screen,findViewById<ViewGroup>(R.id.fragment_container),true)
        val art=findViewById<OsArtworkView>(R.id.setup_artwork)
        ArtworkTransitions.bindTarget(this,art)
        val toolbar=findViewById<Toolbar>(R.id.setup_toolbar)
        toolbar.title="Set up elementary OS"
        toolbar.setNavigationIcon(dev.oneuiproject.oneui.R.drawable.ic_oui_back)
        toolbar.setNavigationOnClickListener{onBackPressedDispatcher.onBackPressed()}
        onBackPressedDispatcher.addCallback(this,hold)
        job=ViewModelProvider(this)[SetupJob::class.java]
        val list=findViewById<LinearLayout>(R.id.setup_steps)
        Cards.round(list)
        val steps=listOf("Check this tablet","Prepare OneLinux-FE","Install elementary OS").map { label->
            val row=layoutInflater.inflate(R.layout.setup_step,list,false)
            row.findViewById<TextView>(R.id.setup_step_title).text=label
            list.addView(row);row
        }
        val primary=findViewById<Button>(R.id.setup_primary)
        val secondary=findViewById<Button>(R.id.setup_secondary)
        primary.visibility=View.VISIBLE
        primary.filterTouchesWhenObscured=true
        primary.setOnClickListener {
            when(job.state.value?.step){
                Step.CHECK,Step.PROJECT,Step.IMAGE->{
                    val offer=job.state.value?.offer.orEmpty()
                    val update=offer.startsWith("LEGACY-")
                    val imageUpdate=offer=="IMAGE-16"
                    val title=when{imageUpdate->"Update desktop image?";update->"Update compatibility files?";offer.isEmpty()->"Check installation?";else->"Install elementary OS?"}
                    val message=when{
                        imageUpdate->"Install the expanded elementary OS image and retain the previous image as a backup. Your Linux home stays in the existing writable layer."
                        update->"Use temporary root to back up and replace verified compatibility files in /data/local/tmp/oneos. This updates the shared OneOS stage. Keep the previous app installed, but use RADV 1.8 for this stage after updating. Your Linux home and image stay in place. No switch will start."
                        offer.isEmpty()->"Use existing temporary root to check the OneLinux-FE folder, active mounts and file hashes. This does not install, update or start Linux."
                        else->"Use temporary root to install missing files in /data/local/tmp/oneos. First setup downloads about 25 MB from GitHub. Android stays running."
                    }
                    AlertDialog.Builder(this).setTitle(title).setMessage(message + if(offer in setOf("CURRENT","EMPTY","IMAGE-16")) " Choose the downloaded 0.20 ARM64 .raw file. Setup verifies its size and SHA-256." else "")
                        .setPositiveButton(when{imageUpdate->"Update desktop";update->"Update files";offer.isEmpty()->"Check";else->"Install"}){_,_->if(offer in setOf("CURRENT","EMPTY","IMAGE-16")) imagePicker.launch(arrayOf("*/*")) else job.run(this,approved=offer)}
                        .setNegativeButton(android.R.string.cancel,null).show()
                }
                Step.READY->ArtworkTransitions.start(this,Intent(this,EnvironmentActivity::class.java),art,true)
                null->Unit
            }
        }
        secondary.filterTouchesWhenObscured=true
        secondary.setOnClickListener{
            val st=job.state.value
            if(st?.failure==true && st.step==Step.PROJECT)
                AlertDialog.Builder(this).setTitle("Use a local OneOS ZIP?").setMessage("Choose the pinned GitHub ZIP. Setup will verify it and use temporary root to finish installation.")
                    .setPositiveButton("Choose ZIP"){_,_->picker.launch(arrayOf("*/*"))}
                    .setNegativeButton(android.R.string.cancel,null).show()
            else finishAfterTransition()
        }
        job.state.observe(this){s->
            val i=s.step.ordinal
            hold.isEnabled=s.busy
            listOf(primary,secondary).forEach{it.isEnabled=!s.busy}
            if(s.busy)window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) else window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
            findViewById<TextView>(R.id.setup_title).text=when{ s.failure->"Setup stopped";s.offer.startsWith("LEGACY-")->"Update available";s.offer.isNotEmpty()->"Ready to install";i==3->"Setup complete";else->"Setting up elementary OS" }
            primary.text=when{
                s.failure->"Check again"
                s.offer.startsWith("LEGACY-")->"Update files"
                s.offer=="IMAGE-16"->"Update desktop"
                s.offer.isNotEmpty()->"Install"
                else->listOf("Check installation","Preparing…","Installing…","Preflight")[i]
            }
            secondary.text=if(s.failure && i==1)"Local ZIP" else if(i==3)"Done" else "Back"
            findViewById<TextView>(R.id.setup_subtitle).apply{text=s.detail;visibility=View.VISIBLE}
            findViewById<TextView>(R.id.setup_artwork_state).text=if(s.busy&&s.percent>0)"${s.percent}%" else if(i==3)"Ready" else "Step ${i+1} of 3"
            findViewById<SeslProgressBar>(R.id.setup_linear_progress).apply{isIndeterminate=s.busy&&s.percent==0;progress=(i*100+s.percent)/3}
            steps.forEachIndexed{j,v->
                v.findViewById<ImageView>(R.id.setup_step_icon).setImageResource(when{ j<i->R.drawable.ic_setup_complete;j==i->R.drawable.ic_oneos_step_current;else->R.drawable.ic_oneos_step_pending })
                v.findViewById<TextView>(R.id.setup_step_detail).apply{text=if(j<i)"Complete" else if(j==i&&s.busy)"In progress" else "";visibility=if(text.isEmpty())View.GONE else View.VISIBLE}
            }
        }
    }
}
