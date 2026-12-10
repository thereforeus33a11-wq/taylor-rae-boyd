package app.taylor.hands

import android.accessibilityservice.AccessibilityService

/** The global-action table (3.1). Anything not named here is refused, always. The constants are only compared,
 *  never sent to Android here, so the Android 12 ones are safe on Android 11. */
@android.annotation.SuppressLint("InlinedApi")
object GlobalActions {
    val ALWAYS = setOf(AccessibilityService.GLOBAL_ACTION_BACK, AccessibilityService.GLOBAL_ACTION_HOME)
    val SHADE = setOf(
        AccessibilityService.GLOBAL_ACTION_RECENTS,
        AccessibilityService.GLOBAL_ACTION_NOTIFICATIONS,
        AccessibilityService.GLOBAL_ACTION_QUICK_SETTINGS,
        AccessibilityService.GLOBAL_ACTION_DISMISS_NOTIFICATION_SHADE,
    )
    /** Named so the refusal is visible in code and tests: never his, whatever the switches say. */
    val NEVER = setOf(
        AccessibilityService.GLOBAL_ACTION_LOCK_SCREEN,
        AccessibilityService.GLOBAL_ACTION_POWER_DIALOG,
        AccessibilityService.GLOBAL_ACTION_TAKE_SCREENSHOT,
        AccessibilityService.GLOBAL_ACTION_TOGGLE_SPLIT_SCREEN,
        AccessibilityService.GLOBAL_ACTION_ACCESSIBILITY_SHORTCUT,
        AccessibilityService.GLOBAL_ACTION_ACCESSIBILITY_BUTTON,
        AccessibilityService.GLOBAL_ACTION_ACCESSIBILITY_BUTTON_CHOOSER,
        AccessibilityService.GLOBAL_ACTION_ACCESSIBILITY_ALL_APPS,
        AccessibilityService.GLOBAL_ACTION_KEYCODE_HEADSETHOOK,
    )

    /** [driving]: he is in a driven session with the gate live. */
    fun allowed(action: Int, driving: Boolean, appAllowlist: Boolean, shadeTicked: Boolean): Boolean = when {
        !driving -> false
        action in NEVER -> false
        action in ALWAYS -> true
        action in SHADE -> !appAllowlist && shadeTicked
        else -> false
    }
}
