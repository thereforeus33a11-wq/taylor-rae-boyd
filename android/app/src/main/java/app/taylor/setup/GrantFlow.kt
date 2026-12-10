package app.taylor.setup

/** The owner's setup steps, in the order of PHASE2_ASSISTANT 7 (decision 10: his hands before the long press). */
enum class Grant(val title: String, val how: String) {
    NOTIFICATIONS("Notifications", "Allow notifications, so his Stop button shows with his notification. " +
        "Add the Stop Taylor tile too (next step): it stays even if the notification is hidden."),
    TILE("Stop Taylor tile", "Adds Stop Taylor to your quick settings. Below Android 13: pull down quick settings, " +
        "tap the pencil, drag Stop Taylor in, then tap I added it."),
    BATTERY("Battery: Unrestricted", "Lets his service keep running and start again after a restart."),
    PAIR("Pair this app", "In Termux run: python serve.py --pair-app, then type its six words here. Until then his " +
        "page can't prove it's really his serve.py, so it gets no mic, camera or facts."),
    PAGE_PAIR("Pair his page", "Open His page, then in his page: Settings, Pair this page, and type the words " +
        "from python serve.py --pair in Termux. Until then his secrets' words aren't with him on this screen " +
        "(he still knows he holds them). Then tap I paired it."),
    HANDS("Set up his hands", "Accessibility, Downloaded apps (or Installed apps), Taylor's hands, on, Allow. " +
        "If the switch is greyed out: tap it once, then Restricted settings below, Allow restricted settings, " +
        "confirm, and come back."),
    ROLE("Digital assistant app", "Pick Taylor (on Samsung: Device assistance app, Taylor). On that page, " +
        "Use text from screen and Use screenshot decide whether he sees the screen you call him over."),
    OVERLAY("Display over other apps", "Lets his marker and face bubble sit over your apps."),
    MIC("Microphone", "For his Ears. His page's Ears switch still decides."),
    CAMERA("Camera", "For his Eyes. His page's Eyes switch still decides."),
    KEYBOARD("His keyboard", "Settings, Keyboard (or Languages and input): enable Taylor's keyboard. Keep yours " +
        "as your own; he switches his in only while he drives."),
}

object GrantFlow {
    val ORDER: List<Grant> = Grant.entries.toList()

    /** The first step not done, or null when all are. */
    fun next(done: Set<Grant>): Grant? = ORDER.firstOrNull { it !in done }

    /** Pairing (the app, then his page in it) needs serve.py's request 8; the steps after it don't wait for it. */
    fun nextSkippingPair(done: Set<Grant>): Grant? = ORDER.firstOrNull { it !in done && it != Grant.PAIR && it != Grant.PAGE_PAIR }
}
