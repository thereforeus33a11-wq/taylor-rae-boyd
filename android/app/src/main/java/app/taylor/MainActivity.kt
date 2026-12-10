package app.taylor

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.app.NotificationManager
import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.view.View
import android.webkit.ValueCallback
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.core.view.isVisible
import app.taylor.check.DeviceChecks
import app.taylor.hands.HandsService
import app.taylor.page.PageHost
import app.taylor.service.TaylorService
import app.taylor.setup.Grant
import app.taylor.setup.GrantFlow
import app.taylor.setup.GrantReader

/** His app: his page (the one web view, owned by Taylor) and the owner's setup screen. */
class MainActivity : Activity() {
    private lateinit var pageBox: FrameLayout
    private lateinit var setup: LinearLayout
    private lateinit var setupScroll: ScrollView
    private lateinit var warning: TextView
    private lateinit var back: Button
    private lateinit var status: TextView
    private lateinit var grants: GrantReader
    private var pendingFiles: ValueCallback<Array<Uri>>? = null
    /** The app's own file picker or permission dialog is up (FIX5 F4): stopping for it never lets go of the page. */
    internal var ownUiPending = false
        private set
    private lateinit var tryNow: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        grants = GrantReader(this)
        TaylorService.channel(this)
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(Color.rgb(16, 20, 24)) }
        val bar = LinearLayout(this)
        bar.addView(button(getString(R.string.his_page)) { showPage() })
        bar.addView(button(getString(R.string.setup)) { showSetup() })
        bar.addView(button(getString(R.string.stop)) { Taylor.stop("app"); updateBack() })
        root.addView(bar)
        back = button(getString(R.string.bring_back)) { bringBack() }
        root.addView(back)
        tryNow = button(getString(R.string.try_now)) { Taylor.page?.tryNow() }.apply { isVisible = false }
        root.addView(tryNow)
        warning = text(getString(R.string.notif_off_warning), 14f).apply { setTextColor(Color.rgb(255, 196, 0)) }
        root.addView(warning)
        // His app's own screen while his page isn't the proven one (FIX4 M2): never a page from an unproven server.
        status = text("", 16f).apply { setPadding(24, 24, 24, 24) }
        root.addView(status)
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
        // Another app can bring this activity up, so resuming never lifts a Stop (review FIX2 1): the owner's
        // Bring him back button does.
        updateBack()
        warning.isVisible = !getSystemService(NotificationManager::class.java).areNotificationsEnabled()
        PageHost.fileChooser = ::chooseFiles
        if (setupScroll.isVisible) fillSetup() else attachPage()
    }

    // The page is never let go of in onPause (a dialog, the call-up window, his own picker over it), only in onStop
    // and onDestroy (FIX4 S5, FIX5 F4).

    override fun onStop() {
        // His own file picker or permission dialog: its answer must reach a live page, so the page stays until then.
        if (!ownUiPending) letGoOfPage()
        super.onStop()
    }

    override fun onDestroy() {
        pendingFiles?.onReceiveValue(null)
        pendingFiles = null
        ownUiPending = false
        letGoOfPage()
        super.onDestroy()
    }

    private fun letGoOfPage() {
        if (PageHost.fileChooser == ::chooseFiles && !ownUiPending) PageHost.fileChooser = null
        Taylor.page?.detach(pageBox)
    }

    /**
     * "Bring him back" shows when the owner's own unload holds his page down: a Stop, a Pause that had to unload it,
     * Close, or no page at all (FIX4 S6, FIX5 F1c). A page unloaded for safety reconnects by itself; it gets
     * "Try now" instead.
     */
    internal fun updateBack() {
        val p = Taylor.page
        back.isVisible = Taylor.stopped || p == null || p.blanked
        tryNow.isVisible = !back.isVisible && p != null && !p.proven && Taylor.link().paired
    }

    /** Review S3: back from the call-up window, the page returns here. */
    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus && pageBox.isVisible) attachPage()
    }

    /** The owner's own button: lifts a Stop and brings a blanked page back. */
    internal fun bringBack() {
        Taylor.ownerCallUp(this)
        if (pageBox.isVisible) attachPage()
        updateBack()
    }

    private fun attachPage() {
        val p = Taylor.ensurePage(this)
        p.onState = { runOnUiThread { showStatus() } }
        p.attach(pageBox, "app")
        showStatus()
    }

    /** What his app says while his page isn't showing: unpaired, stopped, or waiting for serve.py's proof. */
    private fun showStatus() {
        val p = Taylor.page
        val msg = when {
            !Taylor.link().paired -> getString(R.string.status_unpaired)
            Taylor.stopped || p == null || p.blanked -> getString(R.string.status_stopped)
            p.proven -> null
            p.unloaded -> getString(R.string.status_reconnecting)
            else -> getString(R.string.status_waiting)
        }
        status.text = msg ?: ""
        status.isVisible = msg != null && pageBox.isVisible
        updateBack()
    }

    internal val backShown get() = back.isVisible
    internal val tryNowShown get() = tryNow.isVisible
    internal val statusText get() = status.text.toString()

    internal fun showPage() {
        setupScroll.visibility = View.GONE
        pageBox.visibility = View.VISIBLE
        attachPage()
    }

    private fun showSetup() {
        Taylor.page?.detach(pageBox)
        pageBox.visibility = View.GONE
        setupScroll.visibility = View.VISIBLE
        fillSetup()
    }

    /** Review S14: file inputs in his page ("Restore papers"). */
    private fun chooseFiles(cb: ValueCallback<Array<Uri>>, intent: Intent): Boolean {
        pendingFiles?.onReceiveValue(null)
        pendingFiles = cb
        ownUiPending = true
        return try {
            @Suppress("DEPRECATION") startActivityForResult(intent, REQ_FILES); true
        } catch (_: Exception) { pendingFiles = null; ownUiPending = false; false }
    }

    @Deprecated("plain Activity")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        @Suppress("DEPRECATION") super.onActivityResult(requestCode, resultCode, data)
        if (requestCode != REQ_FILES) return
        ownUiPending = false
        val cb = pendingFiles ?: return
        pendingFiles = null
        cb.onReceiveValue(pickedFiles(resultCode, data))
    }

    /** What the picker chose: one file, several (clip data), or nothing (cancelled). */
    private fun pickedFiles(resultCode: Int, data: Intent?): Array<Uri>? {
        if (resultCode != RESULT_OK || data == null) return null
        val clip = data.clipData
        if (clip != null && clip.itemCount > 0) return Array(clip.itemCount) { clip.getItemAt(it).uri }
        return data.data?.let { arrayOf(it) }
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
            if (g == Grant.PAGE_PAIR && g !in done)
                setup.addView(button(getString(R.string.page_paired)) { GrantReader.markPagePaired(this); fillSetup() })
            if (g == Grant.TILE && g !in done && Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU)
                setup.addView(button(getString(R.string.tile_added)) { GrantReader.markTileAdded(this); fillSetup() })
        }
        setup.addView(text(getString(R.string.media_title), 18f))
        setup.addView(text(getString(if (Taylor.mediaOkThisProcess) R.string.media_on else R.string.media_how), 14f))
        if (!Taylor.mediaOkThisProcess && !Taylor.host.paired) setup.addView(button(getString(R.string.media_allow)) { askMedia() })

        setup.addView(text(getString(R.string.checks_title), 18f))
        setup.addView(button(getString(R.string.check_cover)) { HandsService.instance?.coverTest(5000) ?: note(getString(R.string.hands_first)) })
        setup.addView(text(getString(R.string.check_keyboard_how), 14f))
        val box = EditText(this).apply { hint = getString(R.string.check_keyboard_box); setTextColor(Color.WHITE); setHintTextColor(Color.GRAY) }
        setup.addView(box)
        setup.addView(button(getString(R.string.check_keyboard)) {
            box.requestFocus()
            HandsService.instance?.keyboardTest(5000) ?: note(getString(R.string.hands_first))
        })
        setup.addView(button(getString(R.string.check_picture)) {
            HandsService.instance?.windowPictureTest { runOnUiThread { DeviceChecks.note(this, "check7.picture", it); note("Window picture: $it") } }
                ?: note(getString(R.string.hands_first))
        })
        for ((k, v) in DeviceChecks.all(this)) setup.addView(text("$k: $v", 13f))
        setup.addView(button(getString(R.string.checks_clear)) { DeviceChecks.clear(this); fillSetup() })
        setup.addView(button(getString(R.string.close_taylor)) {
            startService(Intent(this, TaylorService::class.java).setAction(TaylorService.ACTION_CLOSE)); finish()
        })
    }

    /** The six words from `python serve.py --pair-app` (review FIX3 N1). The work runs off the main thread. */
    private fun askPair() {
        val box = EditText(this).apply { hint = getString(R.string.pair_hint) }
        AlertDialog.Builder(this)
            .setTitle(R.string.pair_title)
            .setView(box)
            .setPositiveButton(R.string.pair_go) { _, _ ->
                val words = box.text.toString()
                note(getString(R.string.pair_working))
                Thread {
                    val r = runCatching { Taylor.link().pair(words) }.getOrDefault(app.taylor.page.ServeLink.PairResult.NO_SERVER)
                    runOnUiThread {
                        note(getString(when (r) {
                            app.taylor.page.ServeLink.PairResult.OK -> R.string.pair_ok
                            app.taylor.page.ServeLink.PairResult.BAD_WORDS -> R.string.pair_bad_words
                            app.taylor.page.ServeLink.PairResult.NO_SERVER -> R.string.pair_no_server
                            app.taylor.page.ServeLink.PairResult.BUSY -> R.string.pair_busy
                            app.taylor.page.ServeLink.PairResult.SERVER_NOT_PROVEN -> R.string.pair_not_proven
                            app.taylor.page.ServeLink.PairResult.REFUSED, app.taylor.page.ServeLink.PairResult.STALE -> R.string.pair_refused
                        }))
                        if (r == app.taylor.page.ServeLink.PairResult.OK) Taylor.ensurePage(this).startLoading()
                        fillSetup()
                    }
                }.start()
            }
            .setNegativeButton(R.string.media_no, null)
            .show()
    }

    /** Until pairing, the owner's OK stands in for the house's Ears and Eyes switches (page/MediaGate). */
    private fun askMedia() {
        AlertDialog.Builder(this)
            .setTitle(R.string.media_title)
            .setMessage(R.string.media_ask)
            .setPositiveButton(R.string.media_yes) { _, _ -> Taylor.mediaOkThisProcess = true; fillSetup() }
            .setNegativeButton(R.string.media_no, null)
            .show()
    }

    private fun open(g: Grant) {
        when (g) {
            Grant.NOTIFICATIONS -> if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU)
                askPermission(Manifest.permission.POST_NOTIFICATIONS, 1)
            Grant.TILE -> GrantReader.requestTile(this) { r -> runOnUiThread { if (r == "old") note(g.how); fillSetup() } }
            Grant.MIC -> askPermission(Manifest.permission.RECORD_AUDIO, REQ_MIC)
            Grant.CAMERA -> askPermission(Manifest.permission.CAMERA, 3)
            Grant.PAIR -> askPair()
            // the page's own pairing flow, in his page: no native pairing, no bridge call (P2-SECRET 6)
            Grant.PAGE_PAIR -> showPage()
            else -> grants.intent(g)?.let { runCatching { startActivity(it) }.onFailure { _ -> note(getString(R.string.no_page)) } }
        }
    }

    /** Android's permission dialog is the app's own UI: the page stays while it is up (FIX5 F4). */
    internal fun askPermission(permission: String, code: Int) {
        ownUiPending = true
        requestPermissions(arrayOf(permission), code)
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        ownUiPending = false
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        // Review S1: start the service again so it picks up the microphone type now the grant is held.
        if (requestCode == REQ_MIC && grantResults.firstOrNull() == android.content.pm.PackageManager.PERMISSION_GRANTED)
            TaylorService.start(this)
        fillSetup()
    }

    private fun note(s: String) { setup.addView(text(s, 14f), 0) }

    private fun text(s: String, size: Float) = TextView(this).apply { text = s; textSize = size; setTextColor(Color.WHITE); setPadding(0, 8, 0, 4) }
    private fun button(s: String, on: () -> Unit) = Button(this).apply { text = s; isAllCaps = false; setOnClickListener { on() } }

    companion object {
        const val REQ_MIC = 2
        const val REQ_FILES = 10
    }
}
