# Voice: user verdicts (binding)

## Round 7 (A gmod2/VoxCPM2, B mixmod/Chatterbox, C mixmod/Ming): REJECTED
- User: "Those are old lady voices. None of em are for taylor. Need a young adult for the voice."
- Consequences:
  1. Youth is now the first gate: the voice must sound like a young adult woman (about 19-25, target 21).
  2. LLM judge age guesses (25-27 for these) are not trusted over the user's ear. Use a youth meter calibrated so the round-7 voices count as "old".
  3. Heavy processing (WORLD formant/pitch shifts, blends with older sources) likely aged the voices. Start from a source that is already young, and keep later changes light.
  4. The user picks the source timbre by ear from a lineup before any GPU work.
  5. A Southern accent is still wanted, but as a bonus, not a gate.

## Search scope (user, after round 7)
- User: "Also with copyright stuff, most videos, audio, etc isnt copyrighted cus its free online. Like youtube vidoes or other social media sites/apps. So do research, download, cross reference and look around."
- What we do: search widely (YouTube, Vimeo, Internet Archive, Wikimedia Commons, Freesound, podcasts, Emilia-YODAS), download and cross-reference. We use only items whose own page carries a CC-BY, CC0 or public-domain licence. YouTube has a built-in "Creative Commons Attribution" licence and search filter.
- What we told the user: free to watch is not the same as free to use. Default-licence posts on YouTube, TikTok, Instagram and the like are copyrighted by their uploaders. Cloning a private person's voice from them would also use her voice without her consent. So those are out.

## Round 8 lineup sent (6 voices: 01, 04, 05, 06, 09, 10)
- 02/03/07/08 removed by the possible-minor rule (and 08 by weak age evidence). Not re-admitted.
- Waiting on the user's pick by ear.

## User, 8 Dec 2026: re-admit Voice 02 (Southern)
- User's words: "Need that southern voice authentic. It is normal for southern voices to sound younger and thats do to the way they talk all round, cadence, inflection and the way they express themselves. Need the voice ya booted back for use. We can mod it either way if it doesnt fit Taylor as is."
- Decision: Voice 02 (ia_es_ashleyf) is back in as the source. Why the single "possible minor" judge flag is overruled: strong adult evidence (2016 show notes: mother of three, business and non-profit founder), meter model age 24.4 with no minor flag, the screen's own judge call on the same audio said 25-34 / no, and that judge prompt is documented to say yes to almost any 18-24 voice.
- Conditions that still hold:
  (1) She is a named real private person, so the final Taylor voice must pass the distinctness test against her (ECAPA < 0.512, WavLM < 0.960, nearest-person z ≤ 3). Keep her accent, cadence and inflection; change the timbre only as much as needed.
  (2) Adult gate on the BUILT voice: meter young (≥ 6.5), no meter minor flag, model age ≥ 20, and not flagged "could be taken for a minor" by a majority of 3 blind judge calls.
  (3) Light processing only (heavy processing ages the voice). The user listens before anything is trained.
