plugins {
    id("com.android.application")
}

android {
    namespace = "app.taylor"
    compileSdk = 36

    defaultConfig {
        applicationId = "app.taylor"
        minSdk = 30
        targetSdk = 36
        versionCode = 1
        versionName = "0.2.0-a6"
    }

    // No signing key here: the one key both of his apps share lives only on his phone, and every APK he installs is
    // signed there (tools/sign_on_phone.sh). Release builds come out unsigned; debug builds are for tests here only.
    buildTypes {
        getByName("release") {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_21
        targetCompatibility = JavaVersion.VERSION_21
    }

    testOptions {
        unitTests.isIncludeAndroidResources = true
    }

    lint {
        abortOnError = true
        warningsAsErrors = false
        checkReleaseBuilds = false
        lintConfig = file("lint.xml")
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.18.0")
    implementation("androidx.webkit:webkit:1.15.0")

    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.18.1")
    testImplementation("androidx.test:core:1.7.0")
}
