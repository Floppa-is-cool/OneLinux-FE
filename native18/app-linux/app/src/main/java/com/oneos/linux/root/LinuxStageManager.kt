// SM-X520 elementary compatibility changes, OneOS Authors, Apache-2.0.
package com.oneos.linux.root

import android.content.Context
import android.net.Uri
import com.oneos.linux.R
import com.oneos.linux.model.LinuxOptions
import com.oneos.linux.model.StageStatus
import java.io.File

class LinuxStageManager(private val context: Context) {
    private val shell = RootShell(context)

    fun fromProject(uri:Uri):ShellResult = prepareProject {
        context.contentResolver.openInputStream(uri) ?: error("Cannot open ZIP")
    }

    // Only on explicit selection. No update service, redirect, cookies or credentials.
    fun fromGitHub():ShellResult {
        val url=java.net.URL("https://codeload.github.com/crisazas/OneOS/zip/"+StageZip.REV)
        val http=url.openConnection() as javax.net.ssl.HttpsURLConnection
        return try {
            http.instanceFollowRedirects=false
            http.connectTimeout=15000
            http.readTimeout=30000
            http.useCaches=false
            prepareProject {
                check(http.responseCode==200 && http.contentLengthLong<=50L*1024*1024){"Could not retrieve OneOS. Select the local project ZIP."}
                http.inputStream
            }
        }finally{http.disconnect()}
    }

    fun inspectStage()=shell.run("inspect-stage",timeoutSeconds=90L)

    // The pinned OneOS scripts common to both releases stay in place.
    fun updateStage(series:String):ShellResult {
        require(series in setOf("LEGACY-11","LEGACY-12","LEGACY-13","LEGACY-15","LEGACY-16","LEGACY-17","LEGACY-171","LEGACY-180","LEGACY-190","LEGACY-201","LEGACY-202","LEGACY-203","LEGACY-204","LEGACY-205","LEGACY-206","LEGACY-207","LEGACY-208","LEGACY-209","LEGACY-210","LEGACY-194","LEGACY-192"))
        val dir=File(context.cacheDir,"stage-"+java.util.UUID.randomUUID())
        return try{
            check(dir.mkdir() && File(dir,"linux").mkdir())
            fun exportAsset(asset:String,relative:String){
                context.assets.open(asset).use{input->
                    File(dir,relative).outputStream().use{output->input.copyTo(output)}
                }
            }
            exportAsset("stage.sha256","x520.sha256")
            exportAsset("x520/guest_start.sh","guest_start.sh")
            for(file in context.assets.list("x520/linux").orEmpty()){
                if(file=="session")continue
                require(file.matches(Regex("[a-zA-Z0-9._-]+")) && !file.startsWith("."))
                exportAsset("x520/linux/$file","linux/$file")
            }
            shell.run("update-stage",dir.absolutePath,series,timeoutSeconds=120L)
        }finally{dir.deleteRecursively()}
    }

    fun preflight():ShellResult = shell.run("preflight",timeoutSeconds=90L)

    private fun prepareProject(open:()->java.io.InputStream):ShellResult {
        val dir=File(context.cacheDir,"stage-"+java.util.UUID.randomUUID())
        return try{
            check(dir.mkdir())
            val manifest=context.assets.open("stage.sha256").bufferedReader().use{it.readLines()}
            val zip=open()
            StageZip.prepare(zip,dir,manifest){name->context.assets.open("x520/"+name)}
            context.assets.open("stage.sha256").use{input->File(dir,"x520.sha256").outputStream().use{input.copyTo(it)}}
            installStageFile(dir)
        }catch(e:Exception){ShellResult(1,"",e.toString())}
        finally{dir.deleteRecursively()}
    }

    fun readStatus(): StageStatus {
        val res = shell.run("status", timeoutSeconds = 15L)
        if (!res.ok) {
            return StageStatus(
                rootGranted = false,
                errorMessage = res.stderr.ifBlank { context.getString(R.string.status_root_error, res.exitCode) },
            )
        }
        return StageStatus.parse(res.stdout)
    }

    fun saveOptions(options: LinuxOptions): ShellResult =
        shell.run("write-user-env", stdin = options.toUserEnv(), timeoutSeconds = 15L)

    // Snapshot up to three validated WLAN resolvers before Android services stop.
    // Avoid overriding private DNS or VPN policy with a public resolver.
    private fun wifiResolver():String {
        val cm=context.getSystemService(android.net.ConnectivityManager::class.java) ?: return "none"
        // The root-side handoff also checks airplane mode, VPN and DNS policy.
        val network=cm.activeNetwork ?: return "offline"
        val info=cm.getNetworkCapabilities(network) ?: return "none"
        if (!info.hasTransport(android.net.NetworkCapabilities.TRANSPORT_WIFI) ||
            !info.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_VALIDATED)) return "unvalidated"
        if (!info.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_NOT_VPN)) return "vpn"
        val link=cm.getLinkProperties(network) ?: return "none"
        if (link.interfaceName!="wlan0") return "interface"
        if (link.isPrivateDnsActive || link.privateDnsServerName!=null) return "private"
        return link.dnsServers.filter { !it.isLoopbackAddress && (it is java.net.Inet4Address || !it.isLinkLocalAddress) &&
            !it.isAnyLocalAddress && !it.isMulticastAddress }
            .mapNotNull { it.hostAddress?.substringBefore('%') }
            .distinct().take(3).joinToString(",").ifEmpty { "nodns" }
    }

    fun launchLinux(options: LinuxOptions): ShellResult {
        val saved = saveOptions(options)
        if (!saved.ok) return saved
        return shell.run("launch", context.applicationInfo.nativeLibraryDir, wifiResolver(), timeoutSeconds = 90L)
    }

    fun readLog(logKey: String): ShellResult =
        shell.run("read-log", logKey, timeoutSeconds = 15L)

    fun installImageFile(
        sourceFile: File,
        distro: String,
        expectedSha256: String? = null,
    ): ShellResult {
        val args = mutableListOf("install-image", sourceFile.absolutePath, distro)
        if (!expectedSha256.isNullOrBlank()) args.add(expectedSha256.lowercase())
        return shell.run(*args.toTypedArray(), timeoutSeconds = 600L)
    }

    fun installStageFile(
        sourceFile: File,
        expectedSha256: String? = null,
    ): ShellResult {
        val args = mutableListOf("install-stage", sourceFile.absolutePath)
        if (!expectedSha256.isNullOrBlank()) args.add(expectedSha256.lowercase())
        return shell.run(*args.toTypedArray(), timeoutSeconds = 180L)
    }

    fun removeImage()=shell.run("remove-image",timeoutSeconds=120L)

    fun installSelected(image:Uri,replace:Boolean=false,progress:(Int)->Unit):ShellResult {
        val tmp=BundleFiles.create(context.cacheDir)
        try {
            (context.contentResolver.openInputStream(image) ?: error("Cannot open the selected desktop image")).use { input ->
                tmp.outputStream().use { BundleFiles.copy(input,it,progress) }
            }
            return if(replace) shell.run("upgrade-image",tmp.absolutePath,"elementary",BundleFiles.HASH,timeoutSeconds=600L)
                   else installImageFile(tmp,"elementary",BundleFiles.HASH)
        } finally { tmp.delete() }
    }
}
