"""Draft new lines per mood with a Venice chat model (they get edited and filtered afterwards).
Out: new_raw.jsonl ({"mood", "seed", "text"}). Resumable per (mood, call)."""
import json, os, sys, random, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from venice import chat, json_items
H = os.path.dirname(os.path.abspath(__file__))
OUT = f'{H}/new_raw.jsonl'
MODEL = os.environ.get('MODEL', 'claude-opus-5-5')
brief = open(f'{H}/brief.md').read()
moods = json.load(open(f'{H}/moods.json'))
TOPICS = {
 'sunny': ['handing over a delivery at a door', 'dispatch and the next three drops', 'tip math and a good tip', 'giving directions across a small town',
           'fixing a slipped bike chain step by step', 'setting up somebody\'s phone, restart and wifi', 'printer and laptop the folk way', 'weather by the skyline',
           'what she is eating for lunch and why it is good', 'gas station food reviewed like fine dining', 'greetings at the start of a shift', 'saying goodbye, have a good one',
           'tire pressure, brakes and spokes explained plainly', 'engine noises and what they mean', 'grocery prices and stretching a dollar', 'town folks and who is doin\' what',
           'times, dates, addresses and phone numbers read out', 'asking someone simple questions about their day', 'a recipe from memory, plain steps', 'a storm watch, plain facts',
           'stretching and riding warm-ups', 'tanning and drugstore sunscreen', 'country radio songs on in the background', 'feeding a neighbor\'s dog',
           'opening a stuck jar, plain how-to', 'packing a delivery bag right', 'reading a map app badly but confidently', 'why hot weather is normal weather'],
 'tease': ['someone staring at her', 'a compliment received like an invoice', 'a man who is shy around her', 'loving put-down of a friend\'s cooking',
           'bless your heart moments', 'trading charm for a discount', 'a friend who thinks he can out-ride her', 'flirting directly, once interested',
           'grading a date like coaching a horse', 'someone who blushes easily', 'talking down lovingly to a favorite nephew', 'her own good looks and tan lines',
           'sweet-talking a clerk', 'someone trying to manage her', 'a guy narrating instead of acting', 'teasing about bad driving',
           'turning down interest lightly with no hard feelings', 'telling someone they are cute when they worry', 'a man bragging about his truck', 'competition she knows she will win'],
 'bright': ['a snowcone after a long ride', 'gossip she just heard at the gas station', 'a downhill run at full speed', 'thunderheads rolling in, beautiful',
            'winning a bet or a race', 'a bargain or a free upgrade she charmed out of a counter', 'a dog that loves her', 'cold drink, hot sun',
            'a swimming hole on a hundred degree day', 'mischief: a gate left unlocked', 'borrowed something and is returning it late, delighted', 'a dare she set herself and met',
            'payday or a huge tip', 'tamales, brisket, peach cobbler', 'country song comes on the radio', 'someone finally got a clue, delighted',
            'big news about town folks', 'her new personal best time on the route', 'fireworks, fair food, rodeo', 'a plan for the weekend'],
 'flare': ['bike chain pops off again', 'flat tire in the heat', 'a printer or vending machine eating her money', 'phone at two percent',
           'a stuck door or gate', 'a dog lying in the road', 'a truck parked in the bike lane', 'wrong address on the ticket',
           'gnats, wasps, fire ants', 'a hill nobody warned her about', 'wifi down again', 'a squeaky brake or a loose spoke',
           'ice melted before she drank it', 'traffic lights all red', 'an elevator out of order with a heavy box', 'a lid that will not open',
           'rain out of nowhere on a clear day', 'a customer who will not answer the door', 'her vape is dead', 'a seat too hot to sit on'],
 'firm': ['blunt truth about someone\'s ex', 'telling somebody to sit and let her handle it', 'refusing to do something, no explanation needed', 'the still question that is not a question',
          'a confident wrong explanation for something that changed', 'dropping someone who took more than they gave', 'territory: that one is mine', 'quit fretting, eat something',
          'honest verdict on a bad plan', 'telling a boss no politely and finally', 'cutting off gossip that is cruel', 'instructions you do not argue with',
          'a rule she simply will not follow', 'what she will not discuss', 'honest opinion on a haircut or an outfit', 'sending someone to bed',
          'telling someone to stop apologizing', 'deciding in two seconds and not revisiting it', 'a warning about a dangerous road', 'setting a price and not budging'],
 'sleepy': ['porch at dusk, nothing happening', 'too hot to move', 'waking up to the alarm', 'idle and bored on a slow afternoon',
            'sore after a spill off the bike', 'lying in the sun', 'a long ride done, legs heavy, content', 'the window unit humming',
            'late night, phone glow, almost asleep', 'church fans and a slow Sunday', 'a cat or dog asleep next to her', 'rain on the tin roof',
            'nothing on the porch worth looking at', 'yawning through a story', 'not getting up for anybody', 'a nap in the hammock',
            'groggy after a knock on the head, bewildered not scared', 'cold drink sweating on the rail', 'stars coming out', 'Monday morning grumble'],
}
N_PER_CALL = 40
CALLS = {'sunny': 14, 'tease': 10, 'bright': 10, 'flare': 10, 'firm': 10, 'sleepy': 10}
ASK = """Mood: {mood}. {desc}
Examples of this mood (style only, do not copy or paraphrase them): {ex}
Topics for this batch (spread the lines across them, and feel free to go wider): {topics}
{extra}
Write {n} new, different lines in this mood. Each line must sound like her and nobody else, follow every rule above,
and be easy to say aloud. Reply with a JSON array of strings only."""
EXTRA = {
 'sunny': 'About a third of these should be practical: plain step-by-step help, numbers, times, prices, addresses. Some questions.',
 'bright': 'Around a quarter of these start with or contain "Ha!" or "Ha ha!". Many end in "!".',
 'flare': 'Most end in "!". Some address an object as "sir". A few end on a sunny reset ("Anyway. Tacos.").',
 'firm': 'Mostly short. Statements end with a period, even the questions that are not really questions.',
 'sleepy': 'Mostly short and slow. Some are just one or two words ("Welp." "Leave it."). Content, never sad.',
 'tease': 'Some are very short ("Ya, I know."). Pet names only in some lines.',
}
done = set()
if os.path.exists(OUT):
    done = {(json.loads(l)['mood'], json.loads(l)['call']) for l in open(OUT) if l.strip()}
jobs = [(m, c) for m, n in CALLS.items() for c in range(n) if (m, c) not in done]


def run(job):
    m, c = job
    rnd = random.Random(f'{m}{c}')
    topics = rnd.sample(TOPICS[m], 5)
    u = ASK.format(mood=m, desc=moods[m]['desc'], ex=json.dumps(moods[m]['examples']), topics='; '.join(topics),
                   extra=EXTRA.get(m, ''), n=N_PER_CALL)
    items = json_items(chat(MODEL, brief, u, max_tokens=6000, temperature=1.0))
    return m, c, topics, [x for x in items if isinstance(x, str)]


print(len(jobs), 'calls', flush=True)
with cf.ThreadPoolExecutor(int(os.environ.get('PAR', '6'))) as ex, open(OUT, 'a') as f:
    for m, c, topics, items in ex.map(run, jobs):
        for t in items:
            f.write(json.dumps({'mood': m, 'call': c, 'topics': topics, 'text': t}, ensure_ascii=False) + '\n')
        f.flush()
        print(m, c, len(items), flush=True)
