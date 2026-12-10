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

    companion object {
        /**
         * One spelling for a keyboard id, the way ComponentName.unflattenFromString(...).flattenToString() gives it:
         * "pkg/.Cls" becomes "pkg/pkg.Cls" (review FIX3 N3). Ids without a "/" are kept as they are.
         */
        fun canon(id: String?): String? {
            if (id == null) return null
            val slash = id.indexOf('/')
            if (slash <= 0 || slash == id.length - 1) return id
            val pkg = id.substring(0, slash)
            val cls = id.substring(slash + 1)
            return pkg + "/" + if (cls.startsWith(".")) pkg + cls else cls
        }
        fun same(a: String?, b: String?) = a != null && b != null && canon(a) == canon(b)
    }

    fun switchIn(): Report {
        val before = current()
        if (before == null || same(before, his) || store.ownerIme != null) return Report(before, false, before)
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
        if (before != null && !same(before, his) && !same(before, owner)) { store.ownerIme = null; return Report(before, false, before) }
        val ok = if (same(before, owner)) true else switchTo(owner)
        if (ok) store.ownerIme = null
        return Report(before, ok, current())
    }
}
