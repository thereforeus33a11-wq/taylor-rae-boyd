    // ── Her one stream ──────────────────────────────────────────────────────────────

    // Her stream's voice and its track while her mind runs; her own voice only (null: her lines go to the queue).
    @Volatile private var herVoiceOut: com.opendroid.ai.core.voice.own.HerVoiceOut? = null
    @Volatile private var herSink: com.opendroid.ai.core.voice.own.AndroidPcmSink? = null
    // Whether her own voice was wanted when her mind started: a change starts her mind again.
    private var mindWithOwnVoice: Boolean? = null
    // What he heard of her last line, and whether her track got the low-latency path: for her "you, now". In memory only.
    @Volatile private var heardUpTo: String? = null
    @Volatile private var voiceLowLatency: Boolean? = null
    // The screen and the lock as the phone's broadcasts say them, for where he is (volatile reads only).
    @Volatile private var screenOnNow = false
    @Volatile private var unlockedNow = false
    private var mindEvents: android.content.BroadcastReceiver? = null

    /**
     * Starts or stops her mind for [config] (design §9): it runs while "Her one stream" is on and
     * she is ([com.opendroid.ai.core.mind.MindSwitch.live]), only once the service is in the
     * foreground, and only where her provider takes her stream (a provider that cannot send it
     * would refuse every beat, and she would be mute; the paths before her stream then run). A
     * change of her own voice starts it again with the voice it now has.
     */
    private suspend fun applyHerMind(config: com.opendroid.ai.data.models.LLMConfig) {
        if (!foregroundStarted) return
        val wanted = com.opendroid.ai.core.mind.MindSwitch.live(config, personaActive) && streamFits(config)
        val ownVoice = ownVoiceFor(config)
        if (wanted && herMind.live && mindWithOwnVoice != ownVoice) stopHerMind()
        when {
            wanted && !herMind.live -> startHerMind(config)
            !wanted && herMind.live -> stopHerMind(switchedOff = true)
            !wanted -> HerClock.streamOn(this, false)
        }
    }

    /** Whether her provider sends her stream's turns (only the OpenAI-compatible one does). */
    private suspend fun streamFits(config: com.opendroid.ai.data.models.LLMConfig): Boolean = try {
        mindDoor.chatProvider(config).takesTurns
    } catch (e: kotlinx.coroutines.CancellationException) {
        throw e
    } catch (e: Exception) {
        android.util.Log.w("OpenDroidService", "Her stream's provider could not be asked: ${e.javaClass.simpleName}")
        false
    }

    private fun ownVoiceFor(config: com.opendroid.ai.data.models.LLMConfig): Boolean =
        config.personaOwnVoice && com.opendroid.ai.core.voice.own.OwnVoice.isBundled(this)

    /**
     * Builds her mind's parts and starts it (design §9): her door and her link, the loop's hands,
     * her own voice out ([com.opendroid.ai.core.voice.own.HerVoiceOut]) where it is on and in this
     * build, which gives way to every line of the app's, to any open recogniser and to her own
     * time's quiet, the queue's voice for a line her own cannot say, the phone as she is told it
     * ([PhoneNowSource]), where he is, what was spent today and her clock. Then her ears hand her
     * mind what they hear. Only after the service is in the foreground.
     */
    private suspend fun startHerMind(config: com.opendroid.ai.data.models.LLMConfig) {
        if (!foregroundStarted || herMind.live) return
        val reflex = com.opendroid.ai.core.mind.Reflex()
        kotlinx.coroutines.withContext(Dispatchers.IO) {
            mindStateFile.whenTalkedOver()?.let { kept ->
                reflex.standing = kept
                reflex.chosen = true
            }
        }
        val now = PhoneNowSource(
            context = this,
            scope = serviceScope,
            mind = herMind,
            reflex = reflex,
            door = mindDoor,
            link = mindLink,
            ears = herEars,
            route = { earsEngines.routes.route },
            fold = foldState,
            talkSpend = talkSpend,
            ledger = ownLedger,
            clock = herClock,
            state = mindStateFile,
            config = { lastConfig ?: config },
            voiceLowLatency = { voiceLowLatency },
            heardUpTo = { heardUpTo },
        )
        kotlinx.coroutines.withContext(Dispatchers.IO) { now.refreshLedger() }
        val ownVoice = ownVoiceFor(config)
        val voice = if (ownVoice) {
            com.opendroid.ai.core.voice.own.HerVoiceOut(
                textToSpeechEngine.ownVoiceForStream().clauseSynth(),
                { openHerSink() },
                floorFree = {
                    !textToSpeechEngine.sayingAppLine.value && !com.opendroid.ai.core.voice.OpenMicrophones.open.value &&
                        !textToSpeechEngine.micHeld.value && !agentLoop.herVoiceKeptQuiet()
                },
                listener = { line, how, heard -> herVoiceEnded(line, how, heard) },
                speed = { com.opendroid.ai.data.models.SpeechTuning.herVoiceSpeed(lastConfig ?: config) },
            )
        } else {
            null
        }
        voice?.let { out -> kotlinx.coroutines.withContext(Dispatchers.Default) { out.open() } }?.let { voiceLowLatency = it.lowLatency }
        herVoiceOut = voice
        mindWithOwnVoice = ownVoice
        // A line of the app's takes its turn: her stream's voice trails off and makes room for it (P1-6).
        textToSpeechEngine.beforeAppLine = { herVoiceOut?.trailOff(com.opendroid.ai.core.voice.own.HerVoiceOut.Ended.YIELDED_TO_THE_APP) }
        // Her say: while he is away is shown as her own-time lines are.
        agentLoop.onTellHimCallback = { line -> showCheckInNotification(applicationContext, line, lastConfig?.checkInShowsText == true) }
        watchPhoneForMind()
        HerClock.streamOn(this, true)
        herMind.start(
            com.opendroid.ai.core.mind.HerMind.Parts(
                door = mindDoor,
                link = mindLink,
                hands = agentLoop.mindHands,
                voice = voice,
                otherVoice = { text -> textToSpeechEngine.speak(text, personaVoice = true) },
                now = now,
                config = { lastConfig ?: config },
                reflex = reflex,
                presence = {
                    com.opendroid.ai.core.mind.HerMind.Presence(
                        chatInFront = com.opendroid.ai.core.life.ears.ChatInFront.now,
                        screenOnUnlocked = screenOnNow && unlockedNow,
                    )
                },
                spentToday = { now.spent() },
                alarm = com.opendroid.ai.core.mind.MindAlarm { atWall -> herClock.arm(atWall) },
            )
        )
        herEars.mind = object : com.opendroid.ai.core.life.ears.MindEars {
            override fun percept(p: com.opendroid.ai.core.mind.Percept): Boolean {
                agentLoop.mindHeard(p)
                return herMind.offer(p)
            }

            override fun speech(speaking: Boolean, at: Long) = herMind.hisVoice(speaking, at)

            override fun talkedOver(acceptedMillis: Long, earbuds: Boolean, bargeIn: Boolean, at: Long) =
                herMind.talkedOver(acceptedMillis, earbuds, bargeIn, at)

            override fun phoneUnlocked(): Boolean = !phoneLocked()
        }
    }

    /**
     * Stops her mind (design §9): her ears go back to the paths before her stream, her mind stops
     * (its voice trails off, the rest of the record is written, her window is zeroed), and her
     * voice's track is let go. [switchedOff] when "Her one stream" or she was switched off: her
     * clock is taken off then too. When the service only goes away, her clock stays set, so that
     * it can start the service again.
     */
    private fun stopHerMind(switchedOff: Boolean = false) {
        if (::herEars.isInitialized) herEars.mind = null
        if (::herMind.isInitialized) herMind.stop()
        agentLoop.mindStopped()
        if (::textToSpeechEngine.isInitialized) textToSpeechEngine.beforeAppLine = null
        unwatchPhoneForMind()
        if (::earsEngines.isInitialized) earsEngines.routes.track(null)
        herVoiceOut?.let { out ->
            herVoiceOut = null
            // Closing joins her voice's threads: not on the main thread.
            kotlin.concurrent.thread(name = "HerVoice-close", isDaemon = true) { runCatching { out.close() } }
        }
        herSink = null
        mindWithOwnVoice = null
        heardUpTo = null
        voiceLowLatency = null
        if (switchedOff) HerClock.streamOn(this, false)
    }

    /** Her voice's track, as it opens: its route is watched by her ears, and a rebuild after a route change is told to her. */
    private fun openHerSink(): com.opendroid.ai.core.voice.own.PcmSink? {
        val sink = com.opendroid.ai.core.voice.own.AndroidPcmSink.open(this) ?: return null
        sink.onRebuilt = { low -> voiceLowLatency = low }
        herSink = sink
        earsEngines.routes.track(object : com.opendroid.ai.core.life.ears.AudioRouteWatcher.Track {
            override val routedDevice: android.media.AudioDeviceInfo? get() = sink.routedDevice

            override fun addOnRoutingChangedListener(listener: android.media.AudioRouting.OnRoutingChangedListener, handler: android.os.Handler?) =
                sink.addOnRoutingChangedListener(listener, handler)

            override fun removeOnRoutingChangedListener(listener: android.media.AudioRouting.OnRoutingChangedListener) =
                sink.removeOnRoutingChangedListener(listener)
        })
        return sink
    }

    /** How a line of her stream ended, as her voice told it: to her mind, and what he heard of it for her "you, now". */
    private fun herVoiceEnded(
        line: com.opendroid.ai.core.voice.own.HerVoice.Line,
        how: com.opendroid.ai.core.voice.own.HerVoiceOut.Ended,
        heard: com.opendroid.ai.core.voice.own.HerVoiceOut.Heard?
    ) {
        val told = com.opendroid.ai.core.mind.MindFacts.spokeAloud(line, how, heard, com.opendroid.ai.core.voice.VoiceOut.clock())
        com.opendroid.ai.core.mind.MindFacts.heardText(line, told.heardChars)?.let { heardUpTo = it }
        herMind.offer(told)
    }

    /** The screen, the lock and the charger, as they change, for her mind: where he is, and the phone's events she is told. */
    private fun watchPhoneForMind() {
        if (mindEvents != null) return
        screenOnNow = com.opendroid.ai.core.life.phone.PhoneState.screenOn(this)
        unlockedNow = com.opendroid.ai.core.life.phone.PhoneState.unlocked(this)
        val receiver = object : android.content.BroadcastReceiver() {
            override fun onReceive(context: Context?, intent: Intent?) {
                val kind = when (intent?.action) {
                    Intent.ACTION_SCREEN_ON -> {
                        screenOnNow = true
                        com.opendroid.ai.core.mind.Percept.PhoneEvent.Kind.SCREEN_ON
                    }
                    Intent.ACTION_SCREEN_OFF -> {
                        screenOnNow = false
                        unlockedNow = false
                        com.opendroid.ai.core.mind.Percept.PhoneEvent.Kind.SCREEN_OFF
                    }
                    Intent.ACTION_USER_PRESENT -> {
                        screenOnNow = true
                        unlockedNow = true
                        com.opendroid.ai.core.mind.Percept.PhoneEvent.Kind.UNLOCKED
                    }
                    Intent.ACTION_POWER_CONNECTED -> com.opendroid.ai.core.mind.Percept.PhoneEvent.Kind.CHARGER_IN
                    Intent.ACTION_POWER_DISCONNECTED -> com.opendroid.ai.core.mind.Percept.PhoneEvent.Kind.CHARGER_OUT
                    else -> return
                }
                herMind.offer(com.opendroid.ai.core.mind.Percept.PhoneEvent(com.opendroid.ai.core.voice.VoiceOut.clock(), kind, ""))
            }
        }
        val filter = android.content.IntentFilter().apply {
            addAction(Intent.ACTION_SCREEN_ON)
            addAction(Intent.ACTION_SCREEN_OFF)
            addAction(Intent.ACTION_USER_PRESENT)
            addAction(Intent.ACTION_POWER_CONNECTED)
            addAction(Intent.ACTION_POWER_DISCONNECTED)
        }
        try {
            androidx.core.content.ContextCompat.registerReceiver(this, receiver, filter, androidx.core.content.ContextCompat.RECEIVER_NOT_EXPORTED)
            mindEvents = receiver
        } catch (e: Exception) {
            android.util.Log.w("OpenDroidService", "The phone's events are not followed for her mind: ${e.javaClass.simpleName}")
        }
    }

    private fun unwatchPhoneForMind() {
        val receiver = mindEvents ?: return
        mindEvents = null
        runCatching { unregisterReceiver(receiver) }
    }

