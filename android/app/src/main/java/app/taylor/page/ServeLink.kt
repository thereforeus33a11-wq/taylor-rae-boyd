package app.taylor.page

import android.content.Context
import androidx.core.content.edit
import app.taylor.page.LinkProof.hexToBytes
import app.taylor.page.LinkProof.toHex
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

/** What the probe found on 127.0.0.1:8765. */
enum class Probe { DOWN, UNPROVEN, PROVEN }

/**
 * The app's link to serve.py (review FIX3 N1): pairing with the six words, and the proof before every load.
 * [http] does one request: (method, path, body or null) → the answer's body, or null when nothing answered.
 */
class ServeLink(
    private val store: KeyStore,
    private val http: (String, String, String?) -> String? = ::request,
) {
    interface KeyStore { var key: ByteArray? }

    val paired get() = store.key != null

    /**
     * The keep-alive link's query (request 8, FIX7 2): a fresh c and m = HMAC(K, "app|alive|c"), so serve.py holds
     * links only for the app that has K. Null when not paired.
     */
    fun aliveQuery(c: String = LinkProof.timedNonce()): String? {
        val k = store.key ?: return null
        return "c=$c&m=${LinkProof.mac(k, "app|alive|$c")}"
    }

    /**
     * The header the app's proven load carries (request 8, FIX7 3'): with it serve.py gives the page its session
     * cookie, and the page's requests use the owner's reserved slots. Null when not paired.
     */
    fun pageHeader(c: String = LinkProof.timedNonce()): String? {
        val k = store.key ?: return null
        return "c=$c&m=${LinkProof.mac(k, "app|page|$c")}"
    }

    /**
     * Is his serve.py there? Only a correct proof for a fresh challenge counts as up. The challenge is timed and
     * carries m = HMAC(K, "app|prove|c"), so only the paired app's probe takes serve.py's reserved slots and prove is
     * no free oracle (request 8, FIX9 S1). Unpaired, a bare probe still shows whether anything answers.
     */
    fun probe(): Probe {
        val k0 = store.key
        val c = if (k0 != null) LinkProof.timedNonce() else LinkProof.nonce()
        val q = if (k0 != null) "c=$c&m=${LinkProof.mac(k0, "app|prove|$c")}" else "c=$c"
        val body = http("GET", "/api/native/prove?$q", null) ?: return Probe.DOWN
        val k = k0 ?: return Probe.UNPROVEN
        val got = runCatching { JSONObject(body).optString("proof", "") }.getOrDefault("")
        return if (LinkProof.same(got, LinkProof.proof(k, c))) Probe.PROVEN else Probe.UNPROVEN
    }

    /**
     * BUSY: something answered but not with a pairing answer (429, 5xx, no serverTag): try again.
     * STALE is internal: a start that expired or was already used; pair() retries it once and never returns it.
     */
    enum class PairResult { OK, BAD_WORDS, NO_SERVER, BUSY, SERVER_NOT_PROVEN, REFUSED, STALE }

    /**
     * Pairs with the words from `python serve.py --pair-app`. Blocking: call off the main thread.
     * Each (a, s) takes exactly one finish (request 8, FIX5 F5). If serve.py says the start was unknown or expired
     * (evicted by other starts, or slow), the app starts again once by itself before giving up.
     */
    fun pair(words: String): PairResult {
        if (!LinkProof.wordsOk(words)) return PairResult.BAD_WORDS
        val p = LinkProof.pairKey(words)
        val first = pairOnce(p)
        return if (first == PairResult.STALE) pairOnce(p).let { if (it == PairResult.STALE) PairResult.REFUSED else it } else first
    }

    /**
     * One start → finish (request 8, stateless start, FIX6 R2). The start answer carries s, its expiry and serve.py's
     * own MAC t over them; the finish hands all three back with the app's tag.
     * - Nothing answered: NO_SERVER. An answer that isn't a pairing answer at all (429, 5xx, no serverTag): BUSY.
     * - A serverTag that doesn't check out: SERVER_NOT_PROVEN, and the app's tag is never sent.
     */
    private fun pairOnce(p: ByteArray): PairResult {
        val a = LinkProof.nonce()
        val start = http("POST", "/api/native/pair/start", JSONObject().put("a", a).toString()) ?: return PairResult.NO_SERVER
        val sj = runCatching { JSONObject(start) }.getOrNull() ?: return PairResult.BUSY
        // no live code (never made, or past its 30 minutes): refused, not busy; the owner runs --pair-app again
        if (sj.optString("why") == NO_CODE) return PairResult.REFUSED
        val s = sj.optString("s", "")
        val tag = sj.optString("serverTag", "")
        val exp = sj.opt("exp")
        val t = sj.optString("t", "")
        // busy: no well-formed s and serverTag at all; a well-formed pair whose tag doesn't verify is a mismatch (wrong or
        // old words, or not his serve.py) and is never shown as busy, so a squatter can't hide behind a retry
        if (!HEX64.matches(s) || tag.isEmpty()) return PairResult.BUSY
        if (!LinkProof.same(tag, LinkProof.serverTag(p, a, s)))
            return PairResult.SERVER_NOT_PROVEN   // the app's tag is never sent
        if (exp !is Number || t.isEmpty()) return PairResult.BUSY
        val done = http("POST", "/api/native/pair/finish", JSONObject().put("a", a).put("s", s).put("exp", exp)
            .put("t", t).put("appTag", LinkProof.appTag(p, a, s)).toString()) ?: return PairResult.NO_SERVER
        val dj = runCatching { JSONObject(done) }.getOrNull() ?: return PairResult.BUSY
        if (!dj.has("ok")) return PairResult.BUSY
        if (!dj.optBoolean("ok", false))
            return if (dj.optString("why") in STALE_WHY) PairResult.STALE else PairResult.REFUSED
        store.key = LinkProof.linkKey(p, a, s)
        return PairResult.OK
    }

    companion object {
        val STALE_WHY = setOf("unknown", "expired", "used")
        const val NO_CODE = "no code"
        private val HEX64 = Regex("[0-9a-f]{64}")
        const val BASE = "http://127.0.0.1:8765"
        const val CONNECT_MS = 4000
        const val READ_MS = 3000

        fun prefsStore(ctx: Context) = object : KeyStore {
            private val prefs = ctx.getSharedPreferences("link", Context.MODE_PRIVATE)
            override var key: ByteArray?
                get() = prefs.getString("k", null)?.hexToBytes()
                set(v) = prefs.edit(commit = true) { if (v == null) remove("k") else putString("k", v.toHex()) }
        }

        fun request(method: String, path: String, body: String?): String? = runCatching {
            val c = URL(BASE + path).openConnection() as HttpURLConnection
            c.requestMethod = method
            // a prove's c is minted before connect; serve.py gives prove 15 s (P2-SECRET amendment). 4 s rides out a full
            // accept backlog's SYN retransmits (about 1 s, then 3 s); a refused connect (serve.py down) is still instant
            // on loopback. Worst case at serve.py: 4 s connect + the front reader's 2 s + 3 s read < 15 s
            c.connectTimeout = CONNECT_MS; c.readTimeout = READ_MS
            try {
                if (body != null) {
                    c.doOutput = true
                    c.setRequestProperty("Content-Type", "application/json")
                    c.outputStream.use { it.write(body.toByteArray()) }
                }
                val code = c.responseCode
                val stream = if (code in 200..299) c.inputStream else c.errorStream
                stream?.bufferedReader()?.use { it.readText() } ?: ""
            } finally { c.disconnect() }
        }.getOrNull()
    }
}
