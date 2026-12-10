package app.taylor.service

import android.content.Context
import androidx.core.content.edit

/** What decision 9 needs after a restart: was his service running, and were Hands or Ears on then. */
class RunState(ctx: Context) {
    private val p = ctx.getSharedPreferences("run_state", Context.MODE_PRIVATE)
    var wasRunning: Boolean
        get() = p.getBoolean("wasRunning", false)
        set(v) = p.edit { putBoolean("wasRunning", v) }
    var handsWasOn: Boolean
        get() = p.getBoolean("handsWasOn", false)
        set(v) = p.edit { putBoolean("handsWasOn", v) }
    var earsWasOn: Boolean
        get() = p.getBoolean("earsWasOn", false)
        set(v) = p.edit { putBoolean("earsWasOn", v) }
    /** Written at once (commit), so a Stop holds even if the process dies right after (review FIX2 7). */
    var stopped: Boolean
        get() = p.getBoolean("stopped", false)
        set(v) = p.edit(commit = true) { putBoolean("stopped", v) }
    var pairedBrowser: String?
        get() = p.getString("pairedBrowser", null)
        set(v) = p.edit(commit = true) { if (v == null) remove("pairedBrowser") else putString("pairedBrowser", v) }
    var roleKnown: Boolean
        get() = p.getBoolean("roleKnown", false)
        set(v) = p.edit { putBoolean("roleKnown", v) }
}
