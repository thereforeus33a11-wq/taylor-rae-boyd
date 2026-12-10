
// @@ -63,6 +63,17 @@ object GenericAppAutomator {
        return service.getScreenText()
    }

    /**
     * What to answer instead of reading or capturing the screen while this app's own
     * window is in front, or null when another app is. An action that reads the screen
     * asks this first, so the step fails with the true reason instead of reporting an
     * empty screen or a capture that "did not work".
     */
    fun ownScreenRefusal(): String? {
        val service = OpenDroidAccessibilityService.getInstance() ?: return null
        return if (service.isOwnWindowInFront()) OWN_SCREEN_NOT_READ else null
    }

    fun pressBack(): Boolean {
        val service = OpenDroidAccessibilityService.getInstance() ?: return false
        return service.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK)
