package app.taylor

import android.accessibilityservice.AccessibilityService as A
import app.taylor.gate.AppTick
import app.taylor.gate.GateInputs
import app.taylor.hands.FilterSpec
import app.taylor.hands.GlobalActions
import app.taylor.hands.HandsGate
import app.taylor.hands.TargetAppGuard
import org.junit.Assert.*
import org.junit.Test

class HandsGateTest {
    private val chrome = "com.android.chrome"
    private val settings = "com.android.settings"
    private val live = GateInputs(hands = true, realScreen = true, sight = "pictures",
        apps = mapOf(chrome to AppTick.HIS, settings to AppTick.HIS, "look.only" to AppTick.LOOK))
    private val now = 1_000L

    @Test fun idleUnlessEverySwitchAllows() {
        val offs = listOf(live.copy(hands = false), live.copy(realScreen = false), live.copy(paused = true),
            live.copy(quiet = true), live.copy(kidUntil = now + 1))
        for (g in offs) {
            assertFalse(HandsGate.live(g, now, false))
            assertEquals(FilterSpec.IDLE, HandsGate.filter(g, now, false, chrome))
            assertFalse(HandsGate.mayRead(g, now, false, chrome, chrome))
            assertFalse(HandsGate.mayGesture(g, now, false, chrome, chrome, emptySet(), null, null))
        }
        assertEquals(FilterSpec.IDLE, HandsGate.filter(live, now, true, chrome))   // stopped
        assertEquals(FilterSpec.IDLE, HandsGate.filter(live, now, false, null))    // no session
        assertTrue(HandsGate.live(live.copy(kidUntil = now - 1), now, false))       // kid stop over
    }

    @Test fun activeFilterIsOwnPlusDrivenOnly() {
        val f = HandsGate.filter(live, now, false, chrome)
        assertEquals(setOf("app.taylor", chrome), f.packages)
        assertEquals(FilterSpec.DRIVE_EVENTS, f.eventTypes)
        assertEquals(FilterSpec.IDLE, HandsGate.filter(live, now, false, "not.ticked"))
        assertEquals(FilterSpec.IDLE, HandsGate.filter(live, now, false, "app.taylor"))
    }

    @Test fun readsOnlyTheDrivenTickedApp() {
        assertTrue(HandsGate.mayRead(live, now, false, chrome, chrome))
        assertFalse(HandsGate.mayRead(live, now, false, chrome, "com.other"))
        assertFalse(HandsGate.mayRead(live, now, false, chrome, null))
        assertTrue(HandsGate.mayRead(live, now, false, "look.only", "look.only"))
        assertFalse(HandsGate.mayRead(live, now, false, "not.ticked", "not.ticked"))
    }

    @Test fun gesturesNeedFrontAppHisTickAndLookOnlyOff() {
        assertTrue(HandsGate.mayGesture(live, now, false, chrome, chrome, emptySet(), null, null))
        assertFalse(HandsGate.mayGesture(live, now, false, chrome, "com.other", emptySet(), null, null))
        assertFalse(HandsGate.mayGesture(live, now, false, "look.only", "look.only", emptySet(), null, null))
        assertFalse(HandsGate.mayGesture(live, now, false, settings, settings, setOf(settings), null, null))
        assertTrue(HandsGate.mayGesture(live.copy(settingsLook = false), now, false, settings, settings, setOf(settings), null, null))
    }

    @Test fun picturesFollowSight() {
        assertTrue(HandsGate.mayPicture(live, now, false, chrome))
        assertFalse(HandsGate.mayPicture(live.copy(sight = "words"), now, false, chrome))
    }

    @Test fun targetAppGuard() {
        assertTrue(TargetAppGuard.ok("a", "a")); assertFalse(TargetAppGuard.ok("a", "b"))
        assertFalse(TargetAppGuard.ok(null, "a")); assertFalse(TargetAppGuard.ok("a", null))
    }

    @Test fun filterSpecRefusesEmptyOrBlankPackages() {
        assertThrows(IllegalArgumentException::class.java) { FilterSpec.driving("") }
        assertTrue(FilterSpec.IDLE.isIdle)
        assertEquals(setOf("app.taylor"), FilterSpec.IDLE.packages)
        assertEquals(0, FilterSpec.IDLE.eventTypes)
    }

    @Test fun globalActionTable() {
        for (a in listOf(A.GLOBAL_ACTION_BACK, A.GLOBAL_ACTION_HOME)) {
            assertTrue(GlobalActions.allowed(a, true, true, false))
            assertFalse(GlobalActions.allowed(a, false, false, true))
        }
        for (a in GlobalActions.SHADE) {
            assertFalse(GlobalActions.allowed(a, true, true, true))    // App allowlist on
            assertFalse(GlobalActions.allowed(a, true, false, false))  // shade not ticked
            assertTrue(GlobalActions.allowed(a, true, false, true))
        }
        for (a in GlobalActions.NEVER) for (al in listOf(true, false)) for (sh in listOf(true, false))
            assertFalse(GlobalActions.allowed(a, true, al, sh))
        assertTrue(A.GLOBAL_ACTION_LOCK_SCREEN in GlobalActions.NEVER)
        assertTrue(A.GLOBAL_ACTION_POWER_DIALOG in GlobalActions.NEVER)
        assertTrue(A.GLOBAL_ACTION_TAKE_SCREENSHOT in GlobalActions.NEVER)
        assertTrue(A.GLOBAL_ACTION_TOGGLE_SPLIT_SCREEN in GlobalActions.NEVER)
        assertTrue(A.GLOBAL_ACTION_ACCESSIBILITY_SHORTCUT in GlobalActions.NEVER)
        for (unknown in listOf(0, 999, 12345)) assertFalse(GlobalActions.allowed(unknown, true, false, true))
        assertTrue(GlobalActions.ALWAYS.intersect(GlobalActions.NEVER).isEmpty())
        assertTrue(GlobalActions.SHADE.intersect(GlobalActions.NEVER).isEmpty())
    }
}
