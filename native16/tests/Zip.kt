import java.io.*
import com.oneos.linux.root.StageZip
import java.nio.file.Files
fun main(args:Array<String>){
 val assets=File("app-linux/app/src/main/assets")
 val lines=File(assets,"stage.sha256").readLines()
 fun checkZip(index:List<String>){
    val folder=Files.createTempDirectory("zip-check").toFile()
    try{
       File(args.single()).inputStream().use{z->StageZip.prepare(z,folder,index){File(assets,"x520/$it").inputStream()}}
       check(folder.walk().count{it.isFile}==lines.size)
    }finally{folder.deleteRecursively()}
 }
 checkZip(lines)
 println("OK Kotlin upstream ZIP and "+lines.size+" stage files")
 for(file in listOf("oneos_switch.sh","linux/device.env")){
    val result=runCatching{checkZip(lines.map{if(it.endsWith("  "+file)) "0".repeat(64)+it.drop(64) else it})}
    check(result.exceptionOrNull()?.message=="Unexpected or modified file: $file")
    println("OK hash mismatch refused "+file)
 }
}
