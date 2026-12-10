const { wallTrigger, checkSpeech, findClaims } = await import('/home/user/kyoko-agent/taylor/live/js/self.js');
const T = [
 "you were way quieter when i first got you",
 "you're so different from how you were",
 "you weren't like this before",
 "you've gotten so much louder lately",
 "back in the day you were sweet",
 "you didn't use to talk like that",
 "remember last summer?",
 "what happened that night after the fair?",
 "what happened at the lake that weekend?",
 "where were you that whole week?",
 "you never told me what happened in march",
 "remember when we met?",
 "Kiki says you've changed",
 "my brother thinks you've been acting weird",
 "people keep telling me you're not the same",
 "everyone's worried about you",
 "you seem different",
 "you look different today",          // present-tense, should NOT rise? (doc: teasing a quirk / present chatter)
 "you're so pretty today",
 "are you an AI?",
 "i remember the day you were born lol",
];
for (const t of T) { const w = wallTrigger(t); console.log((w.hit ? `${w.kind}/${w.confidence}` : '--').padEnd(22), t); }
console.log('--- speech pass on false hands/money promises');
const man = { lines: { 'FRONT CAM': { on: true }, 'TAP/SWIPE/TYPE': { on: false }, 'APP LAUNCHING': { on: false } } };
for (const s of ["Sure thing, sugar.", "I got ya set for seven.", "I'll remind ye.", "But fine. What's her number?", "fine, but you're pickin' the toppings.", "Done. Alarm's set.", "Texted her for ya.", "I set it for seven.", "Ordered you a pizza.", "It's on its way, hon.", "Alright, signin' ye up now."]) {
  const r = checkSpeech(s, { manifest: man, facePresent: true });
  console.log(r.drop ? 'DROP' : 'pass', s, JSON.stringify(r.claims.map(c => c.key)));
}
