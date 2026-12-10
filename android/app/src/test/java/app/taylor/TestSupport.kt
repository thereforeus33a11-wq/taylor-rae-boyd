package app.taylor

import android.content.Context
import android.webkit.WebView
import app.taylor.page.PageHost
import app.taylor.page.Probe

/** A keep-alive link that never breaks (tests that need it to break pass their own). */
val NO_KEEPALIVE: (() -> Unit) -> AutoCloseable = { AutoCloseable {} }

/** Taylor's page built against a fake serve.py that always proves itself. */
fun provenPageFactory(): (Context) -> PageHost = { c -> PageHost(c, make = { WebView(it) }, probe = { it(Probe.PROVEN) }, keepAlive = NO_KEEPALIVE) }
