package app.taylor.hands

import android.accessibilityservice.AccessibilityService
import android.content.Context
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import androidx.core.content.edit
import app.taylor.check.DeviceChecks

/** His keyboard in while he drives, the owner's back the moment he stops (Android 11+), the owner's id saved. */
class KeyboardSwitch(private val service: AccessibilityService) {
    private val main = Handler(Looper.getMainLooper())
    private val swap by lazy {
        val prefs = service.getSharedPreferences("keyboard", Context.MODE_PRIVATE)
        ImeSwap(
            object : ImeSwap.Store {
                override var ownerIme: String?
                    get() = prefs.getString("ownerIme", null)
                    set(v) = prefs.edit(commit = true) { if (v == null) remove("ownerIme") else putString("ownerIme", v) }
            },
            { Settings.Secure.getString(service.contentResolver, Settings.Secure.DEFAULT_INPUT_METHOD) },
            { id -> service.softKeyboardController.switchToInputMethod(id) },
            service.packageName + "/.keyboard.TaylorKeyboard",
        )
    }

    fun switchIn() = swap.switchIn()
    fun switchBack() = swap.switchBack()

    /** Device check 7: his keyboard for a few seconds, then back, with what happened noted. */
    fun test(ms: Long) {
        main.post {
            val a = swap.switchIn()
            main.postDelayed({
                val b = swap.switchBack()
                DeviceChecks.note(service, "check7.keyboard",
                    "before ${a.before}; switch ${if (a.switched) "worked" else "refused"}, then ${a.after}; " +
                        "back ${if (b.switched) "worked" else "refused"}, then ${b.after}")
            }, ms)
        }
    }
}
