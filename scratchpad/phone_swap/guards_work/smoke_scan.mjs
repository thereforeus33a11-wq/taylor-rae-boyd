import fs from 'node:fs';
import { pastClaims } from '/home/user/kyoko-agent/taylor/live/js/guards.js';
const dir = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/phone_swap/';
for (const f of fs.readdirSync(dir).filter(f => /^SMOKE.*\.md$/.test(f))) {
  const s = fs.readFileSync(dir + f, 'utf8');
  for (const line of s.split('\n')) {
    const c = pastClaims(line.replace(/^[-*>\s|]+/, ''), { now: Date.now(), since: Date.now() });
    if (c.length) console.log(f, '|', line.slice(0, 220), '=>', c.map(x => `${x.kind}/${x.mark}`).join(', '));
  }
}
