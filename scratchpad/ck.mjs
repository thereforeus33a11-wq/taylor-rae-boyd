const { CHECKABLE_ASK } = await import(process.argv[2]);
const hits = ['will it rain tomorrow', 'is it gonna snow tonight?', 'any storms this weekend', 'gonna be hot today?', 'tomorrow gonna rain?',
    "what's the score", 'how much is a set of pearl snaps', 'what does it cost', 'what are gas prices like', 'when does the store open',
    'is Walmart open on Sunday', 'what time does it close', 'closes at nine?', 'who won the game',
    'how much is a set of pearl snap buttons','who won the game last night','how much does a new truck cost','what was the final score',
    "what's the score of the Cowboys game", 'is the post office closed today', 'when do they close', 'price of eggs right now?',
    'how much for the boots', 'what time is it in Tokyo', 'how much are tickets', "what’s the score", 'score right now?', 'is the bank open'];
const miss = ['hey', 'I love you', 'are we close', 'open up to me', 'tell me about your day', 'rainy days are nice', 'how are you today',
    'so what did you think of the game','how much do you love me','are you open to that','I love the score of that movie',
    'how much are you into me','when did you know','when do you sleep','what time do you get up','how much is enough','is it okay if you are open to that',
    'what time should we leave', 'how much is too much', 'are you closed off'];
let bad=0;
for (const w of hits) if (!CHECKABLE_ASK.test(w)) { bad++; console.log('MISSED hit:', w); }
for (const w of miss) if (CHECKABLE_ASK.test(w)) { bad++; console.log('FALSE hit:', w, w.match(CHECKABLE_ASK)[0]); }
console.log('bad', bad);
