package app.taylor.hands

import android.accessibilityservice.AccessibilityService

/** The one place the service's filter is set. A unit test checks no other file sets it. */
object ServiceInfoApplier {
    fun apply(service: AccessibilityService, spec: FilterSpec) {
        val info = service.serviceInfo ?: return
        info.packageNames = spec.packages.toTypedArray()
        info.eventTypes = spec.eventTypes
        service.serviceInfo = info
    }
}
