import { setup, houseObj, said, uiOf, searches, settle, sleep } from './harness.mjs';
for (const will of ['on','off']) {
const t = setup({ house: houseObj({}, will), replies: [
  { text: "<think>easy one, I know this cold.</think><do>search: weather Tucson today</do><say>It's 72 and sunny.</say><wait>120</wait>" },
  { text: "<think>let it come back first.</think><do>search: weather Tucson today</do><say>Looking now.</say><wait>120</wait>" },
  { text: '<think>there.</think><say>Sunny, they say.</say><wait>120</wait>' }] });
await t.mind.hear("what's the weather in Tucson today?");
await sleep(20);
console.log(will, 'chats', t.B.chats.length, said(t), t.diary().filter(d=>/cut|claim|violation|ask/.test(d.kind)).map(d=>JSON.stringify(d).slice(0,160)), t.B.chats.length>1 && t.lastUser(1).slice(-160), searches(t).length);
}
const told = setup({ replies: [{ text: "<think>cold over there, poor thing. it's freezing in here, they say.</think><say>Get a blanket.</say><wait>60</wait>" }] });
await told.mind.hear("it's freezing in here");
console.log('T chats', told.B.chats.length, told.diary().filter(d=>/cut/.test(d.kind)).map(d=>JSON.stringify(d)));
const q = setup({ replies: [{ text: '<think></think><wait>60</wait>' }, { text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }] });
await q.mind.hear('so what about the game');
console.log('Q off chats', q.B.chats.length);
const q2 = setup({ house: houseObj({}, 'on'), replies: [{ text: '<think></think>' }, { text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }] });
await q2.mind.hear('so what about the game');
console.log('Q2 on chats', q2.B.chats.length, uiOf(q2,'quiet').length);
const q3 = setup({ replies: [{ text: '<think></think>' }, { text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }] });
await q3.mind.hear('so what about the game');
console.log('Q3 off chats', q3.B.chats.length, uiOf(q3,'quiet').length);
process.exit(0);
