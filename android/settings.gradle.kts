pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}
rootProject.name = "taylor-android"
// app.taylor: his page, his hands, the phone's long press, his keyboard.
// app.taylor.screen (his browser) joins this build as ":screen" when hands slice 2 builds it.
include(":app")
