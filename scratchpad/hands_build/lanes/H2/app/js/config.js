// The ONE place for his brain's model and sampling, the cost caps, the identity file and the snap words.
// Nothing else in the app hard-codes a model id or a sampling value (js/brains.js is the table of brains and prices).
// The owner's brain choice from settings (settings.model) wins over BRAIN.model; everything else comes from here.
import { BRAINS, brainOf } from './brains.js';

export const BRAIN = {
  // the side-by-side test on 9 Dec: his thoughts and texts came out most like him on this one, and it caches; the
  // backup answers a turn when it errors or gives no first token in time (firstTokenMs, or the brain's own in brains.js)
  model: 'deepseek-v4-1-flash-1017-uncensored',
  fallbackModel: 'glm-5-3-flash-uncensored',
  firstTokenMs: 5000,
  searchModel: 'venice-uncensored-1-2',
  condenseModel: null,                    // null = the same model he thinks with
  sampling: { temperature: 0.9, top_p: 0.95, max_tokens: 800 },
  venice: { include_venice_system_prompt: false, enable_web_search: 'off' },
  extra: {},                              // extra top-level request fields every brain gets (each brain's own: brains.js)
  // his thinking tag on the wire (js/wiretag.js): the better brains strip <think> as their own, so it goes out as <mind>
  // and comes back as <think>; inside the app it is <think> everywhere. 'think' or '' = no renaming
  wireTag: 'mind',
  // a brain's own entry in brains.js (its extra fields, venice parameters, first-token wait, prices), or {}
  perModel: (id) => brainOf(id),
  prefill: false,                         // true | false | 'auto' (try; off for the session after 3 ignored or a 400).
                                          // Off per the recommendation: Venice can't continue a started reply.
  thinkSource: 'tag',                     // 'tag' = <think> in content is his trace; 'native' = reasoning_content is
  historyMessages: 24,
  base: '',                               // URL prefix for fetch (a Node test harness sets 'http://127.0.0.1:PORT')
  // side calls (same proxy, same key): his web search and the memory condenser
  searchSampling: { temperature: 0.3, max_tokens: 600 },
  condenseSampling: { temperature: 0.5, max_tokens: 250 },
};

export const BUDGET = {
  spontPerHour: 4, spontPerHourAlone: 2, spontPerDay: 40, eventPerHour: 10,
  followupsUnanswered: 2, retriesPerTurn: 1, retriesPerHour: 20, searchPerHour: 15, condensePerHour: 4,
  allCallsPerHour: 120,
  // his texts to them while the app's closed (the owner's numbers in the house win where they're set), his glances at
  // what they've got on (FIT CHECK), and what his hands do on the phone in an hour
  closedTextsPerDay: 4, closedTextGapMin: 90, glancesPerHour: 6, handsPerHour: 6,
  // (hands slice 1) his own phone: the house defaults. An owner's number in house.hands.caps wins as written; these are
  // what null means. serve.py reads the same numbers from hands/caps.py (a parity test holds the two together). The two
  // add-on fetch numbers are build choices, changed by the owner like any other cap
  screenLooksPerHour: 40, screenLooksPerDay: 240, sessionLooks: 40, sessionMinutes: 15, makePerHour: 10,
  addonFetchesPerHour: 30, addonFetchKB: 64,
};

// Free will (the owner's switch, Settings > Switches, off by default): his own moments run freer. These scale his own
// buckets only; the hourly all-calls breaker, the retries and the condensing never change (they guard the owner's
// Venice credit and his honesty checks, not his will).
export const FREE_WILL = Object.freeze({
  spontPerHour: 3, spontPerHourAlone: 3, spontPerDay: 3, eventPerHour: 2, searchPerHour: 2,   // x BUDGET
  closedTextsPerDay: 2,                                                                       // x BUDGET
  // (hands slice 1) his own phone: 40 -> 60 looks an hour, 240 -> 400 a day, 40 -> 60 looks or 15 -> 25 minutes a
  // session, 10 -> 15 workshop steps an hour; the add-on fetch numbers don't move
  screenLooksPerHour: 1.5, screenLooksPerDay: 5 / 3, sessionLooks: 1.5, sessionMinutes: 5 / 3, makePerHour: 1.5,   // x BUDGET
  followupsUnanswered: 3,                                                                     // absolute
  interval: 0.5, minMin: 3, maxMin: 45, waitFloorMin: 3, unansweredFloorMin: 22.5,           // the scheduler
  mirrorCooldownMin: 15,
});
// (hands slice 1) the numbers of his own phone that Free will raises (the add-on fetch numbers stay as they are)
const SCREEN_SCALED = ['screenLooksPerHour', 'screenLooksPerDay', 'sessionLooks', 'sessionMinutes', 'makePerHour'];
// the caps in force: free = the owner's Free will switch is on. limits: the base caps (BUDGET, or a test's own)
export function budgetFor(free, limits = BUDGET) {
  if (!free) return limits;
  const F = FREE_WILL;
  return { ...limits,
    spontPerHour: limits.spontPerHour * F.spontPerHour, spontPerHourAlone: limits.spontPerHourAlone * F.spontPerHourAlone,
    spontPerDay: limits.spontPerDay * F.spontPerDay, eventPerHour: limits.eventPerHour * F.eventPerHour,
    searchPerHour: limits.searchPerHour * F.searchPerHour, followupsUnanswered: F.followupsUnanswered,
    ...(limits.closedTextsPerDay != null ? { closedTextsPerDay: limits.closedTextsPerDay * F.closedTextsPerDay } : {}),
    ...Object.fromEntries(SCREEN_SCALED.filter(k => limits[k] != null).map(k => [k, Math.round(limits[k] * F[k])])) };
}

// labels are what the owner sees: neutral names, never a model id (the pickable brains, in the table's order)
export const MODELS = BRAINS.filter(b => !b.hidden).map(b => ({ id: b.id, label: b.label }));
export const modelLabel = (id) => (BRAINS.find(m => m.id === id) || { label: 'another brain' }).label;
// the brains that were his main and backup before 9 Dec: an owner's pick of one gets a note in Settings, never a switch
export const OLDER_MODELS = new Set(BRAINS.filter(b => b.older).map(b => b.id));

// the build-version fence (serve.py BUILD_ID, the same string): every write to his records and every turn carries it,
// so a tab still running the code from before an update gets the reload answer instead of writing the old shapes
export const BUILD_ID = 'alive3-a';

export const IDENTITY = {
  file: 'persona/Taylor_ID.txt',
  expectedSha256: 'cf7c7675ebd5d0a9b0dc91b9379d4e39e5958a0b79822dbd4d2d66c11da3d87f',
};

// the snap reflex is retired (D9): a navel touch is a plain poke. Kept so old imports still load.
export const SNAP_WORDS = ['Hey.', "Don't.", 'Nope.', 'Hands.'];

// machinery from the earlier self that stays switched off for him (D3: no amnesia wall)
export const MACHINERY = { wall: false };

// his body shows only with a rig drawn for him (rig/rig.json "subject": "taylor-him"); any other art stays hidden
export const RIG_SUBJECT = 'taylor-him';
