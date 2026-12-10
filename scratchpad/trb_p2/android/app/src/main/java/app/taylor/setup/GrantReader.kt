package app.taylor.setup

import android.Manifest
import android.app.role.RoleManager
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import androidx.core.net.toUri
import android.os.Build
import android.os.PowerManager
import android.provider.Settings
import android.view.inputmethod.InputMethodManager
import app.taylor.Taylor
import app.taylor.hands.HandsService
import app.taylor.keyboard.TaylorKeyboard

/** Reads each grant's state from Android and opens the exact page for it. */
class GrantReader(private val ctx: Context) {

    fun done(): Set<Grant> = Grant.entries.filter { isDone(it) }.toSet()

    fun isDone(g: Grant): Boolean = when (g) {
        Grant.NOTIFICATIONS -> Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU || has(Manifest.permission.POST_NOTIFICATIONS)
        Grant.BATTERY -> ctx.getSystemService(PowerManager::class.java).isIgnoringBatteryOptimizations(ctx.packageName)
        Grant.PAIR -> Taylor.host.paired
        Grant.HANDS -> handsOn(ctx)
        Grant.ROLE -> roleHeld(ctx)
        Grant.OVERLAY -> Settings.canDrawOverlays(ctx)
        Grant.MIC -> has(Manifest.permission.RECORD_AUDIO)
        Grant.CAMERA -> has(Manifest.permission.CAMERA)
        Grant.KEYBOARD -> keyboardOn(ctx)
    }

    private fun has(p: String) = ctx.checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED

    /** The Settings page for a step; null for the steps the app asks for itself (runtime permissions, pairing). */
    fun intent(g: Grant): Intent? {
        val pkg = ("package:" + ctx.packageName).toUri()
        return when (g) {
            Grant.BATTERY -> Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, pkg)
            Grant.HANDS -> Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)
            Grant.ROLE -> firstThatOpens(Intent(Settings.ACTION_MANAGE_DEFAULT_APPS_SETTINGS), Intent(Settings.ACTION_VOICE_INPUT_SETTINGS))
            Grant.OVERLAY -> Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, pkg)
            Grant.KEYBOARD -> Intent(Settings.ACTION_INPUT_METHOD_SETTINGS)
            else -> null
        }
    }

    /** The restricted-settings step (Android 13+): App info, where the three-dot menu has Allow restricted settings. */
    fun appInfo() = Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, ("package:" + ctx.packageName).toUri())

    private fun firstThatOpens(vararg intents: Intent): Intent =
        intents.firstOrNull { it.resolveActivity(ctx.packageManager) != null } ?: intents.last()

    companion object {
        fun handsComponent(ctx: Context) = ComponentName(ctx, HandsService::class.java)

        fun handsOn(ctx: Context): Boolean {
            val list = Settings.Secure.getString(ctx.contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES) ?: return false
            return enabledIn(list, handsComponent(ctx))
        }

        /** Settings keeps the list as "pkg/cls:pkg/.cls"; either spelling counts. */
        fun enabledIn(list: String, c: ComponentName): Boolean = list.split(':').any {
            val e = ComponentName.unflattenFromString(it.trim())
            e != null && e.packageName == c.packageName && e.className == c.className
        }

        fun roleHeld(ctx: Context): Boolean =
            ctx.getSystemService(RoleManager::class.java)?.isRoleHeld(RoleManager.ROLE_ASSISTANT) == true

        fun keyboardOn(ctx: Context): Boolean = ctx.getSystemService(InputMethodManager::class.java)
            .enabledInputMethodList.any { it.packageName == ctx.packageName && it.serviceName == TaylorKeyboard::class.java.name }
    }
}
