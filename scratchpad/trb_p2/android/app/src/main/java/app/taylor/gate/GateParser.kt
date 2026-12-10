package app.taylor.gate

import org.json.JSONObject

/** Reads GET /api/native/gate (version 1). The same rules as serve.py: a switch is on only on the exact 'on',
 *  a Safety item is off only on an exact false, a tick is on only on an exact true. */
object GateParser {
    const val VERSION = 1

    fun parse(text: String?): GateInputs {
        if (text.isNullOrBlank()) return GateInputs.SAFE
        val o = try { JSONObject(text) } catch (_: Exception) { return GateInputs.SAFE }
        if (o.optInt("v", -1) != VERSION) return GateInputs.SAFE
        val sw = o.optJSONObject("switches") ?: JSONObject()
        val hands = o.optJSONObject("hands") ?: JSONObject()
        val safety = o.optJSONObject("safety") ?: JSONObject()
        val appsObj = hands.optJSONObject("apps")
        val apps = mutableMapOf<String, AppTick>()
        if (appsObj != null) for (k in appsObj.keys()) {
            val t = AppTick.parse(appsObj.opt(k))
            if (k.isNotBlank() && t != AppTick.NOT) apps[k] = t
        }
        val pa = hands.optJSONObject("phoneAllowed")
        val kid = o.optJSONObject("kid")
        val kidUntil = if (kid != null && kid.opt("until") is Number) kid.getLong("until") else null
        return GateInputs(
            hands = sw.opt("hands") == "on",
            realScreen = sw.opt("realScreen") == "on",
            paused = sw.opt("mind") == "paused",
            ears = sw.opt("ears") == "on",
            eyes = sw.opt("eyes") == "on",
            apps = apps,
            sight = (hands.opt("sight") as? String) ?: "words",
            phoneShow = pa != null && pa.opt("show") == true,
            appAllowlist = safety.opt("apps") != false,
            settingsLook = safety.opt("settingsLook") != false,
            quiet = o.opt("quiet") == true,
            kidUntil = kidUntil,
            updatedAt = if (o.opt("updatedAt") is Number) o.getLong("updatedAt") else 0L,
        )
    }
}
