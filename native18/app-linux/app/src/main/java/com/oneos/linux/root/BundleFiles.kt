package com.oneos.linux.root
import java.io.*
import java.nio.file.*
import java.nio.file.attribute.BasicFileAttributes
import java.security.MessageDigest

internal object BundleFiles {
    const val SIZE=577974272L
    const val HASH="6e105ddaf4fb2330395ee62102c7be23bd71a28ee7c0798dd7c4f3b67d7a2d1e"
    private val stage=Regex("stage-[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}")
    fun copy(input:InputStream,out:OutputStream,progress:(Int)->Unit){
        val hash=MessageDigest.getInstance("SHA-256")
        var count=0L
        var last=-1
        val buf=ByteArray(131072)
        while(true){
            val n=input.read(buf)
            if(n<0)break
            count+=n
            check(n>0 && count<=SIZE){"Invalid desktop length"}
            hash.update(buf,0,n)
            out.write(buf,0,n)
            val pct=(count*99/SIZE).toInt()
            if(last!=pct){last=pct; progress(pct)}
        }
        check(count==SIZE && hash.digest().joinToString(""){"%02x".format(it)}==HASH){"The selected desktop failed verification. Check the image checksum."}
        progress(100)
    }
    private fun image(cache:File):File {
        check(cache.isDirectory && !Files.isSymbolicLink(cache.toPath()))
        val dir=File(cache,"images")
        check(!Files.isSymbolicLink(dir.toPath()))
        return File(dir,"import_staging.raw")
    }
    fun create(cache:File):File {
        val f=image(cache)
        val d=f.parentFile!!
        check(d.isDirectory || d.mkdir()){"Cannot create staging directory"}
        check(f.createNewFile()){"An unfinished copy exists. Use Clean up first."}
        return f
    }
    // Never follow a link, including at the top level. Only app-owned staging names.
    fun clear(cache:File):Long {
        var bytes=0L
        val f=image(cache).toPath()
        val regular=LinkOption.NOFOLLOW_LINKS
        if(Files.isRegularFile(f,regular)){
            val n=Files.size(f)
            Files.delete(f)
            bytes+=n
        }
        for(d in checkNotNull(cache.listFiles())){
            if(!stage.matches(d.name)||!Files.isDirectory(d.toPath(),regular)) continue
            Files.walkFileTree(d.toPath(),object:SimpleFileVisitor<Path>(){
                override fun visitFile(file:Path,attrs:BasicFileAttributes):FileVisitResult {
                    Files.delete(file)
                    if(attrs.isRegularFile)bytes+=attrs.size()
                    return FileVisitResult.CONTINUE
                }
                override fun postVisitDirectory(dir:Path,exc:IOException?):FileVisitResult{
                    if(exc!=null)throw exc
                    Files.delete(dir)
                    return FileVisitResult.CONTINUE
                }
            })
        }
        return bytes
    }
}
