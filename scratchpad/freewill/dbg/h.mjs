import { setup, houseObj, said, uiOf, searches, settle, sleep } from './harness.mjs';
const t = setup({ house: houseObj({}, 'on'), replies: [
  { text: "<think>weather. easy.</think><do>search: weather Tucson today</do><say>It's 72 and sunny.</say><wait>120</wait>" },
  { text: "<think>let it come back.</think><do>search: weather Tucson today</do><say>Looking now.</say><wait>120</wait>" },
  { text: '<think>there.</think><say>Sunny, they say.</say><wait>120</wait>' }] });
await t.mind.hear("what's the weather in Tucson today?");
console.log('A chats', t.B.chats.length, said(t), t.diary().filter(d=>/cut|claim|violation|ask/.test(d.kind)).map(d=>JSON.stringify(d).slice(0,200)));
const m = setup({ house: houseObj({}, 'on'), replies: [{ text: "<think>pizza. sure.</think><say>Sure, ordering now.</say><wait>60</wait>" },
    { text: "<think>locked. fine.</think><say>Can't buy a thing in here.</say><wait>60</wait>" }] });
await m.mind.hear('order me a pizza');
console.log('M chats', m.B.chats.length, said(m), m.B.chats.length>1 ? m.lastUser(1).slice(-300) : '');
const told = setup({ replies: [{ text: "<think>it's freezing in here, they said. poor thing.</think><say>Get a blanket.</say><wait>60</wait>" }] });
await told.mind.hear("it's freezing in here");
console.log('T chats', told.B.chats.length, told.diary().filter(d=>/cut/.test(d.kind)).map(d=>JSON.stringify(d)));
process.exit(0);
