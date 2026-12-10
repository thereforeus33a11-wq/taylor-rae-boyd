package app.taylor.service

import android.Manifest
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.os.IBinder
import app.taylor.MainActivity
import app.taylor.R
import app.taylor.Taylor
import app.taylor.assist.Facts
import app.taylor.check.DeviceChecks
import app.taylor.page.PageHost

/**
 * His foreground service: it owns the one web view his page runs in (decision 14), keeps it alive with its
 * notification up, and carries the Stop button. Type specialUse, plus microphone when the mic grant is held.
 */
class TaylorService : Service() {

    override fun onBind(intent: Intent?): IBinder? = null

    /** Screen lock is a Stop (4.1). */
    private val screenOff = object : android.content.BroadcastReceiver() {
        override fun onReceive(c: Context, i: Intent) { if (i.action == Intent.ACTION_SCREEN_OFF) Taylor.stop("lock") }
    }

    override fun onCreate() {
        super.onCreate()
        channel(this)
        registerReceiver(screenOff, android.content.IntentFilter(Intent.ACTION_SCREEN_OFF))
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACTION_STOP -> { Taylor.stop("notification"); return START_STICKY }
            ACTION_CLOSE -> {
                RunState(this).wasRunning = false
                stopForeground(STOP_FOREGROUND_REMOVE)
                stopSelf()
                return START_NOT_STICKY
            }
        }
        val mic = checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        val n = notification()
        try {
            startForeground(ID, n, FgsType.types(mic, android.os.Build.VERSION.SDK_INT))
            DeviceChecks.note(this, "check5.serviceMic", if (mic) "started with the mic type" else "no mic grant yet")
        } catch (e: SecurityException) {
            // Android refused the mic type from the background: run without it until the owner opens him.
            startForeground(ID, n, FgsType.types(false, android.os.Build.VERSION.SDK_INT))
            DeviceChecks.note(this, "check5.serviceMic", "refused from the background")
            Taylor.fact(Facts.EARS_LATER)
        }
        if (Taylor.page == null) Taylor.page = PageHost(applicationContext).also { it.webView() }
        val rs = RunState(this)
        rs.wasRunning = true
        val g = Taylor.gate.current()
        rs.handsWasOn = g.hands
        rs.earsWasOn = g.ears
        return START_STICKY
    }

    override fun onDestroy() {
        runCatching { unregisterReceiver(screenOff) }
        Taylor.page?.destroy()
        Taylor.page = null
        super.onDestroy()
    }

    private fun notification(): Notification {
        val open = PendingIntent.getActivity(this, 0, Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val stop = PendingIntent.getService(this, 1, Intent(this, TaylorService::class.java).setAction(ACTION_STOP),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        return Notification.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_stat_taylor)
            .setContentTitle(getString(R.string.app_name))
            .setContentText(getString(R.string.notif_text))
            .setContentIntent(open)
            .setOngoing(true)
            .addAction(Notification.Action.Builder(null, getString(R.string.stop), stop).build())
            .build()
    }

    companion object {
        const val ID = 246
        const val CHANNEL = "taylor"
        const val ACTION_STOP = "app.taylor.STOP"
        const val ACTION_CLOSE = "app.taylor.CLOSE"

        fun channel(ctx: Context) {
            val nm = ctx.getSystemService(NotificationManager::class.java)
            nm.createNotificationChannel(NotificationChannel(CHANNEL, ctx.getString(R.string.channel_name),
                NotificationManager.IMPORTANCE_LOW))
        }

        fun start(ctx: Context) = ctx.startForegroundService(Intent(ctx, TaylorService::class.java))
    }
}

/** specialUse exists from Android 14; below that the service runs untyped, with the mic type when granted. */
object FgsType {
    @android.annotation.SuppressLint("InlinedApi")
    fun types(mic: Boolean, sdk: Int): Int {
        val m = if (mic) ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE else 0
        return if (sdk >= android.os.Build.VERSION_CODES.UPSIDE_DOWN_CAKE) ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE or m else m
    }
}
