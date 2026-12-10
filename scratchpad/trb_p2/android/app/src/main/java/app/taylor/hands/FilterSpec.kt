package app.taylor.hands

import android.view.accessibility.AccessibilityEvent

/**
 * What the accessibility service listens to. An empty or missing package list would mean every app, so a spec
 * can't be built without at least one package; idle is his own app with no events.
 */
class FilterSpec private constructor(val packages: Set<String>, val eventTypes: Int) {
    init {
        require(packages.isNotEmpty()) { "a filter needs at least one package" }
        require(packages.none { it.isBlank() }) { "a blank package name" }
    }

    val isIdle get() = eventTypes == 0 && packages == setOf(OWN)

    override fun equals(other: Any?) = other is FilterSpec && other.packages == packages && other.eventTypes == eventTypes
    override fun hashCode() = packages.hashCode() * 31 + eventTypes
    override fun toString() = "FilterSpec($packages, $eventTypes)"

    companion object {
        const val OWN = "app.taylor"
        const val DRIVE_EVENTS = AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED or
            AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED or AccessibilityEvent.TYPE_VIEW_SCROLLED
        val IDLE = FilterSpec(setOf(OWN), 0)
        fun driving(pkg: String) = FilterSpec(linkedSetOf(OWN, pkg), DRIVE_EVENTS)
    }
}
