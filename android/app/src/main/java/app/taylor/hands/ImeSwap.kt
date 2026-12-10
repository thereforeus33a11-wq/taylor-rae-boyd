package app.taylor.hands

/**
 * His keyboard in, the owner's back (review S18). The owner's keyboard id is saved before the switch, so a process
 * death or an unbind while his keyboard is in can't leave the owner without theirs: the next connect switches back.
 * Pure Kotlin over [store], [current] and [switchTo].
 */
class ImeSwap(
    private val store: Store,
    private val current: () -> String?,
    private val switchTo: (String) -> Boolean,
    private val his: String,
) {
    interface Store { var ownerIme: String? }

    data class Report(val before: String?, val switched: Boolean, val after: String?)

    fun switchIn(): Report {
        val before = current()
        if (before == null || before == his || store.ownerIme != null) return Report(before, false, before)
        store.ownerIme = before
        val ok = switchTo(his)
        if (!ok) store.ownerIme = null
        return Report(before, ok, current())
    }

    /**
     * Back to the owner's keyboard if his is (or might be) in. Safe to call any time. If the owner has since picked
     * a third keyboard (neither his nor the saved one), the saved id is stale: it is dropped and nothing switches
     * (review FIX2 9).
     */
    fun switchBack(): Report {
        val before = current()
        val owner = store.ownerIme ?: return Report(before, false, before)
        if (before != null && before != his && before != owner) { store.ownerIme = null; return Report(before, false, before) }
        val ok = if (before == owner) true else switchTo(owner)
        if (ok) store.ownerIme = null
        return Report(before, ok, current())
    }
}
