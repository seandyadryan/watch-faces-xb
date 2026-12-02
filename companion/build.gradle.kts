plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    val signingPath = providers.environmentVariable("XB_RELEASE_STORE_FILE").orNull
    if (signingPath != null) {
        val uploadKey = signingConfigs.create("upload") {
            storeFile = file(signingPath)
            storePassword = providers.environmentVariable("XB_RELEASE_STORE_PASSWORD").get()
            keyAlias = "xbwatchfaces"
            keyPassword = storePassword
        }
        buildTypes.named("release") { signingConfig = uploadKey }
    }
    namespace = "com.deploydulupulangnanti.xbwatchfaces.companion"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.deploydulupulangnanti.xbwatchfaces"
        minSdk = 30
        targetSdk = 36
        versionCode = 360000001
        versionName = "1.0.0"
    }
    buildFeatures { compose = true }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

kotlin { jvmToolchain(17) }

dependencies {
    implementation(platform("androidx.compose:compose-bom:2025.10.00"))
    implementation("androidx.activity:activity-compose:1.11.0")
    implementation("androidx.compose.material3:material3")
}
