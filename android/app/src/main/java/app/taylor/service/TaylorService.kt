package app.taylor.service

import android.Manifest
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import app.taylor.MainActivity
import app.taylor.R
import app.taylor.Taylor
import app.taylor.assist.Facts
import app.taylor.check.DeviceChecks

/**
 * His foreground service: it keeps his one web view alive (decision 14, the page itself is owned by Taylor), with
 * its notification up and the Stop button on it. Type specialUse (Android 14+), plus microphone when the mic grant
 * is held; started again after the owner grants the mic so the type is added.
 */
class TaylorService : Service() {

    override fun onBind(intent: Intent?): IBinder? = null

    /** Screen lock is a Stop (4.1). HandsService has its own, for when this service isn't running. */
    private val screenOff = object : BroadcastReceiver() {
        override fun onReceive(c: Context, i: Intent) { if (i.action == Intent.ACTION_SCREEN_OFF) Taylor.stop("lock") }
    }

    override fun onCreate() {
        super.onCreate()
        channel(this)
        registerReceiver(screenOff, IntentFilter(Intent.ACTION_SCREEN_OFF))
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACTION_STOP -> { Taylor.stop("notification"); repost(); return START_STICKY }
            ACTION_REPOST -> { repost(); return START_STICKY }
            ACTION_CLOSE -> {
                // The owner closed him: unload the page first, whatever order onDestroy and his app's onPause run in.
                Taylor.page?.hardStop()
                RunState(this).wasRunning = false
                stopForeground(STOP_FOREGROUND_REMOVE)
                stopSelf()
                return START_NOT_STICKY
            }
        }
        val mic = checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        val n = notification()
        when (FgsStarter.start(mic, Build.VERSION.SDK_INT) { type -> startForeground(ID, n, type) }) {
            FgsStarter.Result.WITH_MIC -> DeviceChecks.note(this, "check5.serviceMic", "started with the mic type")
            FgsStarter.Result.NO_MIC_GRANT -> DeviceChecks.note(this, "check5.serviceMic", "no mic grant yet")
            FgsStarter.Result.MIC_REFUSED -> {
                DeviceChecks.note(this, "check5.serviceMic", "mic type refused from the background")
                Taylor.fact(Facts.EARS_LATER)
            }
            FgsStarter.Result.FAILED -> {
                // Android refused a foreground start at all. A start through startForegroundService that Android
                // allowed can't end here (the allowed window covers the untyped/specialUse start; only the mic
                // type can be refused, and that falls back above). So this is a sticky restart or a plain
                // startService, which carry no must-call-startForeground deadline. Wait for the owner.
                DeviceChecks.note(this, "check5.serviceMic", "start refused from the background")
                Taylor.fact(Facts.EARS_LATER)
                runCatching { stopForeground(STOP_FOREGROUND_REMOVE) }
                stopSelf()
                return START_NOT_STICKY
            }
        }
        Taylor.ensurePage(this).webView()
        Taylor.serviceUp = true
        RunState(this).wasRunning = true
        return START_STICKY
    }

    override fun onDestroy() {
        runCatching { unregisterReceiver(screenOff) }
        Taylor.serviceUp = false
        // A window still showing his page keeps it (review FIX2 11) until it lets go: PageHost.detach then drops it
        // (FIX3 N5). Otherwise it goes with the service now.
        if (Taylor.page?.holder == null) Taylor.dropPage()
        super.onDestroy()
    }

    /** Review S9: on Android 14+ the owner can swipe the notification away; it comes straight back. */
    private fun repost() {
        runCatching { getSystemService(NotificationManager::class.java).notify(ID, notification()) }
    }

    private fun notification(): Notification {
        val flags = PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        val open = PendingIntent.getActivity(this, 0, Intent(this, MainActivity::class.java), flags)
        val stop = PendingIntent.getService(this, 1, Intent(this, TaylorService::class.java).setAction(ACTION_STOP), flags)
        val again = PendingIntent.getService(this, 2, Intent(this, TaylorService::class.java).setAction(ACTION_REPOST), flags)
        return Notification.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_stat_taylor)
            .setContentTitle(getString(R.string.app_name))
            .setContentText(getString(R.string.notif_text))
            .setContentIntent(open)
            .setDeleteIntent(again)
            .setOngoing(true)
            .addAction(Notification.Action.Builder(null, getString(R.string.stop), stop).build())
            .build()
    }

    companion object {
        const val ID = 246
        const val CHANNEL = "taylor"
        const val ACTION_STOP = "app.taylor.STOP"
        const val ACTION_REPOST = "app.taylor.REPOST"
        const val ACTION_CLOSE = "app.taylor.CLOSE"

        fun channel(ctx: Context) {
            val nm = ctx.getSystemService(NotificationManager::class.java)
            nm.createNotificationChannel(NotificationChannel(CHANNEL, ctx.getString(R.string.channel_name),
                NotificationManager.IMPORTANCE_LOW))
        }

        /** Starting from an activity the owner has open is always allowed; from the background it may be refused. */
        fun start(ctx: Context) = runCatching { ctx.startForegroundService(Intent(ctx, TaylorService::class.java)) }.isSuccess
    }
}

/** specialUse exists from Android 14; below that the service runs untyped, with the mic type when granted. */
object FgsType {
    @android.annotation.SuppressLint("InlinedApi")
    fun types(mic: Boolean, sdk: Int): Int {
        val m = if (mic) ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE else 0
        return if (sdk >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE or m else m
    }
}

/**
 * Review S16: startForeground can throw SecurityException (the mic type from the background) or
 * ForegroundServiceStartNotAllowedException, an IllegalStateException (any start from the background, Android 12+).
 * Try with the mic, then without; if that fails too, report FAILED and never throw.
 */
object FgsStarter {
    enum class Result { WITH_MIC, NO_MIC_GRANT, MIC_REFUSED, FAILED }

    fun start(mic: Boolean, sdk: Int, startForeground: (Int) -> Unit): Result {
        if (mic) {
            try { startForeground(FgsType.types(true, sdk)); return Result.WITH_MIC }
            catch (_: SecurityException) {} catch (_: IllegalStateException) {}
        }
        return try {
            startForeground(FgsType.types(false, sdk))
            if (mic) Result.MIC_REFUSED else Result.NO_MIC_GRANT
        } catch (_: SecurityException) { Result.FAILED } catch (_: IllegalStateException) { Result.FAILED }
    }
}
