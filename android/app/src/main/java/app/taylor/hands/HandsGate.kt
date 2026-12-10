package app.taylor.hands

import app.taylor.gate.AppTick
import app.taylor.gate.GateInputs

/**
 * Every read and gesture path of his hands goes through here (PHASE2_ASSISTANT 3.1 and 4.1). Pure Kotlin.
 * [driving] is the package of the app he is driving in a session, null when there is no session.
 */
object HandsGate {
    const val SHADE = "com.android.systemui"

    /** Hands on, Real screen on, not paused, not stopped, not quiet hours, KidGuard not stepped away. */
    fun live(g: GateInputs, nowMs: Long, stopped: Boolean): Boolean =
        g.hands && g.realScreen && !g.paused && !stopped && !g.quiet && !g.kidStepped(nowMs)

    fun filter(g: GateInputs, nowMs: Long, stopped: Boolean, driving: String?): FilterSpec {
        if (!live(g, nowMs, stopped) || driving == null || NeverHis.contains(driving)) return FilterSpec.IDLE
        if (g.tick(driving) == AppTick.NOT) return FilterSpec.IDLE
        return FilterSpec.driving(driving)
    }

    /** Window content: the active window's root only, nodes of the driven, ticked app only. */
    fun mayRead(g: GateInputs, nowMs: Long, stopped: Boolean, driving: String?, nodePackage: String?): Boolean =
        live(g, nowMs, stopped) && driving != null && nodePackage == driving && g.tick(driving) != AppTick.NOT &&
            !NeverHis.contains(driving)

    /**
     * A gesture: the target app must be the one in front (TargetAppGuard), ticked "his account", and not a
     * Settings or home screen app while the look-only Safety item is on. Never on a never-his app or a FIXED 2
     * screen ([frontClass], [frontTitle]), whatever the Safety items say.
     */
    fun mayGesture(
        g: GateInputs, nowMs: Long, stopped: Boolean, driving: String?, frontPackage: String?,
        lookOnlyPackages: Set<String>, frontClass: String? = null, frontTitle: String? = null,
    ): Boolean {
        if (!live(g, nowMs, stopped) || driving == null) return false
        if (NeverHis.contains(driving) || NeverHis.contains(frontPackage)) return false
        if (FixedTargets.blocks(frontPackage, frontClass, frontTitle)) return false
        if (!TargetAppGuard.ok(frontPackage, driving)) return false
        if (g.tick(driving) != AppTick.HIS) return false
        if (g.settingsLook && driving in lookOnlyPackages) return false
        return true
    }

    /** A window picture follows his sight setting: 'words' means none. */
    fun mayPicture(g: GateInputs, nowMs: Long, stopped: Boolean, driving: String?): Boolean =
        mayRead(g, nowMs, stopped, driving, driving) && g.sight != "words"

    fun shadeTicked(g: GateInputs) = g.tick(SHADE) != AppTick.NOT
}

object TargetAppGuard {
    fun ok(frontPackage: String?, driving: String?): Boolean =
        frontPackage != null && driving != null && frontPackage == driving
}
