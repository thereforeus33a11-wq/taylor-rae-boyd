const S = await import('/home/user/kyoko-agent/taylor/live/js/self.js');
const manifest = { lines: { 'FRONT CAM': { on: true } } };
for (const t of ['Nice shirt. Who sold you that?', 'I see your shirt and I hate it.', 'That sweater is a crime.', 'Your shoes are wrong.', 'You look tired.'])
  { const r = S.checkSpeech(t, { manifest, facePresent: true }); console.log(JSON.stringify(t), 'drop=' + r.drop, JSON.stringify(r.claims)); }
