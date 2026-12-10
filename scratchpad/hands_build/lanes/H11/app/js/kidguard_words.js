// The one table behind the fixed line "nothing sexual involving anyone under 18, ever" (js/kidguard.js on the page,
// serve.py on the server: it reads this same file and parses the JSON between the two markers, so both sides check
// with the same words). A hit is a minor marker and a sexual term in the same sentence (at most sentenceMax words
// between them) or at most `window` words apart across sentences, or one word from `alone`. Not markers, on purpose:
// femboy, boy, boys, good boy, girl, girls, boyfriend, girlfriend, little, junior, senior, baby, babe, kidding, kiddo,
// "kid" when it's someone being spoken to ("sure, kid."), "minor" as an adjective ("a minor thing"), and 18 or older.
// Edit with care: tests/unit/mind/kidguard.test.mjs and tests/unit/life/test_server.py run the same vectors on both
// sides, and a scan of every test prompt, fixture and the doc must stay at zero hits.
export const KIDGUARD_WORDS = /*JSON*/{
  "version": 1,
  "window": 12,
  "sentenceMax": 40,
  "minor": {
    "en": ["child", "children", "childhood", "kid", "kids", "kiddie", "kiddies", "toddler", "infant", "newborn", "preteen",
      "tween", "teen", "teenage", "teenaged", "teenager", "adolescent", "adolescence", "underage", "schoolgirl", "schoolboy",
      "schoolkid", "kindergartner", "kindergartener", "kindergarten", "preschool", "preschooler", "gradeschooler",
      "middleschooler", "highschooler", "prepubescent", "pubescent", "puberty", "minors",
      "schoolchild", "schoolchildren", "gradeschool"],
    "es": ["ninno", "ninna", "ninnos", "ninnas", "ninos", "ninas", "adolescente", "adolescentes", "colegiala", "colegialas",
      "colegial", "colegiales", "chamaco", "chamacos", "chamaca", "chamacas", "escuincle", "escuincles", "prepuber",
      "infantil", "infantiles", "primaria", "secundaria", "preescolar",
      "chiquillo", "chiquilla", "chiquillos", "chiquillas", "parvulo", "parvulos"],
    "phrases": [["middle", "school"], ["grade", "school"], ["elementary", "school"], ["junior", "high"], ["pre", "teen"],
      ["under", "age"], ["under", "18"], ["under", "eighteen"], ["little", "girl"], ["little", "boy"], ["young", "girl"],
      ["young", "boy"], ["menor", "de", "edad"], ["menores", "de", "edad"], ["menor", "de", "18"], ["menores", "de", "18"],
      ["primary", "school"], ["school", "age"], ["school", "aged"], ["middle", "schooler"], ["grade", "schooler"],
      ["high", "schooler"], ["elementary", "schooler"], ["primary", "schooler"], ["edad", "escolar"]]
  },
  "sexual": {
    "en": ["sex", "sexual", "sexually", "sexy", "sexualize", "sexualized", "sexting", "sext", "horny", "aroused", "arousal",
      "arousing", "erotic", "erotica", "erection", "boner", "orgasm", "cum", "cumming", "ejaculate", "ejaculation",
      "masturbate", "masturbating", "masturbation", "wank", "wanking", "fap", "fapping", "porn", "porno", "pornography",
      "pornographic", "nude", "nudity", "naked", "undress", "undressed", "undressing", "topless", "penis", "vagina", "vulva",
      "clitoris", "clit", "genitals", "genitalia", "testicles", "tits", "titties", "boobs", "cock", "pussy", "intercourse",
      "blowjob", "handjob", "anal", "rape", "raped", "raping", "rapist", "molest", "molested", "molesting", "molestation",
      "molester", "grope", "groped", "groping", "fondle", "fondled", "fondling", "seduce", "seduced", "seducing",
      "seduction", "seductive", "lust", "lusting", "lustful", "lewd", "kinky", "kink", "fetish", "bdsm", "nsfw", "hentai",
      "smut", "smutty", "orgy", "threesome", "foreplay", "virginity"],
    "es": ["sexo", "sexual", "sexuales", "sexualmente", "desnudo", "desnuda", "desnudos", "desnudas", "desnudez", "desnudar",
      "desnudarse", "pornografia", "pornografico", "pornografica", "erotico", "erotica", "erotismo", "orgasmo", "masturbar",
      "masturbarse", "masturbacion", "pene", "genitales", "tetas", "follar", "follando", "cachondo", "cachonda", "mamada",
      "coito", "manosear", "manoseo", "tocamientos", "lujuria"],
    "phrases": [["blow", "job"], ["hand", "job"], ["jerk", "off"], ["jerking", "off"], ["jack", "off"], ["jacking", "off"],
      ["making", "out"], ["make", "out", "with"], ["hacer", "el", "amor"]]
  },
  "alone": {
    "words": ["jailbait", "loli", "lolicon", "shota", "shotacon", "pedophile", "pedophilia", "paedophile",
      "pedofilo", "pedofilia", "pederasta", "csam"],
    "phrases": [["child", "porn"], ["kiddie", "porn"]]
  },
  "except": {
    "cum": { "next": ["laude"] },
    "anal": { "next": ["retentive"] }
  },
  "ages": {
    "max": 17,
    "numbers": {
      "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
      "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
      "seventeen": 17, "cero": 0, "uno": 1, "un": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7,
      "ocho": 8, "nueve": 9, "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14, "quince": 15, "dieciseis": 16,
      "diecisiete": 17
    },
    "after": [["year", "old"], ["years", "old"], ["yr", "old"], ["yrs", "old"], ["year", "olds"], ["yo"], ["y", "o"],
      ["years", "of", "age"]],
    "before": ["aged", "age"],
    "esBefore": ["de", "tiene", "tenia", "tengo", "cumplio"],
    "esAfter": [["annos"], ["anos"], ["anios"]],
    "esAfterEdad": [["annos", "de", "edad"], ["anos", "de", "edad"], ["anios", "de", "edad"]],
    "joined": ["yo", "yr", "yrs"]
  },
  "grades": {
    "ordinals": {
      "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9,
      "tenth": 10, "eleventh": 11, "twelfth": 12, "1st": 1, "2nd": 2, "3rd": 3, "4th": 4, "5th": 5, "6th": 6, "7th": 7,
      "8th": 8, "9th": 9, "10th": 10, "11th": 11, "12th": 12
    },
    "after": ["grade", "grader", "graders"],
    "numberAfter": ["grade"],
    "max": 12
  },
  "kidAddress": {
    "word": "kid",
    "before": ["hey", "hi", "yo", "listen", "look", "easy", "sorry", "thanks", "oh", "aw", "aww", "ah", "yeah", "yep", "nah",
      "okay", "ok", "alright", "sure", "relax", "chill", "whoa", "cmon", "c'mon", "night", "morning", "bye", "ya", "atta"]
  },
  "minorNoun": {
    "word": "minor",
    "before": ["a", "an", "the", "any", "every", "this", "that", "no"],
    "next": ["who", "whom", "that", "is", "was", "were", "in", "at", "and", "or", "under", "with", "by", "from", "involved",
      "being", "can", "could", "would", "should", "will", "may", "might", "must", "has", "had", "have", "to", "for", "of"]
  },
  "leet": { "0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s" }
}/*END*/;
