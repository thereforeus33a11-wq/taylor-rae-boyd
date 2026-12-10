package app.taylor.hands

import android.accessibilityservice.AccessibilityService
import android.os.Handler
import android.os.Looper
import android.provider.Settings

/** His keyboard in while he drives, the owner's back the moment he stops (Android 11+). */
class KeyboardSwitch(private val service: AccessibilityService) {
    private var ownerIme: String? = null
    private val main = Handler(Looper.getMainLooper())

    fun switchIn() {
        if (ownerIme != null) return
        val current = Settings.Secure.getString(service.contentResolver, Settings.Secure.DEFAULT_INPUT_METHOD) ?: return
        val his = service.packageName + "/.keyboard.TaylorKeyboard"
        if (current == his) return
        if (service.softKeyboardController.switchToInputMethod(his)) ownerIme = current
    }

    fun switchBack() {
        val back = ownerIme ?: return
        service.softKeyboardController.switchToInputMethod(back)
        ownerIme = null
    }

    fun test(ms: Long) { main.post { switchIn() }; main.postDelayed({ switchBack() }, ms) }
}
