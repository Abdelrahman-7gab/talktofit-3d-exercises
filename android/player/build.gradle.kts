plugins {
    alias(libs.plugins.android.library)
    alias(libs.plugins.compose)
}

android {
    namespace = "app.talktofit.exerciseplayer"
    compileSdk = 36
    defaultConfig {
        minSdk = 31
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }
    buildFeatures { compose = true }
    // The tests on a device draw a few clips.
    sourceSets["androidTest"].assets.srcDir("../../data")
}


tasks.withType<Test>().configureEach {
    maxHeapSize = "2g"
    inputs.dir("../../data").withPathSensitivity(PathSensitivity.RELATIVE)
}

dependencies {
    implementation(platform(libs.compose.bom))
    api(libs.compose.ui)
    implementation(libs.annotation)
    testImplementation(libs.junit)
    testImplementation(libs.json)
    androidTestImplementation(libs.test.junit)
    androidTestImplementation(libs.test.runner)
}
