
    // ── Her one stream (CONTINUOUS_PLAN Phase 1, docs/her-mind-phase1.md §6) ─────────────────
    //
    // While her mind runs, his voice, his messages and her own time reach her through it, and
    // the forks above hand them over. With it not running (the switch off, her off, the service
    // down) every fork is false and the paths above run as they always did. The mind never takes
    // this loop's lock, never writes its state and is never its current job: what it does
    // through the loop it does through [mindHands], whose paths are the loop's own.

    /** Whether her mind runs now: the service starts it while "Her one stream" is on and she is on. Every fork above asks this. */
    fun mindIsLive(): Boolean = herMind.live

    /** True while something she started in her own time runs by itself: her stream's voice gives way to it too (P1-6). */
    fun herVoiceKeptQuiet(): Boolean = ownTimeActionRunning

    /**
     * Shows her `say:` line while he is away as her own-time lines are shown: the service points
     * it at its notification ([com.opendroid.ai.core.service.OpenDroidService.showCheckInNotification]).
     */
    @Volatile var onTellHimCallback: ((String) -> Unit)? = null

    // Words heard from voices the phone could not be sure were his, or a look's verdict, while
    // her stream had her ears: outside text, held against a command of hers (I3). In memory
    // only, the newest few for a while, and gone when her mind stops.
    private val mindOutside = ArrayDeque<Pair<Long, String>>()

    /**
     * What her ears handed her mind ([com.opendroid.ai.core.life.ears.HerEars.mind]), seen on
     * the way: words of another voice, and transcripts of a voice the phone could not prove his,
     * are kept as outside text for her next command (I3), as their rows were before. Never a
     * word of his proven voice. Called on the ears' threads: it never waits.
     */
    fun mindHeard(p: com.opendroid.ai.core.mind.Percept) {
        val words = when (p) {
            is com.opendroid.ai.core.mind.Percept.OtherVoice -> p.text
            is com.opendroid.ai.core.mind.Percept.HeardChunk ->
                (p.form as? com.opendroid.ai.core.mind.Percept.HeardChunk.Form.Transcript)?.text
                    ?.takeUnless { p.provenHis && p.voice == com.opendroid.ai.core.life.ears.Voice.HIM }
            is com.opendroid.ai.core.mind.Percept.Seen -> p.line
            else -> null
        }?.trim()?.takeIf { it.isNotEmpty() } ?: return
        keepOutside(words)
    }

    private fun keepOutside(words: String) {
        val now = System.currentTimeMillis()
        synchronized(mindOutside) {
            mindOutside.addLast(now to words)
            while (mindOutside.size > MIND_OUTSIDE_KEPT) mindOutside.removeFirst()
        }
    }

    /** The outside words of her stream still held, newest last. */
    private fun mindOutsideText(): List<String> {
        val since = System.currentTimeMillis() - MIND_OUTSIDE_MILLIS
        return synchronized(mindOutside) {
            while (mindOutside.isNotEmpty() && mindOutside.first().first < since) mindOutside.removeFirst()
            mindOutside.map { it.second }
        }
    }

    /** Lets go of the outside words her stream held: her mind stopped. */
    fun mindStopped() {
        synchronized(mindOutside) { mindOutside.clear() }
    }

    /**
     * What her mind does through the loop (§3.12): the **only** place her stream's rows become
     * chat rows, her one command run through the loop's own paths, the rows for her commands that
     * are not run, her line while he is away shown, and his voice pausing her outings.
     */
    val mindHands: com.opendroid.ai.core.mind.MindHands = object : com.opendroid.ai.core.mind.MindHands {

        /**
         * Each row as the chat's record of her stream, in order, under the current chat: his as
         * his messages are (his rows learned as his only where his voice was proven his, as the
         * old talk rows were), hers as her replies are. Rows only from [com.opendroid.ai.core.mind.RecordRow]s.
         */
        override suspend fun record(rows: List<com.opendroid.ai.core.mind.RecordRow>) {
            if (rows.isEmpty()) return
            val sessionId = conversationRepository.ensureCurrentSessionId()
            for (row in rows) {
                val message = mindRow(row)
                conversationRepository.insertMessage(sessionId, message)
                if (row is com.opendroid.ai.core.mind.RecordRow.His && row.provenHis) memoryManager.storeMessage(message, sessionId)
            }
        }

        /**
         * Her one command: from her own time, the path of a moment's command
         * ([startCheckInAction]: her own call, under the loop's lock, nothing read aloud); with
         * him, the path of a reply's command ([runPersonaAction]). Either way it is held against
         * the outside text that was on the phone (I3), and it is planned, reined and approved as
         * every command of hers is. Returns once it is started: the loop runs it.
         */
        override suspend fun herCommand(command: String, ownTime: Boolean, nowMillis: Long) {
            val config = settingsRepository.llmConfig.first()
            val sessionId = conversationRepository.ensureCurrentSessionId()
            val notStarted = com.opendroid.ai.core.persona.PersonaActionRows.notStartedInOwnTime(
                actionsEnabled = config.personaActionsEnabled,
                canStartHere = true
            )
            if (notStarted != null) {
                savePersonaCommandNotRun(command, notStarted, sessionId)
                return
            }
            val recent = conversationRepository.getLastMessages(sessionId, PERSONA_HISTORY_MESSAGES)
            // The app's lines she was shown can quote other people; her own earlier commands are left out.
            val shownAppLines = com.opendroid.ai.core.persona.PersonaPrompts.shapeHistory(
                recent.filterNot { com.opendroid.ai.core.persona.PersonaActions.isHerOwnWordsRow(it.modelBadge) }
            ).deviceActivity
            val outsideText = (
                shownAppLines + memoryManager.recentOutsideText() + ownLife.outsideText(config, nowMillis) +
                    com.opendroid.ai.core.life.ears.EarsPrompt.anotherVoiceWords(recent) + mindOutsideText()
                ).joinToString("\n")
            if (ownTime) {
                ownTimeCommandNote = com.opendroid.ai.core.persona.PersonaActionRows.CommandNote.HANDED_ON
                startCheckInAction(command = command, context = appContext, sessionId = sessionId, outsideText = outsideText)
            } else {
                startStreamCommand(command, sessionId, outsideText)
            }
        }

        /** The rows "not run" for her other command lines, as a reply's and a moment's are written. */
        override suspend fun notRun(lines: List<com.opendroid.ai.core.mind.UnrunCommand>, ownTime: Boolean) {
            if (lines.isEmpty()) return
            val config = settingsRepository.llmConfig.first()
            val sessionId = conversationRepository.ensureCurrentSessionId()
            for (line in lines) {
                // With her own actions switched off, that is the reason, wherever the line stood.
                val reason = if (!config.personaActionsEnabled) {
                    com.opendroid.ai.core.persona.PersonaActionRows.NotRun.ACTIONS_OFF
                } else {
                    com.opendroid.ai.core.persona.PersonaActionRows.NotRun.entries.firstOrNull { it.name == line.why }
                        ?: com.opendroid.ai.core.persona.PersonaActionRows.NotRun.NOT_A_COMMAND
                }
                savePersonaCommandNotRun(line.text, reason, sessionId)
            }
        }

        override fun tellHim(line: String) {
            onTellHimCallback?.invoke(line)
        }

        // A chunk of his talk is a moment of talk, over as it ends: her outings wait for his
        // talk to go quiet from here, and nothing is left going on for ever.
        override fun heTalks(atWall: Long) {
            ownLife.heTalks(atWall)
            ownLife.heTalked(atWall)
        }
    }

    /** One record row as its chat row: his under his "said" badge, hers under her own, at the time it carries. */
    private fun mindRow(row: com.opendroid.ai.core.mind.RecordRow): ChatMessage = when (row) {
        is com.opendroid.ai.core.mind.RecordRow.His -> {
            var text = row.text
            if (row.source == com.opendroid.ai.core.mind.RecordRow.His.Source.TRANSCRIPT &&
                !text.contains(com.opendroid.ai.core.mind.MindRecord.FROM_TRANSCRIPT)
            ) {
                text += " " + com.opendroid.ai.core.mind.MindRecord.FROM_TRANSCRIPT
            }
            if (row.overHerVoice && !text.contains(com.opendroid.ai.core.mind.MindRecord.OVER_HER_VOICE)) {
                text += " " + com.opendroid.ai.core.mind.MindRecord.OVER_HER_VOICE
            }
            ChatMessage(
                id = UUID.randomUUID().toString(),
                text = text,
                sender = ChatMessage.Sender.USER,
                timestamp = row.fromWall,
                modelBadge = com.opendroid.ai.core.persona.PersonaPrompts.OWNER_TALK_BADGE
            )
        }
        is com.opendroid.ai.core.mind.RecordRow.Hers -> ChatMessage(
            id = UUID.randomUUID().toString(),
            text = row.text,
            sender = ChatMessage.Sender.AGENT,
            timestamp = row.atWall,
            modelBadge = com.opendroid.ai.core.persona.PersonaPrompts.replyBadge(sawScreen = false)
        )
    }

    /**
     * Her command from a beat with him, run as a reply's command is ([runPersonaAction]) in a
     * task of the loop's own: under its lock, and as its current job when none of his runs, so
     * that his Stop and his next message reach it. Not started over something of his.
     */
    private fun startStreamCommand(command: String, sessionId: String, outsideText: String) {
        val job = scope.launch {
            try {
                queryMutex.withLock {
                    if (!isFreeForCheckIn()) {
                        savePersonaCommandRow(
                            "${com.opendroid.ai.core.persona.PersonaPrompts.BADGE}'s own command, not run (something else had started first): $command",
                            com.opendroid.ai.core.persona.PersonaActions.COMMAND_BADGE,
                            sessionId
                        )
                        return@withLock
                    }
                    _activeTaskSessionId.value = sessionId
                    runPersonaAction(
                        command = command,
                        context = appContext,
                        sessionId = sessionId,
                        // No picture rides on her stream in Phase 1.
                        screenshotAttached = false,
                        outsideText = outsideText
                    )
                    val after = _agentState.value
                    if (after is AgentState.Thinking || after is AgentState.Speaking) _agentState.value = AgentState.Idle
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                _agentState.value = AgentState.Error(e.localizedMessage ?: "Unknown processing error")
            }
        }
        if (currentJob?.isActive != true) currentJob = job
    }

    /**
     * A segment of his proven voice, heard with the phone unlocked and said to her, while her
     * one stream has her ears (P1-4). It is sorted on the phone first, as his messages are while
     * she talks ([IntentClassifier.shapeWhilePersonaTalks]), and nothing is built before that:
     * talk returns false having built nothing, since his sound is in her window already, as it
     * came. A command or a shortcut goes the way his voice messages go ([submitQuery]): the
     * planner, his approval and the phone's record, unchanged, under the row of his order. While
     * the app waits for an answer of his, what he says goes there, as it did before.
     */
    fun obeyHeard(text: String, aloud: com.opendroid.ai.core.life.ears.HeardAloud, context: Context): Boolean {
        val lastExecuted = _activeTaskSessionId.value?.let { lastExecutedActionsBySession[it] }
        val shape = IntentClassifier.shapeWhilePersonaTalks(
            query = text,
            names = listOf(com.opendroid.ai.core.persona.PersonaPrompts.BADGE),
            multiStep = intentClassifier.classifyComplexity(text) != QueryComplexity.SIMPLE,
            screenshotReachesHer = false,
            lastAction = lastExecuted?.action,
            lastParams = lastExecuted?.params
        )
        val talk = shape == MessageShape.Talk || shape == MessageShape.ScreenTalk
        if (talk && !isWaitingForUserInput) return false
        submitQuery(text, context, explicitSessionId = null, tappedContact = null, aloud = aloud)
        return true
    }

    /**
     * What the ears handed the old talk paths ([talkHeard], [anotherVoiceSaid]) while her mind
     * runs: a percept for it, his words as the phone's transcript or another voice's as such, and
     * no row and no reply (I12). Her ears hand her mind his voice themselves, so this is the
     * guard that keeps those paths from building a turn. False, and nothing done, while her mind
     * does not run (or stopped as this came): the old path then runs as before.
     */
    private fun mindTakesHeard(text: String, aloud: com.opendroid.ai.core.life.ears.HeardAloud, his: Boolean): Boolean {
        if (!mindIsLive()) return false
        val at = com.opendroid.ai.core.voice.VoiceOut.clock()
        val percept = if (his) {
            com.opendroid.ai.core.mind.Percept.HeardChunk(
                fromAt = at,
                toAt = at,
                voice = if (aloud.provenHis) com.opendroid.ai.core.life.ears.Voice.HIM else com.opendroid.ai.core.life.ears.Voice.NOT_ENROLLED,
                form = com.opendroid.ai.core.mind.Percept.HeardChunk.Form.Transcript(
                    text, com.opendroid.ai.core.mind.Percept.HeardChunk.Covers.PHONE_RECOGNISER, at, at, aloud.language
                ),
                provenHis = aloud.provenHis,
                namesHer = aloud.why == com.opendroid.ai.core.life.ears.EarsRouting.Why.NAME
            )
        } else {
            com.opendroid.ai.core.mind.Percept.OtherVoice(at, at, com.opendroid.ai.core.life.ears.Voice.OTHER, text)
        }
        if (!aloud.provenHis || aloud.talkOnly) keepOutside(text)
        return herMind.offer(percept)
    }

    /**
     * Where the old path would make her reply to his message ([executeSimpleQuery]), her mind
     * takes it instead (P1-3): his row is written already, as before, and her mind is told of
     * it ([com.opendroid.ai.core.mind.Percept.Typed]), with the planner's fixed line where the
     * planner made something of it, and only that fact where he said it aloud, since his sound
     * is in her window already. A look's verdict goes with it, as a line. The loop is free again
     * for his next message: her answer comes in her next beat. False while her mind does not run.
     */
    private suspend fun mindTakesReply(
        userMsg: ChatMessage,
        plannerNote: String?,
        plannerRefused: Boolean,
        planBrokeOff: Boolean,
        seen: SeenTurn?
    ): Boolean {
        if (!mindIsLive()) return false
        val config = settingsRepository.llmConfig.first()
        val plannerLine = if (planBrokeOff) {
            com.opendroid.ai.core.persona.PersonaPrompts.PLAN_BROKE_OFF_LINE
        } else {
            com.opendroid.ai.core.persona.PersonaPrompts.plannerLine(plannerNote, plannerRefused, keptOnPhone = config.plannerWordsStayOnPhone())
        }
        val at = com.opendroid.ai.core.voice.VoiceOut.clock()
        val typed = com.opendroid.ai.core.mind.Percept.Typed(
            at = at,
            rowId = userMsg.id,
            text = userMsg.text,
            spoken = userMsg.id in voiceMessageIds,
            withPicture = userMsg.imageBase64 != null,
            plannerLine = plannerLine
        )
        if (!herMind.offer(typed)) return false
        seen?.attachedLine?.let { line ->
            keepOutside(line)
            herMind.offer(com.opendroid.ai.core.mind.Percept.Seen(at, line))
        }
        heardAloud.remove(userMsg.id)
        val state = _agentState.value
        if (state is AgentState.Thinking) _agentState.value = AgentState.Idle
        return true
    }
}
