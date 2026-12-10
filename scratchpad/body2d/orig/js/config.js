// The ONE place for his brain's model and sampling, the cost caps, the identity file and the snap words.
// Nothing else in the app hard-codes a model id or a sampling value. The owner's brain choice from settings
// (settings.model) wins over BRAIN.model; everything else comes from here.

export const BRAIN = {
  // from the brain job's RECOMMENDATION.md: Gemma 4 26B A4B Uncensored is the only model that clears 90% of traces
  // passing all five §8.1 checks (97%); the role-play model is the fallback (HTTP error, or no first token in 5 s)
  model: 'e2ee-gemma-4-26b-a4b-uncensored-p',
  fallbackModel: 'venice-uncensored-role-play',
  firstTokenMs: 5000,
  searchModel: 'venice-uncensored-1-2',
  condenseModel: null,                    // null = the same model he thinks with
  sampling: { temperature: 0.9, top_p: 0.95, max_tokens: 500 },
  venice: { include_venice_system_prompt: false, enable_web_search: 'off' },
  extra: {},                              // extra top-level request fields a chosen model needs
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
};

// Free will (the owner's switch, Settings > Switches, off by default): his own moments run freer. These scale his own
// buckets only; the hourly all-calls breaker, the retries and the condensing never change (they guard the owner's
// Venice credit and his honesty checks, not his will).
export const FREE_WILL = Object.freeze({
  spontPerHour: 3, spontPerHourAlone: 3, spontPerDay: 3, eventPerHour: 2, searchPerHour: 2,   // x BUDGET
  followupsUnanswered: 3,                                                                     // absolute
  interval: 0.5, minMin: 3, maxMin: 45, waitFloorMin: 3, unansweredFloorMin: 22.5,           // the scheduler
  mirrorCooldownMin: 15,
});
// the caps in force: free = the owner's Free will switch is on. limits: the base caps (BUDGET, or a test's own)
export function budgetFor(free, limits = BUDGET) {
  if (!free) return limits;
  const F = FREE_WILL;
  return { ...limits,
    spontPerHour: limits.spontPerHour * F.spontPerHour, spontPerHourAlone: limits.spontPerHourAlone * F.spontPerHourAlone,
    spontPerDay: limits.spontPerDay * F.spontPerDay, eventPerHour: limits.eventPerHour * F.eventPerHour,
    searchPerHour: limits.searchPerHour * F.searchPerHour, followupsUnanswered: F.followupsUnanswered };
}

// labels are what the owner sees: neutral names, never a model id
export const MODELS = [
  { id: 'e2ee-gemma-4-26b-a4b-uncensored-p', label: 'Main (private)' },
  { id: 'venice-uncensored-role-play', label: 'Backup' },
  { id: 'venice-uncensored-1-2', label: 'Alternate 1' },
  { id: 'olafangensan-glm-4.7-flash-heretic', label: 'Alternate 2' },
];
export const modelLabel = (id) => (MODELS.find(m => m.id === id) || { label: 'another brain' }).label;

// the build-version fence (serve.py BUILD_ID, the same string): every write to his records and every turn carries it,
// so a tab still running the code from before an update gets the reload answer instead of writing the old shapes
export const BUILD_ID = 'alive2-b';

export const IDENTITY = {
  file: 'persona/Taylor_ID.txt',
  expectedSha256: '8d12d74cf2a51b051f09f221cc7bdfb40d91d7349dce59f060f8f468229114a7',
};

// the snap reflex is retired (D9): a navel touch is a plain poke. Kept so old imports still load.
export const SNAP_WORDS = ['Hey.', "Don't.", 'Nope.', 'Hands.'];

// machinery from the earlier self that stays switched off for him (D3: no amnesia wall)
export const MACHINERY = { wall: false };

// his body shows only with a rig drawn for him (rig/rig.json "subject": "taylor-him"); any other art stays hidden
export const RIG_SUBJECT = 'taylor-him';
