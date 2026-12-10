package app.taylor.assist

import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.view.Gravity
import android.widget.Button
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import app.taylor.MainActivity
import app.taylor.R
import app.taylor.page.PageHost

/**
 * What the session shows: his live page when his service holds it, else the placeholder bubble. Under it,
 * Open Taylor; when paused, his paused face and the owner's Wake him button.
 */
@android.annotation.SuppressLint("ViewConstructor")
class SessionView(ctx: Context, onOpen: () -> Unit, onWake: () -> Unit) : LinearLayout(ctx) {
    private val pageBox = FrameLayout(ctx)
    private val bubble = TextView(ctx)
    private val wake = Button(ctx)
    private val note = TextView(ctx)

    init {
        orientation = VERTICAL
        setBackgroundColor(Color.rgb(16, 20, 24))
        bubble.text = ctx.getString(R.string.bubble)
        bubble.setTextColor(Color.WHITE)
        bubble.textSize = 20f
        bubble.gravity = Gravity.CENTER
        pageBox.addView(bubble, FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT))
        addView(pageBox, LayoutParams(LayoutParams.MATCH_PARENT, 0, 1f))
        note.setTextColor(Color.LTGRAY)
        addView(note, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT))
        val row = LinearLayout(ctx)
        val open = Button(ctx).apply { text = ctx.getString(R.string.open_taylor); setOnClickListener { onOpen() } }
        wake.text = ctx.getString(R.string.wake_him)
        wake.setOnClickListener { onWake() }
        wake.visibility = GONE
        row.addView(open)
        row.addView(wake)
        addView(row)
    }

    fun showPage(page: PageHost?) {
        if (page == null) { bubble.visibility = VISIBLE; return }
        bubble.visibility = GONE
        page.attach(pageBox, "session")
    }

    fun releasePage(page: PageHost?) { page?.detach(pageBox); bubble.visibility = VISIBLE }

    fun face(f: Face) {
        wake.visibility = if (f == Face.PAUSED) VISIBLE else GONE
        if (f == Face.PAUSED) bubble.text = context.getString(R.string.bubble_paused)
    }

    fun say(text: String) { note.text = text }

    companion object {
        fun openApp(ctx: Context) = ctx.startActivity(Intent(ctx, MainActivity::class.java)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_REORDER_TO_FRONT))
    }
}
