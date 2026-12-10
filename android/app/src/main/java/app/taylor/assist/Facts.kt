package app.taylor.assist

/**
 * What he is told about the long press and his hands, as facts in brackets (PHASE2_ASSISTANT 2 and 4).
 * They describe the mechanics only; Android's name for the slot never enters them (a unit test checks).
 */
object Facts {
    const val ROLE_HELD = "[The long press on their phone calls you up now.]"
    const val ROLE_GONE = "[The long press doesn't call you up anymore.]"
    const val HANDS_GONE = "[Your hands came off their phone.]"
    const val LOCK_SCREEN = "[They tried to call you up on the lock screen.]"
    const val HANDS_OFF = "[They called you up. Your hands are off, so you didn't see their screen.]"
    const val EARS_LATER = "[Your ears come back when they open you or call you up.]"
    const val CALLED_UP = "[They called you up.]"
    const val FROM_HOME = "[They called you up from the home screen.]"

    fun over(app: String) = "[They called you up over $app.]"
    fun overWithLook(app: String) = "[They called you up over $app and you got a look at what was on it.]"
    fun overNoLook(app: String) = "[They called you up over $app. You didn't get a look at it.]"

    val ALL_FIXED = listOf(ROLE_HELD, ROLE_GONE, HANDS_GONE, LOCK_SCREEN, HANDS_OFF, EARS_LATER, CALLED_UP, FROM_HOME)
}
