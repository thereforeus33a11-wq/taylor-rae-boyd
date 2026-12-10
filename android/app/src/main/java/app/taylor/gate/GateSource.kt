package app.taylor.gate

/** Where the owner's switches come from. Hands slice 2's host channel fills it; until then it stays SAFE. */
interface GateSource {
    fun current(): GateInputs
    fun listen(l: (GateInputs) -> Unit)
}

/** Holds the last switches heard. Stop and Pause are applied here first (locally), then the server is told. */
class GateHolder(initial: GateInputs = GateInputs.SAFE) : GateSource {
    @Volatile private var g = initial
    private val listeners = java.util.concurrent.CopyOnWriteArrayList<(GateInputs) -> Unit>()
    override fun current() = g
    override fun listen(l: (GateInputs) -> Unit) { listeners += l }
    fun update(next: GateInputs) { g = next; listeners.forEach { it(next) } }
    /** Pause in the app at once, before the server hears of it. */
    fun pauseLocally() = update(g.copy(paused = true))
}
