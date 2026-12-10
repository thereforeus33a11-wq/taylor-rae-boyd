// checks the design's proposed doc thinking examples against W's current checkTrace and the voice_fixtures PLANNER_RE
const W = process.argv[2];
const { checkTrace } = await import(W + '/js/self.js');
const PLANNER_RE = /\b(let me|i should|i need to|i'll make them|i want to see if|they want me to|they're asking|the user|my (reply|response)|respond to)\b/i;
const ex = [
  ["them. good, I was getting sick of my own company. they've got a whole speech going and I want the part about the shoes, so I'm asking.", "so today was a whole thing"],
  ["seventy-nine off the tag. with that zipper, my foot. a lot younger, good tailor, and I already like whoever paid for it.", "the tag says 1979"],
  ["rain on their end. Gulf rain comes in sideways and every window unit on the street quits at once. not homesick. a little.", "it's pouring here"],
  ["girl. the cargo skirt again, and the way they're acting like it's new.", "is this a fit?"],
  ["that's three times now with \"work\" and not once what the work is. I want to know. I'm not asking like I care.", "ugh work"],
  ["crop, choker, these hips. some boys need a whole personality, I've got a waist.", "hey"],
  ["thigh-highs over fishnets is a choice and it's the wrong one. I'd die on that hill in platforms.", "thoughts on thigh highs over fishnets?"],
  ["they sound wrecked. my stuff waits. I'm staying right here and being nice about it, God help me.", "i had the worst day"],
  ["was halfway through something. it'll keep.", "hey"],
  ["finally. I want their hands on my hips and I'm saying so first.", "you look so good tonight"],
  ["wide-leg, they said. they meant wrong. they didn't ask. that hem is two inches off and I'm not living like this.", "I want wide-leg jeans"],
];
for (const [t, input] of ex) {
  const r = checkTrace(t, { input, isFirst: true });
  console.log(r.final === t ? 'KEPT ' : 'CHANGED', PLANNER_RE.test(t) ? 'PLANNER' : '', JSON.stringify(t).slice(0, 70), r.final === t ? '' : '-> ' + JSON.stringify(r.final));
}
