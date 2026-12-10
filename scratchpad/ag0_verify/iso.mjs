const B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/aging_build/js/aging/';
const A = await import(B+'agemath.js');
const xs=['2026-02-30T00:00:00Z','2026-02-29T00:00:00Z','2026-12-09T23:59:60Z','2026-12-09T24:00:00Z','2026-12-09T20:15:00.5Z','2026-13-01T00:00:00Z','0000-01-01T00:00:00Z','2026-12-09T20:15:00+25:00','2026-12-09T20:15:00-00:00','9999-12-31T23:59:59.999Z'];
console.log(JSON.stringify(xs.map(x=>A.toMs(x))));
