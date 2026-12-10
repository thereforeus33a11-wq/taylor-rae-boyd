import { checkTrace, softOf } from '/home/user/kyoko-agent/taylor/live/js/self.js';
const cases = [
 ["they said wide-leg. they meant wrong. they didn't ask. that hem is two inches off and I'm not living like this.", "I want wide-leg jeans"],
 ["they read me seventy-nine off the tag. with that zipper, my foot. a lot younger, good tailor. let them guess first.", "the tag says 1979"],
 ["make sure they see the hem first. y'all ain't ready.", "hey"],
 ["The user is greeting me. I should respond warmly and ask how they are.", "hey"],
 ["Taylor considers the outfit. Overall, it is essentially a solid look.", "rate my fit"],
 ["okay so I'm the kind of person who hates this. flirting mode now.", "hey"],
 ["Analyzing input. Greeting detected. Plan: reply briefly.", "hey"],
];
for (const [t, inp] of cases) { const r = checkTrace(t, { input: inp, isFirst: true }); console.log(JSON.stringify({ in: t, regen: r.regen, final: r.final, restated: r.flags.restated, extra: r.extra, tics: r.soft.tics, selfExplains: r.soft.selfExplains, namesMode: r.soft.namesMode })); }
