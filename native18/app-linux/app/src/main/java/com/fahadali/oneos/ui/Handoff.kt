// Adapted from OneOS Android screen-lock gate G16, battery rule and launch cancellation.
package com.fahadali.oneos.ui
internal data class Conditions(val secure:Boolean?,val battery:Int?,val charging:Boolean,val tenths:Int?) {
    fun refusal():String?=when{
        secure==null -> "Could not read the screen lock."
        secure -> "OneLinux-FE blocks switching on a device with a secure screen lock. Keep your protection in place. You can still preview the handoff."
        battery==null || battery !in 0..100 || tenths==null -> "Battery or temperature unavailable."
        battery<30 && !charging -> "OneLinux-FE requires at least 30% battery or charging."
        tenths>=420 -> "Let the tablet cool below 42 °C."
        else -> null
    }
}
// Volatile, one-shot consent. Restored intents never confer authority.
internal class Handoff {
    enum class Phase { IDLE, AUTHORIZED, CHECKING, SENT }
    private var phase=Phase.IDLE
    @Synchronized fun idle()=phase==Phase.IDLE
    @Synchronized fun authorize()=move(Phase.IDLE,Phase.AUTHORIZED)
    @Synchronized fun begin()=move(Phase.AUTHORIZED,Phase.CHECKING)
    @Synchronized fun send()=move(Phase.CHECKING,Phase.SENT)
    @Synchronized fun cancel():Boolean {
        if(phase==Phase.SENT)return false
        phase=Phase.IDLE
        return true
    }
    private fun move(from:Phase,to:Phase):Boolean {
        if(phase!=from)return false
        phase=to
        return true
    }
}
internal val handoff=Handoff()
