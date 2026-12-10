package app.taylor.keyboard

/** His plain keyboard's layout (A5). Keys don't type yet; that comes with slice 1's motor. */
object KeyboardLayout {
    /** The one key that works now: back to the owner's keyboard (review S18). */
    const val NEXT_KEYBOARD = "nextKeyboard"

    data class Key(val label: String, val code: String, val weight: Float = 1f)

    val ROWS: List<List<Key>> = listOf(
        "qwertyuiop".map { Key(it.toString(), it.toString()) },
        "asdfghjkl".map { Key(it.toString(), it.toString()) },
        listOf(Key("⇧", "shift", 1.5f)) + "zxcvbnm".map { Key(it.toString(), it.toString()) } + Key("⌫", "back", 1.5f),
        listOf(Key("🌐", NEXT_KEYBOARD, 1.2f), Key("?123", "symbols", 1.5f), Key(",", ","), Key("space", " ", 5f), Key(".", "."), Key("⏎", "enter", 1.5f)),
    )
}

/** The skin hook: his style (hands slice 1's style switch) can recolour the keys later. */
data class KeyboardSkin(val background: Int, val key: Int, val text: Int) {
    companion object {
        val PLAIN = KeyboardSkin(0xFF101418.toInt(), 0xFF2A3138.toInt(), 0xFFFFFFFF.toInt())
        @Volatile var current: KeyboardSkin = PLAIN
    }
}
