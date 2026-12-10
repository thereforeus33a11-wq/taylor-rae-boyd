package app.taylor.assist

import android.content.Intent
import android.os.Build
import android.speech.RecognitionService
import android.speech.SpeechRecognizer

/**
 * Decision 5: other apps' speech to text is refused at once. The mic is never opened for another app and nothing
 * goes to serve.py.
 */
class TaylorRecognitionService : RecognitionService() {
    override fun onStartListening(recognizerIntent: Intent?, listener: Callback?) {
        runCatching { listener?.error(refusal(Build.VERSION.SDK_INT)) }
    }
    /** Android 13+: asked whether it supports a language, it says no, explicitly (review FIX2 11). */
    override fun onCheckRecognitionSupport(recognizerIntent: Intent, supportCallback: SupportCallback) {
        // Android only asks this on 13+; the check keeps that explicit
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU)
            runCatching { supportCallback.onError(refusal(Build.VERSION.SDK_INT)) }
    }

    override fun onCancel(listener: Callback?) {}
    override fun onStopListening(listener: Callback?) {}

    companion object {
        @android.annotation.SuppressLint("InlinedApi")
        fun refusal(sdk: Int): Int =
            if (sdk >= Build.VERSION_CODES.S) SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE else SpeechRecognizer.ERROR_CLIENT
    }
}
