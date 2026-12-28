// Adapted from OneOS (Apache-2.0) for the SM-X520 Linux guest.
package com.oneos.linux
import com.oneos.linux.model.*
import org.junit.Test
class StageStatusTest {
 @Test fun eligibility(){
    val status=StageStatus.parse("""root_ok=1
device_id=x520
distro=elementary
img_exists=1
img_fstype=erofs
scripts_ok=1
mounted=0""")
    check(status.readyToLaunch && status.options==LinuxOptions())
    for(s in listOf(status.copy(rootGranted=false), status.copy(deviceId="x400"), status.copy(mounted=true),
       status.copy(scriptsReady=false),status.copy(imageFstype="ext4"),status.copy(imageExists=false),
       status.copy(distro="ubuntu"), StageStatus.parse(""))) check(!s.readyToLaunch)
 }
}
