import * as A from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d/app/js/appearance.js';
const t = [[0, 0, 0, 0, 0]];
const parts = {}; for (const n of ['neck_u','torso_u','hand_u_R','hand_u_L','choker','tee','glove_R','glove_L','jeans','boot_R','boot_L']) parts[n] = { tiles: t };
const art = { parts, items: { choker_plain: { parts: ['choker'], reveals: ['neck_under'] }, tee_erase: { parts: ['tee'], reveals: ['torso_under'] },
 gloves_fingerless: { sides: { R: ['glove_R'], L: ['glove_L'] }, reveals: ['hands_R', 'hands_L'] } },
 under: { neck_under: { parts: ['neck_u'], status: 'passed' }, torso_under: { parts: ['torso_u'], status: 'passed' }, hands_R: { parts: ['hand_u_R'], status: 'passed' }, hands_L: { parts: ['hand_u_L'], status: 'built' } } };
console.log(A.dressLine(A.initial(), art, false));
