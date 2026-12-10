package app.taylor

import app.taylor.keyboard.KeyboardLayout
import app.taylor.setup.Grant
import app.taylor.setup.GrantFlow
import org.junit.Assert.*
import org.junit.Test
import java.io.File

/** Rules checked over the source itself. */
class RulesTest {
    private val main = File("src/main").also { assertTrue("run from the app module", it.isDirectory) }
    private val kotlin = main.walkTopDown().filter { it.extension == "kt" }.toList()
    private fun text(f: File) = f.readText()

    @Test fun onlyServiceInfoApplierSetsTheFilter() {
        val setters = kotlin.filter { Regex("""serviceInfo\s*=|setServiceInfo\s*\(""").containsMatchIn(text(it)) }
        assertEquals(listOf("ServiceInfoApplier.kt"), setters.map { it.name })
        // and it only ever applies a FilterSpec, which can't be empty
        assertTrue(text(setters.single()).contains("fun apply(service: AccessibilityService, spec: FilterSpec)"))
    }

    /** Review S11: window reads and pictures only in the gated reader and the own-window picture check. */
    @Test fun windowReadsOnlyThroughTheGate() {
        val pattern = Regex("""rootInActiveWindow|getWindows\s*\(|\.windows\b|takeScreenshot""")
        val users = kotlin.filter { pattern.containsMatchIn(text(it)) }.map { it.name }.toSet()
        assertEquals(setOf("GatedReader.kt", "WindowPictureTest.kt"), users)
        val reader = text(kotlin.single { it.name == "GatedReader.kt" })
        for (fn in reader.split("fun ").drop(1)) {
            val at = fn.indexOf("rootInActiveWindow")
            if (at >= 0) assertTrue("gate first", fn.indexOf("HandsGate.may") in 0 until at)
        }
        val pic = text(kotlin.single { it.name == "WindowPictureTest.kt" })
        assertTrue("own window only", pic.indexOf("FilterSpec.OWN") in 0 until pic.indexOf("service.takeScreenshotOfWindow("))
    }

    /** Review FIX2 11: the recognizer stands alone: it reaches nothing of his, no host, no page, no mic. */
    @Test fun recognizerTouchesNothingOfHis() {
        val t = text(kotlin.single { it.name == "TaylorRecognitionService.kt" })
        for (bad in listOf("Taylor.", "import app.taylor", "host", "Host", "PageHost", "AudioRecord", "MediaRecorder",
            "startListening(", "DeviceChecks")) assertFalse(bad, t.contains(bad))
        assertTrue(t.contains("override fun onCheckRecognitionSupport"))
    }

    /** FIX4 S3: the proof compare is constant time. */
    @Test fun proofCompareIsConstantTime() {
        val t = text(kotlin.single { it.name == "LinkProof.kt" })
        val body = t.substringAfter("fun same(").substringBefore("\n\n")
        assertTrue(body.contains("MessageDigest.isEqual("))
        for (bad in listOf(" == ", "contentEquals", "Arrays.equals", ".equals(", "compareTo")) assertFalse(bad, body.contains(bad))
    }

    /** FIX6 nit: the page the app loads never opens a WebSocket (shouldInterceptRequest can't see one). */
    @Test fun pageOpensNoWebSocket() {
        val page = File("../../app")
        org.junit.Assume.assumeTrue("the page's code is in this checkout", File(page, "js").isDirectory)
        val files = File(page, "js").walkTopDown().filter { it.isFile && it.extension in setOf("js", "mjs") } + File(page, "index.html")
        for (f in files) {
            val t = f.readText()
            assertFalse(f.path, t.contains("new WebSocket") || t.contains("WebSocket("))
        }
    }

    @Test fun neverPullsTheOwnersScreenHimself() {
        for (f in kotlin) {
            val t = text(f)
            assertFalse(f.name, t.contains("SHOW_WITH_ASSIST") || t.contains("SHOW_WITH_SCREENSHOT"))
        }
    }

    @Test fun keyNeverInEitherDirection() {
        for (f in main.walkTopDown().filter { it.isFile }) {
            val t = f.readText(Charsets.ISO_8859_1).lowercase()
            assertFalse(f.path, t.contains("venice") || t.contains("api_key") || t.contains("apikey"))
        }
    }

    @Test fun assistContentIsNeverLoggedOrWritten() {
        for (f in kotlin) {
            val t = text(f)
            assertFalse(f.name, Regex("""\bLog\.[vdiwe]\(""").containsMatchIn(t) || t.contains("println("))
        }
        for (f in kotlin.filter { it.path.contains("/assist/") }) {
            val t = text(f)
            assertFalse(f.name, t.contains("FileOutputStream") || t.contains("openFileOutput") || t.contains("writeText"))
        }
    }

    @Test fun grantOrderHandsBeforeTheLongPress() {
        val o = GrantFlow.ORDER
        assertTrue(o.indexOf(Grant.HANDS) < o.indexOf(Grant.ROLE))
        assertEquals(Grant.NOTIFICATIONS, GrantFlow.next(emptySet()))
        assertEquals(Grant.TILE, GrantFlow.next(setOf(Grant.NOTIFICATIONS)))
        assertEquals(Grant.HANDS, GrantFlow.nextSkippingPair(setOf(Grant.NOTIFICATIONS, Grant.TILE, Grant.BATTERY)))
        assertEquals(Grant.PAIR, GrantFlow.next(setOf(Grant.NOTIFICATIONS, Grant.TILE, Grant.BATTERY)))
        assertNull(GrantFlow.next(Grant.entries.toSet()))
        for (g in Grant.entries) assertFalse(g.how.lowercase().contains("venice"))
    }

    @Test fun keyboardLayout() {
        val letters = KeyboardLayout.ROWS.flatten().map { it.code }.filter { it.length == 1 && it[0].isLetter() }
        assertEquals(('a'..'z').map { it.toString() }.toSet(), letters.toSet())
        assertEquals(4, KeyboardLayout.ROWS.size)
    }

    @Test fun stopRunsLocalFirstThenPageThenServer() {
        val seen = mutableListOf<String>()
        val a = object : Taylor.Stoppable { override fun stopNow(source: String) { seen += "hands" } }
        val bad = object : Taylor.Stoppable { override fun stopNow(source: String) { throw IllegalStateException() } }
        val b = object : Taylor.Stoppable { override fun stopNow(source: String) { seen += "session" } }
        val order = Stopper(listOf(a, bad, b), { seen += "page" }, { seen += "server" }).stop("tile")
        assertEquals(listOf("hands", "session", "page", "server"), seen)
        assertEquals(listOf("local", "local", "local", "page", "server"), order)
    }
}

class FgsTypeTest {
    @org.junit.Test fun specialUseOnlyFromAndroid14() {
        val su = android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE
        val mic = android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE
        org.junit.Assert.assertEquals(su or mic, app.taylor.service.FgsType.types(true, 34))
        org.junit.Assert.assertEquals(su, app.taylor.service.FgsType.types(false, 36))
        org.junit.Assert.assertEquals(mic, app.taylor.service.FgsType.types(true, 33))
        org.junit.Assert.assertEquals(0, app.taylor.service.FgsType.types(false, 30))
    }
}

@org.junit.runner.RunWith(org.robolectric.RobolectricTestRunner::class)
class OwnerCallUpTest {
    @org.junit.Test fun callUpStopsOthersAndClearsStop() {
        val seen = mutableListOf<String>()
        val hands = object : Taylor.Stoppable { override fun stopNow(source: String) { seen += "hands:$source" } }
        val session = object : Taylor.Stoppable { override fun stopNow(source: String) { seen += "session" } }
        Taylor.register(hands); Taylor.register(session)
        try {
            Taylor.stopped = true
            Taylor.ownerCallUp(androidx.test.core.app.ApplicationProvider.getApplicationContext(), session)
            org.junit.Assert.assertEquals(listOf("hands:callup"), seen)
            org.junit.Assert.assertFalse(Taylor.stopped)
        } finally { Taylor.unregister(hands); Taylor.unregister(session); Taylor.stopped = false; Taylor.dropPage() }
    }
}
