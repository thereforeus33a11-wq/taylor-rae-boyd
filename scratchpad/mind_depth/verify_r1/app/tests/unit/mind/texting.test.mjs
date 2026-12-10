// node --test tests/unit/mind/texting.test.mjs -- (MIND1 B5) the typed register on the page: with his voice off his
// lowercase and his "ngl" stand; with it on, the speech pass is as before; the claim, kid and stage cuts fire either way.
import test from 'node:test';
import assert from 'node:assert/strict';
import { setup, settle, houseObj, said } from './harness.mjs';
import { checkSpeech } from '../../../js/self.js';

const off = () => houseObj({ switches: { eyes: 'on', ears: 'on', voice: 'off', mind: 'awake' } });
const speechOf = (t) => t.ui.log.filter(x => x[0] === 'speech').map(x => x[1]);

test('voice off on the page: "ngl that hem is wrong" goes out as he typed it', async () => {
  const t = setup({ house: off(), replies: [{ text: '<think>ugh.</think><say>ngl that hem is wrong</say><wait>60</wait>' }] });
  await t.mind.hear('be honest, is this hem wrong');
  await settle(t);
  assert.ok(speechOf(t).some(s => s.shownAsText === true && s.text === 'ngl that hem is wrong'), JSON.stringify(speechOf(t)));
  assert.equal(t.mind._texting(), true);
});

test('voice on: the same say is respelled as before', async () => {
  const t = setup({ replies: [{ text: '<think>ugh.</think><say>ngl that hem is wrong</say><wait>60</wait>' }] });
  await t.mind.hear('be honest, is this hem wrong');
  await settle(t);
  assert.equal(t.mind._texting(), false);
  const before = checkSpeech('ngl that hem is wrong', { manifest: t.manifest, told: 'be honest, is this hem wrong' }).text;
  assert.deepEqual(said(t), [before]);
});

test('the claim and stage cuts fire in both modes', async () => {
  for (const house of [houseObj(), off()]) {
    const t = setup({ house, replies: [{ text: "<think>hm.</think><say>I can see you smilin' over there.</say><say>*leans back*</say><say>Hot out.</say><wait>60</wait>" }] });
    await t.mind.hear('guess what');
    await settle(t);
    const sp = speechOf(t);
    assert.ok(sp.some(s => s.violations && s.violations.some(v => v.kind === 'claim')), JSON.stringify(sp));
    const out = sp.filter(s => s.spoken !== false || s.shownAsText).map(s => s.text).join(' ');
    assert.doesNotMatch(out, /smilin|leans back/, out);
  }
  for (const texting of [false, true]) {
    const r = checkSpeech("I can see you smilin' over there.", { texting });
    assert.ok(r.violations.some(v => v.kind === 'claim'), String(texting));
  }
});
