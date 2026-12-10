package app.taylor.assist

import android.app.assist.AssistStructure

/** The words of the screen he was called over, flattened for serve.py (which runs KidGuard on them first). */
object AssistText {
    const val MAX = 8000

    fun flatten(s: AssistStructure): String {
        val out = StringBuilder()
        for (i in 0 until s.windowNodeCount) walk(s.getWindowNodeAt(i).rootViewNode, out)
        return out.toString().take(MAX)
    }

    private fun walk(n: AssistStructure.ViewNode?, out: StringBuilder) {
        if (n == null || out.length >= MAX) return
        n.text?.toString()?.trim()?.takeIf { it.isNotEmpty() }?.let { out.append(it).append('\n') }
        for (i in 0 until n.childCount) walk(n.getChildAt(i), out)
    }
}
