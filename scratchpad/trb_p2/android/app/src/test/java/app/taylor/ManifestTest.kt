package app.taylor

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.speech.SpeechRecognizer
import androidx.test.core.app.ApplicationProvider
import app.taylor.assist.TaylorRecognitionService
import app.taylor.setup.GrantReader
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.xmlpull.v1.XmlPullParser

@RunWith(RobolectricTestRunner::class)
class ManifestTest {
    private val ctx: Context = ApplicationProvider.getApplicationContext()
    private val pm = ctx.packageManager
    private val ANDROID = "http://schemas.android.com/apk/res/android"

    private fun service(cls: String) = pm.getServiceInfo(ComponentName(ctx, cls), PackageManager.GET_META_DATA)

    private fun attrs(res: Int, tag: String): Map<String, String> {
        val p = ctx.resources.getXml(res)
        while (p.next() != XmlPullParser.END_DOCUMENT) {
            if (p.eventType == XmlPullParser.START_TAG && p.name == tag) {
                return (0 until p.attributeCount).associate { p.getAttributeName(it) to p.getAttributeValue(it) }
            }
        }
        fail("no <$tag>"); return emptyMap()
    }

    @Test fun voiceServiceIsListable() {
        val s = service("app.taylor.assist.TaylorVoiceService")
        assertEquals("android.permission.BIND_VOICE_INTERACTION", s.permission)
        assertEquals(R.xml.voice_interaction, s.metaData.getInt("android.voice_interaction"))
        val a = attrs(R.xml.voice_interaction, "voice-interaction-service")
        assertEquals("app.taylor.assist.TaylorSessionService", a["sessionService"])
        assertEquals("app.taylor.assist.TaylorRecognitionService", a["recognitionService"])
        assertEquals("true", a["supportsAssist"])
        assertEquals("false", a["supportsLaunchVoiceAssistFromKeyguard"])
        assertEquals("false", a["supportsLocalInteraction"])
        assertEquals("android.permission.BIND_VOICE_INTERACTION", service("app.taylor.assist.TaylorSessionService").permission)
    }

    @Test fun recognitionServiceRefuses() {
        val r = service("app.taylor.assist.TaylorRecognitionService")
        assertEquals(R.xml.recognition_service, r.metaData.getInt("android.speech"))
        assertEquals(SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE, TaylorRecognitionService.refusal(31))
        assertEquals(SpeechRecognizer.ERROR_CLIENT, TaylorRecognitionService.refusal(30))
    }

    @Test fun assistAndVoiceCommandLandInAssistActivity() {
        for (action in listOf(Intent.ACTION_ASSIST, Intent.ACTION_VOICE_COMMAND)) {
            val hits = pm.queryIntentActivities(Intent(action).setPackage(ctx.packageName), 0)
            assertTrue(action, hits.any { it.activityInfo.name == "app.taylor.assist.AssistActivity" })
        }
    }

    @Test fun handsConfig() {
        val s = service("app.taylor.hands.HandsService")
        assertEquals("android.permission.BIND_ACCESSIBILITY_SERVICE", s.permission)
        val a = attrs(R.xml.hands, "accessibility-service")
        assertEquals("app.taylor", a["packageNames"])
        assertEquals("false", a["isAccessibilityTool"])
        assertEquals("true", a["canRetrieveWindowContent"]); assertEquals("true", a["canPerformGestures"])
        assertEquals("true", a["canTakeScreenshot"])
        val flags = a["accessibilityFlags"] ?: ""
        for (never in listOf("flagRequestFilterKeyEvents", "flagRequestTouchExplorationMode", "flagRetrieveInteractiveWindows"))
            assertFalse(never, flags.contains(never))
    }

    @Test fun keyboardAndTileAndService() {
        assertEquals("android.permission.BIND_INPUT_METHOD", service("app.taylor.keyboard.TaylorKeyboard").permission)
        assertEquals("android.permission.BIND_QUICK_SETTINGS_TILE", service("app.taylor.service.StopTileService").permission)
        assertFalse(service("app.taylor.service.TaylorService").exported)
    }

    @Test fun enabledServiceListParsing() {
        val c = GrantReader.handsComponent(ctx)
        assertTrue(GrantReader.enabledIn("a.b/.C:app.taylor/app.taylor.hands.HandsService", c))
        assertTrue(GrantReader.enabledIn("app.taylor/.hands.HandsService", c))
        assertFalse(GrantReader.enabledIn("app.taylor.other/.hands.HandsService", c))
        assertFalse(GrantReader.enabledIn("", c))
    }
}
