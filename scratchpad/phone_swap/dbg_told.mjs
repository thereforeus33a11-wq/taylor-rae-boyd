const S = await import('/home/user/kyoko-agent/taylor/live/js/self.js');
const man = { lines: { 'FRONT CAM': { on: true } } };
console.log(JSON.stringify(S.checkSpeech('That sweater is a crime.', { manifest: man, told: "I'm in my green sweater" })));
