    // ── Her one stream (core/mind), through her door (PersonaMindDoor) ───────────────

    // The keys of the notes her stream's prefix showed, by storage key: a note line of hers under one of them replaces it.
    @Volatile private var streamShownKeys: Set<String> = emptySet()

    // When a beat of her own time was last kept: the moment's "after her last moment", for her stream.
    @Volatile private var streamOwnKeptAt = 0L

    /**
     * Her one stream's stable prefix (§2.4, part 1), in its fixed order
     * ([PersonaPrompts.streamPrefix]): her card, what lies under her, her pictures in words, the
     * app's fixed rules, the rules of her beats, her own time's rules, her notebook, her latest
     * thoughts and how she feels (with dates, never ages, so that it reads the same until it is
     * made again), the pages of her files picked once, and with [withTalk] the recent talk of
     * the chat. Held back on a host's route as her chat prompt holds back: no note, thought or
     * feeling that can be about him, no page about him, and the app's private rows replaced.
     *
     * It seeds her notebook once, as her chat prompt does. It is not her chat prompt and never
     * takes what her ears overheard (her stream hears him itself). The notes it shows are
     * remembered by key, so that a note line of hers in a beat replaces the note it names
     * ([keepOpenFloor]).
     */
    internal suspend fun streamPrefix(
        config: LLMConfig,
        nowMillis: Long,
        withTalk: Boolean = true,
        zone: TimeZone = TimeZone.getDefault()
    ): String {
        seedOnce()
        val owner = ownerName()
        val route = RouteClassifier.personaRoute(config)
        val heldBack = config.holdsBackDetails(route)
        val allPictures = pictures.list()
        // Her stream's prefix, at start and at compaction; held back, none (P1-9's fourth read).
        val ownThoughts = if (heldBack) emptyList() else thoughts.latest(PersonaThoughts.OWN_TIME_BUDGET_CHARS)
        // Her notes with their kind and key, as a moment's page shows them, each dated and not aged.
        val notebook = PersonaNotes.renderKeyed(
            memory.notes(),
            leaveOut = notesLeftOut(heldBack, owner),
            times = PersonaNotes.Times(memory.writtenAt(), nowMillis, datedIn = zone),
            origins = origins()
        )
        streamShownKeys = notebook.shownKeys
        // The recent talk, at her start only; no picture or clip of it, and no age on the app's lines.
        val recent = if (withTalk) memoryManager.episodicMemory.lastRows(STREAM_TALK_ROWS) else emptyList()
        val dialogue = PersonaPrompts.shapeHistory(
            recent.map { it.copy(imageBase64 = null, moreImagesBase64 = emptyList(), audioBase64 = null) },
            holdBackPrivateResults = heldBack
        ).dialogue
        // The pages of her files are picked once, from the recent talk and from what she last thought.
        val lastThoughts = ownThoughts.takeLast(2).joinToString("\n") { it.text }
        val cues = libraryCues(dialogue) +
            listOfNotNull(lastThoughts.takeIf { it.isNotBlank() }?.let { PersonaLibraryText.Cue(it, THOUGHT_CUE_WEIGHT) })
        val life = if (ownLifeIsOn(config)) ownLife.now(config, nowMillis) else null
        val state = memory.ownTime()
        val facts = momentFacts(
            config, state, recent, nowMillis, zone, heldBack, ownPlanWaits = false,
            life = lifeFacts(life, state, emptyList(), nowMillis),
            makesPictures = PersonaSelfPictures.allowed(config) && PersonaSelfPictures.base(allPictures, null) != null
        )
        val ownTimeRules = PersonaOwnTime.momentRules(facts, stream = true) +
            if (ownTimeIsOn(config)) "" else PersonaOwnTime.STREAM_OWN_TIME_OFF
        return PersonaPrompts.streamPrefix(
            card = store.card(),
            ownerName = owner,
            under = underText(config, owner),
            pictures = PersonaPictureRules.captions(allPictures),
            rules = PersonaPrompts.streamAppFacts(
                ownActions = config.personaActionsEnabled,
                rein = config.personaRein,
                makesPictures = facts.makesPictures,
                hostCanRead = !route.isPrivate,
                notesAboutHimHeldBack = heldBack,
                hasNotes = notebook.text.isNotBlank(),
                ageNow = PersonaAge.on(nowMillis)
            ),
            beatRules = PersonaPrompts.beatRules(),
            ownTimeRules = ownTimeRules,
            notes = notebook.text,
            thoughts = PersonaThoughtLines.datedBlock(ownThoughts, zone),
            mood = PersonaMood.datedBlock(memory.mood(), nowMillis, zone, leaveOut = if (heldBack) PersonaMood.aboutHim(owner) else null),
            library = library.excerpt(cues, config.personaLibraryChars, owner, withPagesAboutOwner = !heldBack),
            recentTalk = if (withTalk) PersonaOwnTime.talkBlock(dialogue) else "",
            heldBack = heldBack
        )
    }

    /**
     * The facts of her own time now, one entry each, for a beat of her stream near him or
     * alone, which is told only those that changed ([PersonaOwnTime.momentFactLines] with
     * stream): the clocks, her sleep, when he last wrote (not where his details are held
     * back), her open threads as her prefix showed them, her own life (what she can go do now
     * and his calls on her own that are left), the phone's record of the last day. None while
     * her own time is off. Nothing is taken or kept by reading them.
     */
    internal suspend fun ownTimeFactLines(
        config: LLMConfig,
        nowMillis: Long,
        zone: TimeZone = TimeZone.getDefault()
    ): List<String> {
        if (!ownTimeIsOn(config)) return emptyList()
        val heldBack = config.holdsBackDetails(RouteClassifier.personaRoute(config))
        val state = memory.ownTime()
        val life = if (ownLifeIsOn(config)) ownLife.now(config, nowMillis) else null
        // Her last outing is news until a beat of her own time after it has been kept.
        val since = state.copy(lastAtMillis = maxOf(state.lastAtMillis, streamOwnKeptAt))
        val facts = momentFacts(
            config, state, memoryManager.episodicMemory.lastRows(STREAM_TALK_ROWS), nowMillis, zone, heldBack, ownPlanWaits = false,
            openThreads = PersonaOwnTime.openThreads(memory.notes(), streamShownKeys),
            life = lifeFacts(life, since, emptyList(), nowMillis),
            phoneRecord = phoneRecord.forMoment(heldBack, nowMillis)
        )
        return PersonaOwnTime.momentFactLines(facts, stream = true)
    }

    /**
     * Keeps the open floor of one beat of her stream ([text], [cutOff] its last line half a
     * line), by her own-time rules: it is [PersonaOwnTime.parse], with her own life and the kid
     * check of a moment, and then what a moment of hers keeps after its parse:
     *  - her thoughts, in a beat of her own time ([ownTime]) only: her thoughts with him are
     *    batched by her mind and kept through [keepStreamThoughts], so here they would be kept twice;
     *  - her wonders, a go: that does not count or cannot be read (logged as not started, and
     *    told her as a moment tells it), her notes beside what her prefix did not show her with
     *    her marks, her feelings merged, the outing she started (handed to [goes]) and her sleep.
     * What she wants run comes back: her command (the last `>>`), the lines not run with why,
     * her `next:` as a [NextWish], and her sleep. No time of her own is planned here: her
     * stream's tempo decides the next beat. Her `say:` lines are not in [text]: her mind says
     * them or puts them in the chat.
     *
     * The kid check (§1.4) is the moment's: a beat of her own time after an outing or a look
     * that met a kid drops a line of hers that reads as sexual, counted, until a beat of her own
     * time after it has been kept, and she is told at her next one. Refused while a moment of
     * hers runs (P1-11 makes that impossible with her mind live: a guard).
     */
    internal suspend fun keepOpenFloor(
        text: String,
        cutOff: Boolean,
        ownTime: Boolean,
        nowMillis: Long,
        goes: suspend (PersonaOwnTime.Go) -> Unit = {},
        zone: TimeZone = TimeZone.getDefault()
    ): OpenFloor {
        if (inOwnMoment.get()) return NOTHING_KEPT
        val config = settingsRepository.llmConfig.first()
        val life = if (ownLifeIsOn(config)) ownLife.now(config, nowMillis) else null
        val state = memory.ownTime()
        val after = maxOf(state.lastAtMillis, streamOwnKeptAt)
        val metKid = ownTime && life != null && state.lastOuting?.let { it.endedAt > after && it.metKid } == true
        val moment = PersonaOwnTime.parse(text, cutOff = cutOff, life = life?.runnable, kid = metKid)
        if (moment.kidLinesDropped > 0) ownLife.kidLinesDropped(moment.kidLinesDropped)
        if (ownTime && moment.thoughts.isNotEmpty()) keepThought(moment.thoughts, nowMillis)
        if (moment.wonders.isNotEmpty()) ownLife.wonder(moment.wonders, nowMillis)
        repeat(moment.earlierGoes) { ownLife.notStarted(com.opendroid.ai.core.life.HerLog.NotStarted.SEVERAL) }
        val notRead = moment.outing?.takeUnless { it.runs }
        if (notRead != null) ownLife.notStarted(com.opendroid.ai.core.life.HerLog.NotStarted.NOT_READ)
        val heldBack = config.holdsBackDetails(RouteClassifier.personaRoute(config))
        var notesKept = 0
        if (moment.notes.isNotEmpty()) {
            try {
                // The notes her prefix left out: every one that can be about him. A line under a key it showed replaces that note.
                val unseen = notesLeftOut(heldBack, ownerName())
                val placed = PersonaNotes.besideUnseen(moment.notes, memory.notes(), unseen, shownKeys = streamShownKeys)
                memory.apply(placed)
                val marks = PersonaNotes.marksFor(placed, moment.notes, moment.marks)
                if (marks.isNotEmpty()) memory.updateHow { it + marks }
                notesKept = moment.notes.size
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                Log.w(TAG, "Notes from a beat of hers were not written: ${e.javaClass.simpleName}")
            }
        }
        var feelingsKept = 0
        if (moment.feelings.isNotEmpty()) {
            try {
                memory.updateMood { PersonaMood.merge(it, moment.feelings, nowMillis) }
                feelingsKept = moment.feelings.size
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                Log.w(TAG, "How she feels was not kept from a beat of hers: ${e.javaClass.simpleName}")
            }
        }
        // Only her sleep, what she is told of a go: not read and of lines about a kid not kept: no next moment is planned.
        val asleep = ownTimeLock.withLock {
            val now = memory.ownTime()
            val slept = moment.sleep?.takeIf { now.on && ownTimeIsOn(config) }?.let { ask ->
                PersonaSleep.lieDown(now, ask, moment.sleepText.orEmpty(), nowMillis, zone, PersonaOwnTime.Bounds.of(config), sleepJitter())
            }
            val told = (slept ?: now).let { base ->
                var next = base
                if (moment.outing != null) {
                    next = next.copy(goMissed = notRead?.let { PersonaOwnTime.GoMissed(it.words, com.opendroid.ai.core.life.HerLog.NotStarted.NOT_READ.name) })
                }
                if (ownTime) next = next.copy(kidNotKept = moment.kidLinesDropped)
                if (moment.sleepNotRead) next = next.copy(sleepMoved = PersonaSleep.SleepMoved.NOT_READ, sleepAsked = moment.sleepText.orEmpty())
                next
            }
            if (told != now) memory.saveOwnTime(told)
            slept
        }
        if (ownTime) streamOwnKeptAt = nowMillis
        // Her outing starts once all of that is stored: it runs in her own space, by itself.
        val outing = moment.outing?.takeIf { it.runs }
        if (outing != null) goes(outing)
        return OpenFloor(
            command = moment.command,
            unrun = moment.unrun.map { UnrunCommand(it.command, it.reason.name) },
            next = moment.wish?.let(::nextWishOf),
            nextNotRead = moment.wishText != null && moment.wish == null,
            sleepUntilWall = asleep?.sleepUntil,
            sleepNotRead = moment.sleepNotRead,
            notesKept = notesKept,
            feelingsKept = feelingsKept,
            wondersKept = moment.wonders.size,
            outingStarted = outing != null,
            kidLinesDropped = moment.kidLinesDropped
        )
    }

    /** Keeps her thoughts with him, batched by her stream ([keepOpenFloor] keeps those of her own time). */
    internal suspend fun keepStreamThoughts(text: String, atMillis: Long) = keepThought(text, atMillis)

    /** Until when she sleeps, on the wall clock, while her own time is on and she sleeps; else null. */
    internal suspend fun asleepUntil(): Long? {
        if (!ownTimeIsOn(settingsRepository.llmConfig.first())) return null
        val state = memory.ownTime()
        return state.sleepUntil.takeIf { PersonaSleep.isAsleep(state, clock()) }
    }

