package app.taylor

import android.app.Application

class TaylorApp : Application() {
    override fun onCreate() {
        super.onCreate()
        Taylor.init(this)
    }
}
