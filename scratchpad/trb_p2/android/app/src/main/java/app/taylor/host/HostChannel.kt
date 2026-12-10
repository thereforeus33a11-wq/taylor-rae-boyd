package app.taylor.host

/**
 * The paired channel to serve.py (hands slice 2, N1: `serve.py --pair-app`, the server's proof on every
 * connection). This build has only the contract; [Unpaired] is what runs until slice 2 lands.
 * Contracts: _work/phase2/requests/app__serve.py.md.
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
     * Assist content into a look (POST /api/assist/look). serve.py runs KidGuard's word check on the text and the
     * ages pass on the picture before anything sees them. Returns the look id, or null when nothing was taken.
     * Nothing of it is written to files or logs on this side.
     */
    fun assistLook(packageName: String?, text: String?, png: ByteArray?): String?

    object Unpaired : HostChannel {
        override val paired = false
        override fun stopped(source: String) {}
        override fun paused(source: String) {}
        override fun wake() = false
        override fun assistLook(packageName: String?, text: String?, png: ByteArray?): String? = null
    }
}
