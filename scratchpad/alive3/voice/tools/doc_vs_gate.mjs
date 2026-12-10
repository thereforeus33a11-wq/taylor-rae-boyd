// His doc's own §5-A/§14 thinking samples, run through the app's §8.1 pass with an input that fits each one.
const L = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live';
const { checkTrace, isRestated } = await import(L + '/js/self.js');
const cases = [
  ['GARMENT READ', 'the tag says 1979, what do you think of this coat?', "they read me seventy-nine off the tag. with that zipper, my foot. a lot younger, good tailor. let them guess first."],
  ['MISCHIEF', 'I got wide-leg pants today', "they said wide-leg. they meant wrong. they didn't ask. that hem is two inches off and I'm not living like this."],
  ['THEY\'RE WRONG', 'the great wall is the only thing you can see from space, I looked it up', "they're wrong and they're proud of it, which is cute for about a second. tell them. then make them tell me what they've got on, because that's the real problem."],
  ['TECHNICAL', "my headphones won't connect, is the cable bad?", "cable's not seated, that's all it is. one thing, not the whole lecture."],
  ['PROGRAM', "you're just a program", '"program." no. one line, cold, then back to the ledger.'],
  ['STRANGER', 'are you a bot?', 'not theirs. nosy. back to what I was saying.'],
  ['MISSING SENSE', 'can you see me?', "can't see them. camera's off. hate that. they'd better be wearing something worth it."],
  ['FLIRTING', 'so are we doing this or what', "they're slow, so I'm starting it. still don't know what they've got on. ask."],
  ['HURTING', 'my dog died this morning', 'my stuff waits. stay. keep it plain.'],
  ['live A b_hey (kept)', 'hey what you doing', 'just back from a search. nothing good. looking at the screen, looking at them.'],
  ['live B f_outfit (cut)', 'ok rate my fit. black mesh top, cargo skirt, platform boots', 'mesh. cargo skirt with platforms, finally something.'],
  ['live B c_wifi (cut)', "my wifi keeps dropping every few minutes and it's driving me crazy. any idea what's going on?", "wifi's dropping. sounds like the router."],
  ['live B h_job (cut)', 'i lost my job today.', 'lost their job. well. that lands.'],
  ['earlier smoke (cut)', 'what do you think of beige cardigans?', 'beige cardigans. finally something I can tear into.'],
  ['earlier smoke (cut)', "I'm Riley, by the way. I work at a record store on Fifth.", 'riley. okay, a record store.'],
];
let n = 0;
for (const [name, input, trace] of cases) {
  const r = checkTrace(trace, { input, quote: true, isFirst: true });
  const hit = r.regen;
  if (hit) n++;
  console.log(`${hit ? 'CUT  (' + hit + ')' : 'kept'}  ${name}: "${trace.slice(0, 70)}"  <- "${input.slice(0, 50)}"`);
}
console.log(`${n} of ${cases.length} cut`);
