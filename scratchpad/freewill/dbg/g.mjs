import { ownerModel, privateHits, heardModel, privateCheck } from '/home/user/kyoko-agent/taylor/live/js/guards.js';
const d = { them: { name: null, facts: [] }, people: {}, history: [], stats: { lastWords: 'I live in Denver, Colorado', lastHeard: Date.now() } };
const m = ownerModel(d);
console.log(JSON.stringify(m));
console.log(privateHits('Denver', m), privateHits('denver weather', m));
console.log(JSON.stringify(privateCheck('Denver', { memory: d, lastWords: '', lastHeard: 0, now: Date.now() })));
