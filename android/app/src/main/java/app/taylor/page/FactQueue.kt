package app.taylor.page

/**
 * Facts waiting for his page. A fact leaves the queue only when the page's hook confirms it ('ok'), so nothing said
 * before the page exists (or while it reloads) is lost. At most [MAX]; the oldest goes first when full; the same
 * text twice in a row is kept once.
 */
class FactQueue {
    data class Item(val text: String, val fn: String, val onDelivered: (() -> Unit)?)
    private val items = ArrayDeque<Item>()

    /** [fn]: the hook's function, "fact" or "calledUp". */
    @Synchronized fun add(text: String, onDelivered: (() -> Unit)? = null, fn: String = "fact") {
        if (items.lastOrNull()?.text == text) return
        if (items.size >= MAX) items.removeFirst()
        items.addLast(Item(text, fn, onDelivered))
    }

    @Synchronized fun peek(): Item? = items.firstOrNull()
    @Synchronized fun size() = items.size
    @Synchronized fun clear() = items.clear()

    /** The page confirmed [text]: drop it and run its callback. */
    fun confirmed(text: String) {
        val cb = synchronized(this) {
            val i = items.firstOrNull() ?: return
            if (i.text != text) return
            items.removeFirst()
            i.onDelivered
        }
        cb?.invoke()
    }

    companion object { const val MAX = 20 }
}
