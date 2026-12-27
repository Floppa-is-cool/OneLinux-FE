// Adapted for Galaxy Tab S10 FE. Read a fixed list of verified files only.
package com.oneos.linux.root
import java.io.*
import java.security.MessageDigest
import java.util.zip.ZipInputStream
object StageZip {
    const val REV="b7d466449c9e3e6f40124d1541b2a5a5888d6b57"
    fun hash(data:ByteArray)=MessageDigest.getInstance("SHA-256").digest(data).joinToString(""){"%02x".format(it)}
    fun prepare(input:InputStream,folder:File,index:List<String>,asset:(String)->InputStream) {
        require(folder.isDirectory && folder.list()?.isEmpty()==true)
        val missing=index.associate{it.substringAfter("  ") to it.substringBefore("  ")}.toMutableMap()
        fun save(name:String, data:ByteArray) {
            require(hash(data)==missing.remove(name)){"Unexpected or modified file: $name"}
            val file=File(folder,name)
            require(file.canonicalPath.startsWith(folder.canonicalPath+"/"))
            file.parentFile!!.mkdirs()
            require(file.createNewFile())
            file.writeBytes(data)
        }
        val prefix="OneOS-$REV/switcher/assets/"
        var total=0L
        ZipInputStream(input.buffered()).use { z->
            val buf=ByteArray(65536)
            while(true){
                val e=z.nextEntry?:break
                val name=e.name.removePrefix(prefix)
                val accept=e.name.startsWith(prefix)&&name in missing&&!name.contains('/')&&name !in listOf("guest_start.sh","guest_prepare.sh")
                val out=if(accept) ByteArrayOutputStream() else null
                while(true){
                    val n=z.read(buf)
                    if(n<0)break
                    total+=n
                    require(total<=160L*1024*1024 && (out?.size()?:0)+n<=6*1024*1024){"Unexpected archive size"}
                    out?.write(buf,0,n)
                }
                if(out!=null)save(name,out.toByteArray())
            }
        }
        for(name in missing.keys.toList()){
            require(name.startsWith("linux/")||name in listOf("guest_start.sh","guest_prepare.sh","guards.txt","services_patched.jar")){"Original project ZIP missing $name"}
            save(name,asset(name).use { it.readBytes() })
        }
        check(missing.isEmpty())
    }
}
