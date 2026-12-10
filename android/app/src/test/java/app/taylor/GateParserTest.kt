package app.taylor

import app.taylor.gate.AppTick
import app.taylor.gate.GateInputs
import app.taylor.gate.GateParser
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

@RunWith(RobolectricTestRunner::class)
class GateParserTest {
    private val full = """{"v":1,"switches":{"hands":"on","realScreen":"on","mind":"awake","ears":"on","eyes":"on"},
        "hands":{"apps":{"com.android.chrome":"look","com.example.mail":"his","x.y":"weird"},"sight":"pictures",
        "phoneAllowed":{"show":true}},"safety":{"apps":false,"settingsLook":true},"quiet":false,
        "kid":{"until":5000},"updatedAt":42}"""

    @Test fun readsEveryField() {
        val g = GateParser.parse(full)
        assertTrue(g.hands); assertTrue(g.realScreen); assertFalse(g.paused); assertTrue(g.ears); assertTrue(g.eyes)
        assertEquals(AppTick.LOOK, g.tick("com.android.chrome"))
        assertEquals(AppTick.HIS, g.tick("com.example.mail"))
        assertEquals(AppTick.NOT, g.tick("x.y"))
        assertEquals("pictures", g.sight)
        assertTrue(g.phoneShow); assertFalse(g.appAllowlist); assertTrue(g.settingsLook)
        assertEquals(5000L, g.kidUntil); assertEquals(42L, g.updatedAt)
    }

    @Test fun nothingOrJunkOrOtherVersionIsSafe() {
        for (t in listOf(null, "", "{", "[]", """{"v":2,"switches":{"hands":"on"}}""", """{"switches":{"hands":"on"}}"""))
            assertEquals(t.toString(), GateInputs.SAFE, GateParser.parse(t))
    }

    @Test fun onlyExactOnTurnsASwitchOn() {
        for (v in listOf("\"ON\"", "true", "1", "\"yes\"", "null")) {
            val g = GateParser.parse("""{"v":1,"switches":{"hands":$v,"realScreen":$v}}""")
            assertFalse(v, g.hands); assertFalse(v, g.realScreen)
        }
    }

    @Test fun safetyItemsMissingReadOn_onlyExactFalseTurnsOff() {
        val g = GateParser.parse("""{"v":1}""")
        assertTrue(g.appAllowlist); assertTrue(g.settingsLook)
        val h = GateParser.parse("""{"v":1,"safety":{"apps":"off","settingsLook":0}}""")
        assertTrue(h.appAllowlist); assertTrue(h.settingsLook)
    }

    @Test fun showTickOnlyOnExactTrue() {
        assertFalse(GateParser.parse("""{"v":1,"hands":{"phoneAllowed":{"show":"true"}}}""").phoneShow)
    }

    @Test fun pausedOnlyOnExactPaused() {
        assertTrue(GateParser.parse("""{"v":1,"switches":{"mind":"paused"}}""").paused)
        assertFalse(GateParser.parse("""{"v":1,"switches":{"mind":"Paused"}}""").paused)
    }

    @Test fun safeDefaultsAreAllOff() {
        val s = GateInputs.SAFE
        assertFalse(s.hands || s.realScreen || s.ears || s.eyes || s.phoneShow)
        assertTrue(s.apps.isEmpty()); assertEquals("words", s.sight)
    }
}
