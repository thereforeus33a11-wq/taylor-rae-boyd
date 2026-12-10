package app.taylor

import android.app.Activity
import android.app.assist.AssistStructure
import android.content.Context
import android.text.InputType
import android.view.View
import android.view.ViewStructure
import android.view.accessibility.AccessibilityNodeInfo
import android.webkit.ConsoleMessage
import android.webkit.WebView
import android.widget.FrameLayout
import android.widget.TextView
import androidx.test.core.app.ApplicationProvider
import app.taylor.assist.AssistText
import app.taylor.hands.GatedReader
import app.taylor.page.PageHost
import app.taylor.page.Probe
import app.taylor.setup.Grant
import app.taylor.setup.GrantFlow
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import java.io.File

/** P2-SECRET: his secrets never leak through the native side. */
@RunWith(RobolectricTestRunner::class)
class SecretTest {
    private val ctx: Context = ApplicationProvider.getApplicationContext()
    private fun host() = PageHost(ctx, make = { WebView(it) }, probe = { it(Probe.PROVEN) }, keepAlive = NO_KEEPALIVE)

    /** 1: the autofill service is never asked about anything in his page. */
    @Test fun autofillIsOffForHisPage() {
        assertEquals(View.IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS, host().webView().importantForAutofill)
    }

    /** 2: nothing the page prints reaches logcat. */
    @Test fun consoleMessagesAreSwallowed() {
        val chrome = shadowOf(host().webView()).webChromeClient!!
        assertTrue(chrome.onConsoleMessage(ConsoleMessage("the owner's words", "http://127.0.0.1:8765/", 1, ConsoleMessage.MessageLevel.LOG)))
    }

    /**
     * 3: the assist text skips password and one-time-code fields, on a real AssistStructure built by Android's own
     * code from a real activity window. The fields come from a view that fills its virtual structure the way a
     * WebView does (onProvideVirtualStructure: text, input type, HtmlInfo). Robolectric's WebView itself provides no
     * virtual structure, so it can't stand in for the page.
     */
    @Test fun assistTextSkipsSecretFieldsOnARealStructure() {
        val a = Robolectric.buildActivity(Activity::class.java).setup().get()
        val page = object : View(a) {
            override fun onProvideVirtualStructure(s: ViewStructure) {
                s.setClassName("android.webkit.WebView")
                s.childCount = 6
                fun child(i: Int, text: String, inputType: Int, tag: String?, vararg attrs: Pair<String, String>) {
                    val c = s.newChild(i)
                    c.setText(text)
                    if (inputType != 0) c.setInputType(inputType)
                    if (tag != null) c.setHtmlInfo(c.newHtmlInfoBuilder(tag).apply { attrs.forEach { addAttribute(it.first, it.second) } }.build())
                }
                child(0, "visible words", 0, "p")
                child(1, "html-password", 0, "input", "type" to "password")
                child(2, "one-time-123456", 0, "input", "type" to "text", "autocomplete" to "one-time-code")
                child(3, "typed-web-password", InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_WEB_PASSWORD, null)
                child(4, "typed-number-pin", InputType.TYPE_CLASS_NUMBER or InputType.TYPE_NUMBER_VARIATION_PASSWORD, null)
                child(5, "a plain field", InputType.TYPE_CLASS_TEXT, "input", "type" to "text")
            }
        }
        val box = FrameLayout(a).apply { addView(TextView(a).apply { text = "a heading" }); addView(page) }
        a.setContentView(box)
        shadowOf(android.os.Looper.getMainLooper()).idle()
        val ctor = AssistStructure::class.java.declaredConstructors.first { it.parameterTypes.size == 3 }
        ctor.isAccessible = true
        val structure = ctor.newInstance(a, false, 0) as AssistStructure
        val text = AssistText.flatten(structure)
        assertTrue(text, text.contains("a heading") && text.contains("visible words") && text.contains("a plain field"))
        for (secret in listOf("html-password", "one-time-123456", "typed-web-password", "typed-number-pin"))
            assertFalse(secret, text.contains(secret))
    }

    @Test fun theSecretFieldRule() {
        assertTrue(AssistText.isSecret(InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD, null, null))
        assertTrue(AssistText.isSecret(0, "INPUT", listOf("TYPE" to "Password")))
        assertTrue(AssistText.isSecret(0, "input", listOf("autocomplete" to "username one-time-code")))
        assertFalse(AssistText.isSecret(InputType.TYPE_CLASS_TEXT, "input", listOf("type" to "text")))
        assertFalse(AssistText.isSecret(0, "div", listOf("type" to "password")))
    }

    /** 4: his hands' screen text skips password nodes. */
    @Test fun handsSkipPasswordNodes() {
        val root = AccessibilityNodeInfo.obtain().apply { text = "the screen" }
        val pw = AccessibilityNodeInfo.obtain().apply { text = "hunter2"; isPassword = true }
        val ok = AccessibilityNodeInfo.obtain().apply { text = "a button" }
        shadowOf(root).addChild(pw); shadowOf(root).addChild(ok)
        val text = GatedReader.textOf(root)
        assertTrue(text.contains("the screen") && text.contains("a button"))
        assertFalse(text.contains("hunter2"))
    }

    /** 5: no secret path through the bridge; ownerSays carries words only. */
    @Test fun noSecretPathThroughTheBridge() {
        val src = File("src/main/java/app/taylor/page/PageBridge.kt").readText()
        val funs = Regex("""fun (\w+)\(([^)]*)\)""").findAll(src).map { it.groupValues[1] to it.groupValues[2] }.toList()
        assertTrue(funs.isNotEmpty())
        for ((name, params) in funs) assertFalse("$name($params)", (name + params).lowercase().contains("secret"))
        assertEquals("text: String", funs.single { it.first == "ownerSays" }.second)
        assertTrue(app.taylor.page.PageBridge.NAMES.none { it.lowercase().contains("secret") })
    }

    /** 6: pairing his page is a setup step right after pairing the app. */
    @Test fun pairingThePageIsASetupStep() {
        val o = GrantFlow.ORDER
        assertEquals(o.indexOf(Grant.PAIR) + 1, o.indexOf(Grant.PAGE_PAIR))
        assertTrue(Grant.PAGE_PAIR.how.contains("python serve.py --pair"))
    }
}
