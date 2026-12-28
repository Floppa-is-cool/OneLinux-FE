package com.fahadali.oneos.ui
fun main(){
 val ok=Conditions(false,30,false,419)
 check(ok.refusal()==null)
 check(ok.copy(battery=2,charging=true).refusal()==null)
 for(c in listOf(ok.copy(battery=29),ok.copy(tenths=420),ok.copy(secure=true),ok.copy(secure=null),ok.copy(battery=null),ok.copy(tenths=null)))check(c.refusal()!=null)
 val h=Handoff()
 check(!h.begin() && !h.send())
 check(h.authorize() && !h.authorize() && !h.send())
 check(h.begin() && !h.begin())
 check(h.cancel() && !h.send())
 check(h.authorize() && h.begin() && h.send())
 check(!h.send() && !h.cancel() && !h.authorize())
 println("PASS pre-boot battery, temperature, lock, missing readings, cancellation, stale authorization and duplicate dispatch")
}
