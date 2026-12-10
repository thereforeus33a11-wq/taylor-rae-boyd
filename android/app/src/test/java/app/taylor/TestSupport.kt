package app.taylor

import android.content.Context
import android.webkit.WebView
import app.taylor.page.PageHost
import app.taylor.page.Probe

/** A keep-alive link that never breaks (tests that need it to break pass their own). */
val NO_KEEPALIVE: (() -> Unit) -> AutoCloseable = { AutoCloseable {} }

/** Taylor's page built against a fake serve.py that always proves itself. */
fun provenPageFactory(): (Context) -> PageHost = { c -> PageHost(c, make = { WebView(it) }, probe = { it(Probe.PROVEN) }, keepAlive = NO_KEEPALIVE) }

/**
 * A model of serve.py's half of request 8 (app__serve.py.md 8, FIX6), followed step by step, so the app's pairing
 * runs against the rules as written. serve.py's own tests must cover the same rules for real.
 */
class Request8Serve(private var clock: Long = 1_000_000L) {
    /** What --pair-app left on disk: file name → content. */
    val disk = mutableMapOf<String, String>()
    private val serverSecret = ByteArray(32).also { java.security.SecureRandom().nextBytes(it) }
    /** (a|s) → exp. */
    val used = LinkedHashMap<String, Long>()
    var key: ByteArray? = null
    var writeWords = false        // a mutation hook: store the words instead of P

    fun now() = clock / 1000
    fun advance(ms: Long) { clock += ms }

    fun pairApp(words: String) {
        val p = app.taylor.page.LinkProof.pairKey(words)
        disk["app_pair_code.json"] = org.json.JSONObject()
            .put("p", if (writeWords) words else p.joinToString("") { "%02x".format(it) })
            .put("until", now() + 30 * 60).toString()
    }

    private fun p(): ByteArray? {
        val f = disk["app_pair_code.json"] ?: return null
        val j = org.json.JSONObject(f)
        if (now() > j.getLong("until")) { disk.remove("app_pair_code.json"); return null }
        return j.getString("p").chunked(2).map { it.toInt(16).toByte() }.toByteArray()
    }

    private fun startMac(a: String, s: String, exp: Long) = app.taylor.page.LinkProof.mac(serverSecret, "start|$a|$s|$exp")

    var checkTagBeforeT = false   // a mutation hook
    var consumeOnlyOnSuccess = false   // a mutation hook
    var skipBootUnlink = false    // a mutation hook
    var aliveWithoutM = false     // a mutation hook
    var noSeenCap = false         // a mutation hook
    val aliveSeenSize get() = aliveSeen.size

    /** serve.py boots: a stale app_pair_code.json is unlinked (FIX7 1). */
    fun boot() {
        if (skipBootUnlink) return
        val f = disk["app_pair_code.json"] ?: return
        if (now() > org.json.JSONObject(f).getLong("until")) disk.remove("app_pair_code.json")
    }

    /** The until timer / housekeeping tick (FIX7 1): runs whether or not anyone calls start or finish. */
    fun tick() = boot()

    /** Authenticated alive links: c → time seen (replay window 60 s), and the open links, oldest first. */
    private val aliveSeen = LinkedHashMap<String, Long>()
    val aliveOpen = ArrayDeque<String>()
    val aliveClosed = mutableListOf<String>()

    /** GET /api/native/alive?c&m: 200 and held open, or 403 and closed at once (FIX7 2). */
    fun alive(c: String?, m: String?): Int {
        val k = key ?: return 403
        if (c == null || !HEX.matches(c)) return 403
        if (!aliveWithoutM && (m == null || !app.taylor.page.LinkProof.same(m, app.taylor.page.LinkProof.mac(k, "app|alive|$c")))) return 403
        aliveSeen.entries.removeIf { now() - it.value > 60 }
        if (aliveSeen.containsKey(c)) return 403
        aliveSeen[c] = now()
        if (!noSeenCap) while (aliveSeen.size > SEEN_CAP) aliveSeen.remove(aliveSeen.keys.first())
        if (aliveOpen.size >= 4) aliveClosed += aliveOpen.removeFirst()
        aliveOpen.addLast(c)
        return 200
    }

    companion object { val HEX = Regex("[0-9a-f]{64}"); const val SEEN_CAP = 10_000 }

    fun http(m: String, path: String, body: String?): String? {
        val j = body?.let { runCatching { org.json.JSONObject(it) }.getOrNull() } ?: org.json.JSONObject()
        return when (path) {
            "/api/native/pair/start" -> {
                val p = p() ?: return """{"ok":false,"why":"no code"}"""
                val a = (j.opt("a") as? String)?.takeIf { HEX.matches(it) } ?: return """{"ok":false,"why":"unknown"}"""
                val s = app.taylor.page.LinkProof.nonce(); val exp = now() + 60
                org.json.JSONObject().put("s", s).put("exp", exp).put("t", startMac(a, s, exp))
                    .put("serverTag", app.taylor.page.LinkProof.serverTag(p, a, s)).toString()
            }
            "/api/native/pair/finish" -> {
                val p = p() ?: return """{"ok":false,"why":"expired"}"""
                // malformed bodies: unknown, no exception (FIX7 5e)
                val a = j.opt("a") as? String; val s = j.opt("s") as? String; val t = j.opt("t") as? String
                val tag = j.opt("appTag") as? String; val expRaw = j.opt("exp")
                if (listOf(a, s, t, tag).any { it == null || !HEX.matches(it) } || expRaw !is Int && expRaw !is Long)
                    return """{"ok":false,"why":"unknown"}"""
                a!!; s!!; t!!; tag!!
                val exp = (expRaw as Number).toLong()
                val tagOk = app.taylor.page.LinkProof.same(tag, app.taylor.page.LinkProof.appTag(p, a, s))
                if (checkTagBeforeT && tagOk) return finishOk(p, a, s)
                if (now() > exp) return """{"ok":false,"why":"expired"}"""
                if (!app.taylor.page.LinkProof.same(t, startMac(a, s, exp))) return """{"ok":false,"why":"unknown"}"""
                used.entries.removeIf { it.value < now() }
                if (used.containsKey("$a|$s")) return """{"ok":false,"why":"used"}"""
                if (!consumeOnlyOnSuccess || tagOk) { used["$a|$s"] = exp; while (used.size > 10_000) used.remove(used.keys.first()) }
                if (!tagOk) return """{"ok":false,"why":"wrong"}"""
                finishOk(p, a, s)
            }
            else -> ""
        }
    }

    private fun finishOk(p: ByteArray, a: String, s: String): String {
        key = app.taylor.page.LinkProof.linkKey(p, a, s)
        disk.remove("app_pair_code.json")     // P erased: the code is used up
        return """{"ok":true}"""
    }
}

/**
 * A model of request 8's slow-client rules (FIX7 3'): a total deadline per request, an idle timeout, a pool for
 * unproven traffic, and reserved slots it can never use (prove, authenticated alive, page-token requests).
 * serve.py's own tests must cover the same rules against its real server.
 */
class Request8Gate(private val key: ByteArray?, private val runnerToken: String? = null) {
    var capCountsReserved = false   // a mutation hook
    var idleOnly = false            // a mutation hook
    var runnerNotReserved = false   // a mutation hook
    var noSeenCap = false           // a mutation hook
    var clock = 0L
    val pool = 48
    val reserved = 16
    val deadlineMs = 10_000L
    val idleMs = 5_000L

    class Conn(val id: Int, val owner: Boolean, val acceptedAt: Long) { var lastByte = acceptedAt; var open = true }
    val conns = mutableListOf<Conn>()
    private var next = 0
    /** c → when seen (60 s window, capped, oldest out first). */
    private val pageSeen = LinkedHashMap<String, Long>()
    val pageSeenSize get() = pageSeen.size
    /** The taylor_app cookies: memory only, gone at a restart. */
    private val cookies = mutableListOf<String>()
    /** The owner's paired-Chrome pairing cookies (owner_ok). */
    val pairedCookies = mutableListOf<String>()

    /** Constant-time membership: every stored value is compared in full, with LinkProof.same. */
    private fun hasIn(list: List<String>, v: String?): Boolean {
        if (v == null) return false
        var hit = false
        for (x in list) if (app.taylor.page.LinkProof.same(x, v)) hit = true
        return hit
    }

    /** serve.py restarts: the taylor_app cookies are gone (memory only). */
    fun restart() { cookies.clear() }

    /** The app's proven load: a valid X-Taylor-Link gets a session cookie; anything else (or a replay) none. */
    fun pageLoad(header: String?): String? {
        val k = key ?: return null
        val q = header?.split("&")?.associate { it.substringBefore("=") to it.substringAfter("=") } ?: return null
        val c = q["c"] ?: return null; val m = q["m"] ?: return null
        if (!Request8Serve.HEX.matches(c) || !app.taylor.page.LinkProof.same(m, app.taylor.page.LinkProof.mac(k, "app|page|$c"))) return null
        pageSeen.entries.removeIf { clock - it.value > 60_000 }
        if (pageSeen.containsKey(c)) return null
        pageSeen[c] = clock
        if (!noSeenCap) while (pageSeen.size > Request8Serve.SEEN_CAP) pageSeen.remove(pageSeen.keys.first())
        return app.taylor.page.LinkProof.nonce().also { cookies += it }
    }

    /**
     * A connection arrives: [kind] is "prove", "alive" (authenticated), "page" with a taylor_app [cookie], "paired"
     * with an owner_ok [cookie], "runner" with its token in [cookie], or anything else.
     */
    fun accept(kind: String, now: Long, cookie: String? = null): Int {
        val owner = kind == "prove" || kind == "alive" ||
            (kind == "page" && hasIn(cookies, cookie)) ||
            (kind == "paired" && hasIn(pairedCookies, cookie)) ||
            (kind == "runner" && !runnerNotReserved && runnerToken != null && hasIn(listOf(runnerToken), cookie))
        val live = conns.filter { it.open }
        if (capCountsReserved && live.size >= pool) return 503   // the mutation: one cap for everyone
        if (owner) {
            if (live.count { it.owner } >= reserved) return 503
        } else {
            if (live.count { !it.owner } >= pool) return 503
        }
        conns += Conn(next++, owner, now)
        return 200
    }

    fun trickle(c: Conn, now: Long) { c.lastByte = now }

    /** Cuts what has run out of time: the total deadline, or the idle timeout. */
    fun sweep(now: Long) {
        for (c in conns) if (c.open && ((!idleOnly && now - c.acceptedAt >= deadlineMs) || now - c.lastByte >= idleMs)) c.open = false
    }
}
