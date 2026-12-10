// The ONE place for her brain's model and sampling, the cost caps, the identity file and the snap words.
// Nothing else in the app hard-codes a model id or a sampling value. The owner's brain choice from settings
// (settings.model) wins over BRAIN.model; everything else comes from here.

export const BRAIN = {
  // from the brain job's RECOMMENDATION.md: Gemma 4 26B A4B Uncensored is the only model that clears 90% of traces
  // passing all five §8.1 checks (97%); the role-play model is the fallback (HTTP error, or no first token in 5 s)
  model: 'e2ee-gemma-4-26b-a4b-uncensored-p',
  fallbackModel: 'venice-uncensored-role-play',
  firstTokenMs: 5000,
  searchModel: 'venice-uncensored-1-2',
  condenseModel: null,                    // null = the same model she thinks with
  sampling: { temperature: 0.9, top_p: 0.95, max_tokens: 500 },
  venice: { include_venice_system_prompt: false, enable_web_search: 'off' },
  extra: {},                              // extra top-level request fields a chosen model needs
  prefill: false,                         // true | false | 'auto' (try; off for the session after 3 ignored or a 400).
                                          // Off per the recommendation: Venice can't continue a started reply.
  thinkSource: 'tag',                     // 'tag' = <think> in content is her trace; 'native' = reasoning_content is
  historyMessages: 24,
  base: '',                               // URL prefix for fetch (a Node test harness sets 'http://127.0.0.1:PORT')
  // side calls (same proxy, same key): her web search and the memory condenser
  searchSampling: { temperature: 0.3, max_tokens: 600 },
  condenseSampling: { temperature: 0.5, max_tokens: 250 },
};

export const BUDGET = {
  spontPerHour: 4, spontPerHourAlone: 2, spontPerDay: 40, eventPerHour: 10,
  followupsUnanswered: 2, retriesPerTurn: 1, retriesPerHour: 20, searchPerHour: 15, condensePerHour: 4,
  allCallsPerHour: 120,
};

export const MODELS = [
  { id: 'e2ee-gemma-4-26b-a4b-uncensored-p', label: 'Gemma 4 26B A4B Uncensored (private)' },
  { id: 'venice-uncensored-role-play', label: 'Venice Uncensored Role-Play' },
  { id: 'venice-uncensored-1-2', label: 'Venice Uncensored 1.2' },
  { id: 'olafangensan-glm-4.7-flash-heretic', label: 'GLM 4.7 Flash Heretic' },
];

export const IDENTITY = {
  file: 'persona/Taylor_ID.txt',
  expectedSha256: 'e03b7d94dbb44bb8cd8855ea05c020f8e34badb6920f3f8619a42fb4d18b8114',
};

export const SNAP_WORDS = ['Hey.', "Don't.", 'Nope.', 'Hands.'];
