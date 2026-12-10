package app.taylor

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.view.View
import android.widget.Button
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.core.view.isVisible
import app.taylor.check.DeviceChecks
import app.taylor.hands.HandsService
import app.taylor.service.TaylorService
import app.taylor.setup.Grant
import app.taylor.setup.GrantFlow
import app.taylor.setup.GrantReader

/** His app: his page (the web view his service owns) and the owner's setup screen. */
class MainActivity : Activity() {
    private lateinit var pageBox: FrameLayout
    private lateinit var setup: LinearLayout
    private lateinit var setupScroll: ScrollView
    private lateinit var grants: GrantReader

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        grants = GrantReader(this)
        TaylorService.channel(this)
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(Color.rgb(16, 20, 24)) }
        val bar = LinearLayout(this)
        bar.addView(button(getString(R.string.his_page)) { showPage() })
        bar.addView(button(getString(R.string.setup)) { showSetup() })
        bar.addView(button(getString(R.string.stop)) { Taylor.stop("app") })
        root.addView(bar)
        pageBox = FrameLayout(this)
        root.addView(pageBox, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f))
        setup = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(24, 16, 24, 16) }
        setupScroll = ScrollView(this).apply { addView(setup) }
        root.addView(setupScroll, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f))
        setContentView(root)
        TaylorService.start(this)
        if (GrantFlow.nextSkippingPair(grants.done()) != null) showSetup() else showPage()
    }

    override fun onResume() {
        super.onResume()
        if (setupScroll.isVisible) fillSetup() else Taylor.page?.attach(pageBox, "app")
    }

    override fun onPause() {
        Taylor.page?.detach(pageBox)
        super.onPause()
    }

    private fun showPage() {
        setupScroll.visibility = View.GONE
        pageBox.visibility = View.VISIBLE
        Taylor.page?.attach(pageBox, "app")
    }

    private fun showSetup() {
        Taylor.page?.detach(pageBox)
        pageBox.visibility = View.GONE
        setupScroll.visibility = View.VISIBLE
        fillSetup()
    }

    private fun fillSetup() {
        setup.removeAllViews()
        val done = grants.done()
        val next = GrantFlow.nextSkippingPair(done)
        for (g in GrantFlow.ORDER) {
            val mark = if (g in done) "✓ " else if (g == next) "→ " else "· "
            setup.addView(text(mark + g.title, 18f))
            setup.addView(text(g.how, 14f))
            if (g !in done) setup.addView(button(getString(R.string.open_step, g.title)) { open(g) })
            if (g == Grant.HANDS && g !in done) setup.addView(button(getString(R.string.restricted)) { startActivity(grants.appInfo()) })
        }
        setup.addView(text(getString(R.string.checks_title), 18f))
        setup.addView(button(getString(R.string.check_cover)) { HandsService.instance?.coverTest(5000) ?: note("Switch on Taylor's hands first.") })
        setup.addView(button(getString(R.string.check_keyboard)) { HandsService.instance?.keyboardTest(5000) ?: note("Switch on Taylor's hands first.") })
        setup.addView(button(getString(R.string.check_picture)) {
            HandsService.instance?.windowPictureTest { runOnUiThread { note("Window picture: $it") } } ?: note("Switch on Taylor's hands first.")
        })
        for ((k, v) in DeviceChecks.all(this)) setup.addView(text("$k: $v", 13f))
        setup.addView(button(getString(R.string.checks_clear)) { DeviceChecks.clear(this); fillSetup() })
        setup.addView(button(getString(R.string.close_taylor)) {
            startService(Intent(this, TaylorService::class.java).setAction(TaylorService.ACTION_CLOSE)); finish()
        })
    }

    private fun open(g: Grant) {
        when (g) {
            Grant.NOTIFICATIONS -> if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU)
                requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 1)
            Grant.MIC -> requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 2)
            Grant.CAMERA -> requestPermissions(arrayOf(Manifest.permission.CAMERA), 3)
            Grant.PAIR -> note("Pairing comes with the next build (hands slice 2).")
            else -> grants.intent(g)?.let { runCatching { startActivity(it) }.onFailure { _ -> note("This phone has no such page.") } }
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        fillSetup()
    }

    private fun note(s: String) { setup.addView(text(s, 14f), 0) }

    private fun text(s: String, size: Float) = TextView(this).apply { text = s; textSize = size; setTextColor(Color.WHITE); setPadding(0, 8, 0, 4) }
    private fun button(s: String, on: () -> Unit) = Button(this).apply { text = s; isAllCaps = false; setOnClickListener { on() } }
}
