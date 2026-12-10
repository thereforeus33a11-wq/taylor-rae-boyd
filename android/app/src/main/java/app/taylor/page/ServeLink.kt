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

    /** Is his serve.py there? Only a correct proof for a fresh challenge counts as up. */
    fun probe(): Probe {
        val c = LinkProof.nonce()
        val body = http("GET", "/api/native/prove?c=$c", null) ?: return Probe.DOWN
        val k = store.key ?: return Probe.UNPROVEN
        val got = runCatching { JSONObject(body).optString("proof", "") }.getOrDefault("")
        return if (LinkProof.same(got, LinkProof.proof(k, c))) Probe.PROVEN else Probe.UNPROVEN
    }

    /** STALE is internal: a start serve.py no longer holds; pair() retries it once and never returns it. */
    enum class PairResult { OK, BAD_WORDS, NO_SERVER, SERVER_NOT_PROVEN, REFUSED, STALE }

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

    private fun pairOnce(p: ByteArray): PairResult {
        val a = LinkProof.nonce()
        val start = http("POST", "/api/native/pair/start", JSONObject().put("a", a).toString()) ?: return PairResult.NO_SERVER
        val sj = runCatching { JSONObject(start) }.getOrNull() ?: return PairResult.SERVER_NOT_PROVEN
        val s = sj.optString("s", "")
        if (s.length != 64 || !LinkProof.same(sj.optString("serverTag", ""), LinkProof.serverTag(p, a, s)))
            return PairResult.SERVER_NOT_PROVEN   // not his serve.py, or wrong words: the app's tag is never sent
        val done = http("POST", "/api/native/pair/finish",
            JSONObject().put("a", a).put("s", s).put("appTag", LinkProof.appTag(p, a, s)).toString())
            ?: return PairResult.NO_SERVER
        val dj = runCatching { JSONObject(done) }.getOrNull() ?: return PairResult.REFUSED
        if (!dj.optBoolean("ok", false))
            return if (dj.optString("why") in setOf("unknown", "expired")) PairResult.STALE else PairResult.REFUSED
        store.key = LinkProof.linkKey(p, a, s)
        return PairResult.OK
    }

    companion object {
        const val BASE = "http://127.0.0.1:8765"

        fun prefsStore(ctx: Context) = object : KeyStore {
            private val prefs = ctx.getSharedPreferences("link", Context.MODE_PRIVATE)
            override var key: ByteArray?
                get() = prefs.getString("k", null)?.hexToBytes()
                set(v) = prefs.edit(commit = true) { if (v == null) remove("k") else putString("k", v.toHex()) }
        }

        fun request(method: String, path: String, body: String?): String? = runCatching {
            val c = URL(BASE + path).openConnection() as HttpURLConnection
            c.requestMethod = method
            c.connectTimeout = 2000; c.readTimeout = 3000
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
