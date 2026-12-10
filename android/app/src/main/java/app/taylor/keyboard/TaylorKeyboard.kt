package app.taylor.keyboard

import android.inputmethodservice.InputMethodService
import android.view.View
import android.widget.Button
import android.widget.LinearLayout

/** "Taylor's keyboard": switched in only while he drives, the owner's back the moment he stops. */
class TaylorKeyboard : InputMethodService() {
    override fun onCreateInputView(): View {
        val skin = KeyboardSkin.current
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(skin.background) }
        for (row in KeyboardLayout.ROWS) {
            val r = LinearLayout(this)
            for (k in row) {
                val b = Button(this).apply {
                    text = k.label
                    isAllCaps = false
                    setTextColor(skin.text)
                    setBackgroundColor(skin.key)
                    contentDescription = k.code
                    // No key taps yet (A5): his motor plays them after slice 1.
                }
                r.addView(b, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, k.weight).apply { setMargins(2, 2, 2, 2) })
            }
            root.addView(r)
        }
        return root
    }
}
