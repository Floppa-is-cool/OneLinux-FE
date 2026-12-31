// Adapted from OneOS (Apache-2.0) for the SM-X520 Linux guest.
package com.oneos.linux
import com.oneos.linux.model.*
import org.junit.Test
class LinuxOptionsTest {
 @Test fun defaultsAndRoundTrip(){
    val opts=LinuxOptions()
    check(opts.desktopMode==DesktopMode.PANTHEON && opts.shareMode==ShareMode.OFF)
    check(opts.gpuMode==GpuMode.SW && !opts.lockscreenEnabled)
    check("ONEOS_GPU=zink\n" in opts.copy(gpuMode=GpuMode.ZINK).toUserEnv())
    check(GpuMode.fromEnv("zink")==GpuMode.ZINK)
    check("ONEOS_GPU=zink2\n" in opts.copy(gpuMode=GpuMode.ZINK2).toUserEnv())
    check(GpuMode.fromEnv("zink2")==GpuMode.ZINK2)
    check(GpuMode.fromEnv("zink3")==GpuMode.SW)
    check("ONEOS_GPU=virgl\n" in opts.copy(gpuMode=GpuMode.VIRGL).toUserEnv())
    for(hz in listOf(60,90)){
        val v=opts.copy(refreshHz=hz)
        val env=v.toUserEnv().lineSequence().filter{it.startsWith("ONEOS_")}.associate{it.substringBefore("=") to it.substringAfter("=")}
        check(env["ONEOS_SHARE"]=="0" && env["ONEOS_GPU"]=="sw" && env["ONEOS_DE"]=="pantheon")
        check(LinuxOptions.fromEnvMap(env)==v)
    }
    check("ONEOS_HZ=90\n" in opts.copy(refreshHz=120).toUserEnv())
 }
}
