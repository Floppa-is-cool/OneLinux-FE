package com.fahadali.oneos.ui
import android.content.Context
import android.os.Build
import android.os.StatFs
object DeviceGate {
    fun reason(c:Context):String?=when {
        Build.MODEL!="SM-X520" -> "This build requires SM-X520 Wi-Fi. Found "+Build.MODEL
        Build.FINGERPRINT!="samsung/gts10fewifieea/gts10fewifi:17/CP2A.260605.016/X520XXUBDZJA_OXMBDZJA:user/release-keys" ||
        Build.VERSION.SECURITY_PATCH!="2026-09-05" || Build.VERSION.SDK_INT!=37 -> "Requires X520XXUBDZJA, Android 17, September 2026 patch"
        Build.SUPPORTED_ABIS.firstOrNull()!="arm64-v8a" -> "ARM64 required"
        !c.cacheDir.absolutePath.startsWith("/data/user/0/") -> "Primary tablet user required"
        else -> null
    }
    fun space(c:Context)=StatFs(c.filesDir.absolutePath).availableBytes
}
