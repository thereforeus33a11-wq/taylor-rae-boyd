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
 * Request 8's challenge-time rules (FIX9 S3, FIX10 S-2, N-1), shared by the models. A c is "<unix seconds>.<32 hex>".
 * - The future side: at most +5 s (the same phone clock).
 * - The past side: 60 s for alive; 15 s for prove (its connect can be delayed under a flood); 5 s for X-Taylor-Link,
 *   which the app sends within milliseconds.
 * - Each c is remembered until timeOf(c) + 60 s, the end of its widest acceptance window, not 60 s from first sight.
 */
object Request8Time {
    const val FUTURE = 5L
    const val ALIVE_PAST = 60L
    const val LINK_PAST = 5L
    /** prove's own past window (P2-SECRET amendment): a flood can delay a prove's connect by SYN retransmits, and
     *  replaying a prove gains nothing (it proves only the app's own c). */
    const val PROVE_PAST = 15L
    var linkWindow60 = false        // a mutation hook
    var proveWindow5 = false        // a mutation hook
    var seenFromFirstSight = false  // a mutation hook

    fun ok(c: String?, nowSec: Long, past: Long): Boolean {
        val t = app.taylor.page.LinkProof.timeOf(c) ?: return false
        return t - nowSec <= FUTURE && nowSec - t <= past
    }
    fun linkPast() = if (linkWindow60) ALIVE_PAST else LINK_PAST
    fun provePast() = if (proveWindow5) LINK_PAST else PROVE_PAST
    /** Until when a seen c must be remembered. */
    fun expiry(c: String, nowSec: Long): Long =
        if (seenFromFirstSight) nowSec + 60 else (app.taylor.page.LinkProof.timeOf(c) ?: nowSec) + 60
}

/**
 * A model of serve.py's half of request 8 (app__serve.py.md 8, FIX6), followed step by step, so the app's pairing
 * runs against the rules as written. serve.py's own tests must cover the same rules for real.
 */
class Request8Serve(private var clock: Long = System.currentTimeMillis()) {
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
        logRequest("/api/native/alive?c=$c&m=$m")
        val k = key ?: return 403
        if (!Request8Time.ok(c, now(), Request8Time.ALIVE_PAST)) return 403
        c!!
        if (!aliveWithoutM && (m == null || !app.taylor.page.LinkProof.same(m, app.taylor.page.LinkProof.mac(k, "app|alive|$c")))) return 403
        aliveSeen.entries.removeIf { it.value < now() }
        if (aliveSeen.containsKey(c)) return 403
        aliveSeen[c] = Request8Time.expiry(c, now())
        if (!noSeenCap) while (aliveSeen.size > SEEN_CAP) aliveSeen.remove(aliveSeen.keys.first())
        if (aliveOpen.size >= 4) aliveClosed += aliveOpen.removeFirst()
        aliveOpen.addLast(c)
        return 200
    }

    fun advanceTo(ms: Long) { clock = ms }

    /** GET /api/native/prove?c&m: the proof, for an authenticated, timely, unseen c; anything else null. */
    private val proveSeen = LinkedHashMap<String, Long>()
    fun prove(c: String?, m: String?): String? {
        logRequest("/api/native/prove?c=$c&m=$m")
        val k = key ?: return null
        if (!Request8Time.ok(c, now(), Request8Time.provePast()) || m == null || !app.taylor.page.LinkProof.same(m, app.taylor.page.LinkProof.mac(k, "app|prove|$c"))) return null
        c!!
        proveSeen.entries.removeIf { it.value < now() }
        if (proveSeen.containsKey(c)) return null
        proveSeen[c] = Request8Time.expiry(c, now())
        while (proveSeen.size > SEEN_CAP) proveSeen.remove(proveSeen.keys.first())
        return app.taylor.page.LinkProof.proof(k, c)
    }

    /** What serve.py logs: query strings stripped on every /api/native/ route; no header or cookie values (FIX9 S3). */
    val log = mutableListOf<String>()
    var logQueries = false   // a mutation hook
    fun logRequest(pathAndQuery: String) {
        log += if (!logQueries && pathAndQuery.startsWith("/api/native/")) pathAndQuery.substringBefore('?') else pathAndQuery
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
    var clock = System.currentTimeMillis()
    var bareProveOwner = false      // a mutation hook
    var deadlineAfterComplete = false   // a mutation hook
    val pool = 48
    /**
     * Per owner (FIX9 nit): max(16, fan-out + 4). Fan-out: his app's web view (Chromium allows 6 connections per
     * host over HTTP/1.1) + the alive link + a prove = 8; his paired Chrome page, 6 more; the runner, 2: 16, so 20.
     */
    val reserved = 20
    val deadlineMs = 10_000L
    val idleMs = 5_000L

    /** [streaming]: alive or SSE once its request is in. [complete]: the whole request has arrived. */
    class Conn(val id: Int, val owner: Boolean, val acceptedAt: Long, val streaming: Boolean) {
        var lastByte = acceptedAt; var lastWrite = acceptedAt; var open = true; var complete = false
    }
    val conns = mutableListOf<Conn>()
    private var next = 0
    /** c → when seen (60 s window, capped, oldest out first). */
    private val pageSeen = LinkedHashMap<String, Long>()
    val pageSeenSize get() = pageSeen.size
    /** The taylor_app cookie: only the latest proven load's (FIX9 A), memory only, gone at a restart. */
    private val cookies = mutableListOf<String>()
    var keepEveryCookie = false     // a mutation hook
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
        if (!Request8Time.ok(c, clock / 1000, Request8Time.linkPast())) return null
        if (!app.taylor.page.LinkProof.same(m, app.taylor.page.LinkProof.mac(k, "app|page|$c"))) return null
        pageSeen.entries.removeIf { it.value < clock / 1000 }
        if (pageSeen.containsKey(c)) return null
        pageSeen[c] = Request8Time.expiry(c, clock / 1000)
        if (!noSeenCap) while (pageSeen.size > Request8Serve.SEEN_CAP) pageSeen.remove(pageSeen.keys.first())
        return app.taylor.page.LinkProof.nonce().also { if (!keepEveryCookie) cookies.clear(); cookies += it }
    }

    /**
     * A classified connection arrives: [kind] is "prove-auth" (prove with a valid m), "prove" (bare), "alive"
     * (authenticated), "sse", "page" with a taylor_app [cookie], "paired" with an owner_ok [cookie], "runner" with
     * its token in [cookie], or anything else.
     */
    fun accept(kind: String, now: Long, cookie: String? = null): Int {
        val owner = kind == "prove-auth" || (kind == "prove" && bareProveOwner) || kind == "alive" ||
            (kind == "sse" && hasIn(cookies, cookie)) ||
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
        conns += Conn(next++, owner, now, kind == "alive" || kind == "sse")
        return 200
    }

    fun trickle(c: Conn, now: Long) { c.lastByte = now }
    /** The whole request (line, headers, body) has arrived: the 10 s deadline no longer applies (FIX9 M1). */
    fun complete(c: Conn, now: Long) { c.complete = true; c.lastByte = now; c.lastWrite = now }
    /** serve.py wrote to it (alive's heartbeat, an SSE event). */
    fun write(c: Conn, now: Long) { c.lastWrite = now }

    /**
     * Cuts what has run out of time (FIX9 M1): while the request is still arriving, the 10 s total deadline and the
     * read idle timeout; once it is in, a streaming connection only by the idle rule on writes, and a handler doing
     * its work (a long brain call) never.
     */
    fun sweep(now: Long) {
        for (c in conns) {
            if (!c.open) continue
            val receiving = !c.complete
            val deadline = !idleOnly && (receiving || deadlineAfterComplete) && now - c.acceptedAt >= deadlineMs
            val idle = if (receiving) now - c.lastByte >= idleMs else c.streaming && now - c.lastWrite >= idleMs
            if (deadline || idle) c.open = false
        }
    }
}

/**
 * serve.py's front reader (FIX9 S2, FIX10 S-1): it reads every new connection without holding a handler slot.
 * - A connection whose first segment holds its whole request line and headers is classified at once, before any cap.
 * - A waiting connection that has sent more than 8 KB without finishing its header block is closed at once.
 * - At the cap of about 256 it evicts one waiting connection chosen at random among those older than 200 ms; never
 *   a younger one, never the arriving one. If none is old enough, the arriving unclassified connection gets 503.
 * - A 2 s header deadline. [rng] is injectable for tests; serve.py seeds it from SecureRandom.
 */
class Request8Front(private val gate: Request8Gate, private val rng: java.util.Random = java.util.Random()) {
    var evictByRate = false   // a mutation hook: the old fewest-bytes-per-second rule
    var noHeaderCap = false   // a mutation hook
    var evictNewest = false   // a mutation hook (FIX9 B)
    val cap = 256
    val headerMs = 2_000L
    val headerCap = 8 * 1024
    val minAgeMs = 200L
    class P(val id: Int, val at: Long) { var open = true; var bytes = 0 }
    val pending = mutableListOf<P>()
    private var next = 0

    /**
     * A socket arrives with its first segment: [complete] if that segment holds the whole request line and headers
     * (then [kind] and [cookie] classify it), else [bytes] header bytes so far. Returns the gate's answer for a
     * classified one, 0 for one left waiting, 503 for one refused at the cap, -1 for one closed.
     */
    fun arrive(now: Long, complete: Boolean, bytes: Int = 0, kind: String = "unauth", cookie: String? = null): Pair<Int, P?> {
        sweep(now)
        if (complete) return gate.accept(kind, now, cookie) to null
        val p = P(next++, now).also { it.bytes = bytes }
        if (!noHeaderCap && p.bytes > headerCap) { p.open = false; return -1 to p }
        if (pending.size >= cap) {
            if (evictNewest) { p.open = false; return -1 to p }
            if (!evict(now)) { p.open = false; return 503 to p }
        }
        pending += p
        return 0 to p
    }

    /** More header bytes for a waiting connection; past 8 KB without the end of its headers it is closed. */
    fun more(p: P, bytes: Int) {
        if (!p.open) return
        p.bytes += bytes
        if (!noHeaderCap && p.bytes > headerCap) { p.open = false; pending.remove(p) }
    }

    private fun evict(now: Long): Boolean {
        if (evictByRate) {
            fun rate(x: P) = x.bytes.toDouble() / maxOf(1L, now - x.at)
            val lowest = pending.minOf { rate(it) }
            val slow = pending.filter { rate(it) == lowest }
            val v = slow[rng.nextInt(slow.size)]
            pending.remove(v); v.open = false
            return true
        }
        val old = pending.filter { now - it.at >= minAgeMs }
        if (old.isEmpty()) return false
        val v = old[rng.nextInt(old.size)]
        pending.remove(v); v.open = false
        return true
    }

    /** Its headers are in: classified and handed to the gate. */
    fun classified(p: P, kind: String, now: Long, cookie: String? = null): Int {
        if (!p.open || !pending.remove(p)) return 0
        return gate.accept(kind, now, cookie)
    }

    fun sweep(now: Long) {
        val late = pending.filter { now - it.at >= headerMs }
        for (x in late) { x.open = false; pending.remove(x) }
    }
}
