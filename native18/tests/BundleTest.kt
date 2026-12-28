import com.oneos.linux.root.BundleFiles as B
import java.io.*
import java.nio.file.Files
import java.util.zip.ZipFile
fun main(args:Array<String>){
    ZipFile(args[0]).use{z->
        val image=File(args[1])
        check(z.getEntry("assets/pantheon.raw")==null && image.length()==B.SIZE)
        val out=OutputStream.nullOutputStream()
        val progress=mutableListOf<Int>()
        image.inputStream().use{B.copy(it,out){i->progress.add(i)}}
        check(progress==(0..100).toList())
        fun reject(s:InputStream){
            val result=runCatching{s.use{B.copy(it,out){n->check(n<100)}}}
            check(result.exceptionOrNull() is IllegalStateException)
        }
        reject(ByteArrayInputStream(ByteArray(20)))
        reject(SequenceInputStream(image.inputStream(),ByteArrayInputStream(byteArrayOf(1))))
        val src=image.inputStream()
        val altered=byteArrayOf((src.read() xor 1).toByte())
        reject(SequenceInputStream(ByteArrayInputStream(altered),src))
        println("PASS external desktop, SHA-256, streaming progress, short, oversized and modified images")
    }
    val root=Files.createTempDirectory("fe-cache").toFile()
    val cache=File(root,"cache").apply{mkdir()}
    val external=File(root,"home").apply{mkdir()}
    val keep=File(external,"keep").apply{writeText("preserved")}
    val f=B.create(cache)
    f.writeText("one")
    check(runCatching{B.create(cache)}.isFailure)
    val d=File(cache,"stage-"+java.util.UUID.randomUUID()).apply{mkdir()}
    File(d,"files").writeText("two")
    Files.createSymbolicLink(File(d,"link").toPath(),external.toPath())
    val other=File(cache,"stage-other").apply{mkdir()}
    check(B.clear(cache)==6L && B.clear(cache)==0L)
    check(!f.exists() && !d.exists() && other.exists() && keep.readText()=="preserved")
    check(f.parentFile.delete())
    Files.createSymbolicLink(f.parentFile.toPath(),external.toPath())
    check(runCatching{B.clear(cache)}.isFailure && runCatching{B.create(cache)}.isFailure)
    Files.delete(f.parentFile.toPath())
    root.deleteRecursively()
    println("PASS scoped cache cleanup, idempotency, symlinks, no overwrite and unrelated data preserved")
}
