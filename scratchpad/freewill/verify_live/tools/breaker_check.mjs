// The real Budget from js/self.js: who sees the 'tripped' return when a search is the call that reaches 120?
import { Budget } from '/home/user/kyoko-agent/taylor/live/js/self.js';
import { BUDGET } from '/home/user/kyoko-agent/taylor/live/js/config.js';
const b = new Budget(BUDGET, null, Date.now(), { free: () => true });
const now = Date.now();
for (let i = 0; i < 119; i++) b.take('addressed', now - 1000 * (119 - i));
console.log('take(search) at 119 ->', b.take('search', now));
console.log('take(addressed) right after ->', b.take('addressed', now + 1000), '(no second "tripped" this hour)');
console.log('can(search) ->', b.can('search', now + 2000), '; can(event) ->', b.can('event', now + 2000), '; can(addressed) ->', b.can('addressed', now + 2000));
