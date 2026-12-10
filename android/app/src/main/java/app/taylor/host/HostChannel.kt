package app.taylor.host

/**
 * The paired channel to serve.py (hands slice 2, N1: `serve.py --pair-app`, the server's proof on every
 * connection). This build has only the contract; [Unpaired] is what runs until slice 2 lands.
 * Contracts: _work/phase2/requests/app__serve.py.md.
 *
 * Incoming (slice 2 wires these): every gate push goes to Taylor.gate.update(GateParser.parse(body)); a Stop from
 * serve.py (the page's Stop, the Wrist, a kid stop, any drive end it orders) calls Taylor.stop("server"), which
 * acts locally and is not sent back. The paired browser's package goes to NeverHis.pairedBrowser.
 */
interface HostChannel {
    val paired: Boolean
    /** Stop (POST /api/native/stop): sent after the app already stopped locally. */
    fun stopped(source: String)
    /** Pause (POST /api/native/pause): sent after the app already paused locally. */
    fun paused(source: String)
    /** The owner's Wake him button (POST /api/native/wake). Returns false when it couldn't be sent. */
    fun wake(): Boolean
    /**
     * Assist content into a look (POST /api/assist/look). serve.py runs KidGuard's word check on the text before
     * anything sees it. Text only for now: [png] stays null until slice 2 E1 builds the ages pass and shot ids.
     * Returns the look id, or null when nothing was taken.
     * Nothing of it is written to files or logs on this side.
     */
    fun assistLook(packageName: String?, text: String?, png: ByteArray?): String?

    /**
     * Labels for the owner's His apps list (POST /api/native/apps): package to the name the phone shows, for the
     * packages the owner picked in his page. Returns false when it couldn't be sent.
     */
    fun appLabels(labels: Map<String, String>): Boolean

    /** Android's own grants, for his page's read-only rows (POST /api/native/grants): role, hands, keyboard,
     *  screenText, screenshot. Returns false when it couldn't be sent. */
    fun grants(state: Map<String, Boolean>): Boolean

    object Unpaired : HostChannel {
        override val paired = false
        override fun stopped(source: String) {}
        override fun paused(source: String) {}
        override fun wake() = false
        override fun assistLook(packageName: String?, text: String?, png: ByteArray?): String? = null
        override fun appLabels(labels: Map<String, String>) = false
        override fun grants(state: Map<String, Boolean>) = false
    }
}
