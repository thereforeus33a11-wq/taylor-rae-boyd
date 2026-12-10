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
                    // No typing yet (A5): his motor plays keys after slice 1. The keyboard key always works, so the
                    // owner is never stuck on his keyboard (review S18).
                    if (k.code == KeyboardLayout.NEXT_KEYBOARD) {
                        contentDescription = getString(app.taylor.R.string.next_keyboard)
                        setOnClickListener { nextKeyboard() }
                    }
                }
                r.addView(b, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, k.weight).apply { setMargins(2, 2, 2, 2) })
            }
            root.addView(r)
        }
        return root
    }

    private fun nextKeyboard() {
        if (!switchToPreviousInputMethod())
            getSystemService(android.view.inputmethod.InputMethodManager::class.java)?.showInputMethodPicker()
    }
}
