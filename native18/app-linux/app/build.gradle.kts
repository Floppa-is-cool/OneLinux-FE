plugins {
    id("com.android.application")
}

android {
    namespace = "com.oneos.linux"
    packaging { jniLibs.useLegacyPackaging = true; jniLibs.keepDebugSymbols.add("**/*.so") }
    androidResources { noCompress.add("bin"); noCompress.add("raw") }
    compileSdk { version = release(35) }

    defaultConfig {
        applicationId = "com.oneos.linux.x520.nativeport.radv1"
        minSdk = 35
        targetSdk = 35
        versionCode = 30
        versionName = "0.20.0-radv1.2"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        debug { isDebuggable = false }
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_21
        targetCompatibility = JavaVersion.VERSION_21
    }

    buildFeatures {
        buildConfig = true
    }
}

kotlin {
    jvmToolchain(21)
}

configurations.configureEach {
    exclude(group = "androidx.core", module = "core")
    exclude(group = "androidx.core", module = "core-ktx")
    exclude(group = "androidx.customview", module = "customview")
    exclude(group = "androidx.coordinatorlayout", module = "coordinatorlayout")
    exclude(group = "androidx.drawerlayout", module = "drawerlayout")
    exclude(group = "androidx.viewpager2", module = "viewpager2")
    exclude(group = "androidx.viewpager", module = "viewpager")
    exclude(group = "androidx.appcompat", module = "appcompat")
    exclude(group = "androidx.fragment", module = "fragment")
    exclude(group = "sesl.androidx.core", module = "core-ktx")
    exclude(group = "androidx.fragment", module = "fragment-ktx")
    exclude(group = "androidx.preference", module = "preference")
    exclude(group = "androidx.recyclerview", module = "recyclerview")
    exclude(group = "androidx.swiperefreshlayout", module = "swiperefreshlayout")
    exclude(group = "androidx.slidingpanelayout", module = "slidingpanelayout")
    exclude(group = "com.google.android.material", module = "material")
}

dependencies {
    implementation(libs.bundles.sesl)
    implementation(libs.oneui.design) {
        // picker-color and picker-basic both declare namespace androidx.picker in AGP 9
        exclude(group = "io.github.oneuiproject.sesl", module = "picker-color")
    }
    implementation(libs.oneui.icons)

    testImplementation(libs.junit)
    testImplementation("org.json:json:20240303")
}
