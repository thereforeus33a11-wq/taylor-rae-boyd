package app.taylor

import app.taylor.assist.*
import app.taylor.gate.AppTick
import app.taylor.gate.GateInputs
import org.junit.Assert.*
import org.junit.Test

class AssistGateTest {
    private val now = 10_000L
    private val chrome = "com.android.chrome"
    private val on = GateInputs(hands = true, realScreen = true, ears = true, sight = "pictures",
        apps = mapOf(chrome to AppTick.LOOK))
    private fun call(pkg: String? = chrome, label: String? = "Chrome", home: Boolean = false, locked: Boolean = false,
                     text: Boolean = true, pic: Boolean = true) = CallUp(pkg, label, home, locked, text, pic)

    @Test fun lockScreenClosesAtOnceWithNothing() {
        for (g in listOf(on, GateInputs.SAFE, on.copy(paused = true))) {
            val d = AssistGate.decide(g, call(locked = true), now, false)
            assertTrue(d.closeAtOnce); assertFalse(d.keepText || d.keepPicture || d.mayListen)
            assertEquals(Facts.LOCK_SCREEN, d.fact)
        }
    }

    @Test fun handsOffDropsUnread() {
        for (g in listOf(on.copy(hands = false), on.copy(realScreen = false), GateInputs.SAFE)) {
            val d = AssistGate.decide(g, call(), now, false)
            assertFalse(d.keepText || d.keepPicture); assertEquals(Facts.HANDS_OFF, d.fact)
        }
        // nothing arrived: just the plain fact
        assertEquals(Facts.over("Chrome"), AssistGate.decide(GateInputs.SAFE, call(text = false, pic = false), now, false).fact)
    }

    @Test fun stoppedOrKidSteppedDrops() {
        assertFalse(AssistGate.decide(on, call(), now, true).keepText)
        val k = AssistGate.decide(on.copy(kidUntil = now + 5), call(), now, false)
        assertFalse(k.keepText || k.keepPicture)
    }

    @Test fun pausedShowsPausedFaceNoMicNoContent() {
        val d = AssistGate.decide(on.copy(paused = true), call(), now, false)
        assertEquals(Face.PAUSED, d.face); assertFalse(d.mayListen || d.keepText || d.keepPicture)
    }

    @Test fun allowlistOnKeepsOnlyTickedHomeOrOwn() {
        val kept = AssistGate.decide(on, call(), now, false)
        assertTrue(kept.keepText && kept.keepPicture)
        assertEquals(Facts.overWithLook("Chrome"), kept.factIfLooked)
        assertEquals(Facts.over("Chrome"), kept.fact)

        val msgs = AssistGate.decide(on, call("com.google.messages", "Messages"), now, false)
        assertFalse(msgs.keepText || msgs.keepPicture)
        assertEquals(Facts.overNoLook("Messages"), msgs.fact)

        assertTrue(AssistGate.decide(on, call("launcher", "Home", home = true), now, false).keepText)
        assertTrue(AssistGate.decide(on, call("app.taylor", "Taylor"), now, false).keepText)
    }

    @Test fun allowlistOffKeepsFromAnyApp() {
        assertTrue(AssistGate.decide(on.copy(appAllowlist = false), call("com.google.messages", "Messages"), now, false).keepText)
    }

    @Test fun pictureFollowsSight() {
        val d = AssistGate.decide(on.copy(sight = "words"), call(), now, false)
        assertTrue(d.keepText); assertFalse(d.keepPicture)
    }

    @Test fun onlyWhatArrivedIsKept() {
        val d = AssistGate.decide(on, call(text = false, pic = false), now, false)
        assertFalse(d.keepText || d.keepPicture); assertNull(d.factIfLooked)
    }

    @Test fun listensOnlyWithEars() {
        assertTrue(AssistGate.decide(on, call(), now, false).mayListen)
        assertFalse(AssistGate.decide(on.copy(ears = false), call(), now, false).mayListen)
    }

    @Test fun ownWindowRule() {
        val g = GateInputs(hands = true, phoneShow = true)
        assertTrue(OwnSessionPolicy.mayShow(g, now, false, true))
        assertFalse(OwnSessionPolicy.mayShow(g, now, false, false))
        for (x in listOf(g.copy(hands = false), g.copy(phoneShow = false), g.copy(paused = true), g.copy(quiet = true),
            g.copy(kidUntil = now + 1))) assertFalse(OwnSessionPolicy.mayShow(x, now, false, true))
        assertFalse(OwnSessionPolicy.mayShow(g, now, true, true))
    }

    @Test fun startWithThePhone() {
        assertTrue(StartPolicy.onReady(true, true, false))
        assertTrue(StartPolicy.onReady(true, false, true))
        assertFalse(StartPolicy.onReady(true, false, false))
        assertFalse(StartPolicy.onReady(false, true, true))
    }

    @Test fun factsNeverUseTheWord() {
        val all = Facts.ALL_FIXED + listOf(Facts.over("X"), Facts.overWithLook("X"), Facts.overNoLook("X")) +
            listOfNotNull(AssistGate.decide(on, call(home = true), now, false).factIfLooked,
                AssistGate.decide(on, call(pkg = null, label = null), now, false).factIfLooked)
        val banned = listOf("assistant", "as an ai", "language model", "chatbot", "how can i help")
        for (f in all) for (b in banned) assertFalse("$f has $b", f.lowercase().contains(b))
        for (f in all) assertTrue(f, f.startsWith("[") && f.endsWith("]"))
    }
}
