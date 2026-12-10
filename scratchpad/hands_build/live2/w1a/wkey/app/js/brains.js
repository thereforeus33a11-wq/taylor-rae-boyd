// The one table of his brains and what they cost. The page, a Node host and serve.py all read it: serve.py takes the
// text between the JSON markers below and parses it, so keep each table plain JSON between them.
// Labels are what the owner sees: never a model id. Prices are USD per 1M tokens (Venice list, 9 Dec).
// extra: top-level request fields this brain needs; venice: venice_parameters it needs; firstTokenMs: how long he
// waits for its first word before the backup answers; older: a brain from before this update (the owner's old pick
// stays, with a note); hidden: never offered in the picker; vision: it reads pictures.
export const BRAINS = /*JSON*/[
  {"id":"deepseek-v4-1-flash-1017-uncensored","label":"Main","in":0.33,"out":1.32,"cacheRead":0.00825,
   "extra":{"reasoning_effort":"none"}},
  {"id":"glm-5-3-flash-uncensored","label":"Backup","in":0.165,"out":0.55,"cacheRead":0.033,
   "venice":{"disable_thinking":true}},
  {"id":"e2ee-deepseek-v4-1-flash-1017-abliterated","label":"Sealed (end-to-end, slower to start)","in":0.375,
   "out":1.50,"cacheRead":0.0075,"extra":{"reasoning_effort":"none"},"firstTokenMs":14000},
  {"id":"e2ee-gemma-4-26b-a4b-uncensored-p","label":"Older main (sealed)","in":0.19,"out":0.88,"older":true},
  {"id":"venice-uncensored-role-play","label":"Older backup","in":0.50,"out":2.00,"older":true},
  {"id":"venice-uncensored-1-2","label":"Alternate (sees pictures)","in":0.20,"out":0.90},
  {"id":"olafangensan-glm-4.7-flash-heretic","label":"Alternate 2","in":0.07,"out":0.40,"cacheRead":0.035},
  {"id":"e2ee-qwen3-vl-30b-a3b-p","label":"Eyes (sealed)","in":0.25,"out":0.90,"vision":true,"hidden":true}
]/*END*/;
// est: a price not yet checked against Venice's own list (the web-search fee was read off a balance gap)
export const OTHER_PRICES = /*JSON*/{"speechPer1MChars":15.0,"transcribePerMin":0.006,"webSearchPerCall":0.01,
  "est":true}/*END*/;

// one brain's entry, or {} for an id that isn't in the table
export const brainOf = (id) => BRAINS.find(b => b.id === id) || {};
