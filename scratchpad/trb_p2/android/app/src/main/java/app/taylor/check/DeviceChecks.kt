package app.taylor.check

import android.content.Context
import androidx.core.content.edit

/**
 * What the device checks (PHASE2_ASSISTANT 6.3) need to see, as yes/no and times only. Never screen text, never a
 * picture, never words heard: those are not kept on this side at all.
 */
object DeviceChecks {
    private const val PREFS = "device_checks"

    fun note(ctx: Context, key: String, value: String) {
        ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit {
            putString(key, value + " (" + java.text.DateFormat.getDateTimeInstance().format(java.util.Date()) + ")")
        }
    }

    fun all(ctx: Context): Map<String, String> =
        ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).all.mapValues { it.value.toString() }.toSortedMap()

    fun clear(ctx: Context) = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit { clear() }
}
