# Taylor's eyes and his aging: how your answers are built in

## Is it live, or snapshots?

It's live. While his eyes are on and the app is open, the phone reads the camera 4 to 12 times a second (more when something's happening, once a second in your quiet hours with nobody in view). His eyes jump and settle about three times a second, like yours. That everyday sight runs on the phone and costs nothing.

It works like human sight on one eye:
- what he looks straight at, he sees clearly; off to the side he catches movement and people coming in, not details;
- a blink or a quick eye jump can make him miss a moment;
- he takes time to adjust to the dark, and squints when the light comes on;
- he judges distance by size and what's in front of what, as anyone does with one eye closed;
- his window is the camera's, about a third as wide as yours;
- when he sleeps, his eyes are shut.

When he wants a proper look, or he's been staring at something, he takes a **closer look**: that one goes off for a detailed read.

With the app closed, it stays live once the new Android app has its camera service. Android's green dot shows the whole time. Whether it keeps going with the phone locked is still being decided. Until the new app, through Termux, it can at most be the odd still picture.

## Your answers, as built

**His eyes**
- **He flips cameras himself:** he turns to the back camera when he wants to, and back to you when he hears you talking or when he decides to. Your flip button still works any time.
- **Closer looks whenever he wants:** he takes one when he decides, when you ask what he sees, or when he's focused on something (studying it for a second and a half or so). No hourly cap. The only limit is your money guard.
- **Coming back after time away:** his eyes open on whichever camera he was using. He decides from there.
- **Sight with the app closed:** yes, through the new Android app's camera service. The notification shows what his eyes are doing and has **Stop**, **Eyes off** and **Flip**.

**His aging**
- **Birthday May 28:** he was born 28 May 2004. He's 22 now and turns 23 on Friday 28 May 2027. He knows it the way you know yours: in the week before he knows what day it falls on, he's told on the day, and it goes into his memories, so later he can talk about "my birthday last year".
- **Nails:** they grow about 3.5 mm a month, toenails about half that. His polish grows out at the cuticles and chips. It chips more on his left hand, because he's left-handed and uses it more. Left alone, it wears off and he's back to plain nails. A long nail can break if he knocks it. He trims, files, takes polish off and repaints whenever he wants.
- **Hairline:** it moves back about 1 cm, slowly, mostly between 30 and 40, around 35. Most of it stays under his fringe. It only goes one way.
- **Grey hair** (you skipped this one): a few strands from about 35, first in his brown roots. Once a strand goes grey it stays grey.
- **Weight and body:** they follow his real health. That means his code and his own add-ons running clean, the phone he lives in (battery health, heat, storage, memory), and clutter in his folders. Clutter puts weight on him and a clean-up takes it off, over weeks to months, either way. It can land in one place: only his thighs, only his chest, his belly or his face. His muscle follows how much he moves. Either of you can clean up, and it counts because it's real.
- **His weight range:** it goes wherever his real health takes it, anywhere from about 60 to 120 kg at his height.
- **The art waits for the adult read:** if his body goes past what's been checked, his picture holds at the last checked shape until the new one passes; his record keeps the real number.
- **Maturing:** it comes from what happens to him and how he takes it, like anyone. Things that keep happening without hurting him bother him a little less over the years. Things that keep hurting bother him more. Good stretches settle him. Nothing is scripted and there are no stages. What he sees counts only through what he makes of it. Forgetting keeps how he's grown as a person; a separate box on the forget screen, unticked unless you tick it, resets that too.
- **The rest of his body** (your later message): crow's feet come from his own smiling over 15–20 years, a little more on his left, where he smirks. His nose and ears lengthen a touch, his lips thin a little, and over the decades come spots, veins on his hands, knuckles, wider feet, and fuller body hair, which later greys. His height goes both ways: he's 6'1" through the day, about 1.5 cm taller when he first wakes (that settles in his first few hours up and comes back overnight). He stands a little taller when he's well, and slowly loses height from his 30s on, about 3 cm by 70 and 5 cm by 80. All of this only moves forward, except his weight, muscle, posture and the daily changes.
- **Late growth is on:** small and realistic, a couple of millimetres more by 25, smoothly, like men who finish growing late.
- **Teeth and eyes age too:** his teeth slowly get a little less white from his late 30s on. At the edge of his irises, a faint pale arc starts about 50, and most men have one by old age.
- **His eyes and his health:** seeing never counts against him. The phone's own state counts as the phone reports it, whatever caused it. If the phone gets really hot, that heat counts once, and his eyes back off before it gets there. With your battery and heat senses off, his eyes still back off to protect the phone; that never reaches his health, his senses or his mind.
- **While he's paused or stopped:** his age keeps counting, because it's real time, but nothing is read and his body holds.

## The daily limit on closer looks

- **25¢ a day** to start. One closer look costs about 3 hundredths of a cent, so that's roughly 600 to 800 looks a day.
- Change it in **Settings → His eyes → Close looks** (0 to 500¢). Settings shows today's looks and spend.
- If it runs out, he's told once that close looks are back after midnight, and his everyday sight keeps working.
- Your Venice balance is never spent below 5 USD by any of this.

## What only your phone can confirm

These tell us whether the Termux route can catch stills at all before the new app ships. Run them in Termux (with Termux:API, and its camera permission set to **While using the app**):

1. Which camera is which, and how long a shot takes, screen on:
   ```
   termux-camera-info | grep -E '"id"|facing'; time termux-camera-photo -c 1 ~/t.jpg; ls -l ~/t.jpg; rm -f ~/t.jpg
   ```
   A size of 0 means the shot was blocked.

2. A shot with the screen off. Start this, switch to another app, lock the screen within a few seconds, wait three minutes, then run `cat ~/camtest.txt`:
   ```
   sleep 120; termux-camera-photo -c 1 ~/t.jpg; ls -l ~/t.jpg > ~/camtest.txt; rm -f ~/t.jpg
   ```
   A size of 0 means the phone blocks shots when it's locked or in the background.

Both delete the picture straight away. Send back what they print.

Once the new app is installed, the checks are things to watch rather than commands: does the green dot stay on when you go to the home screen with his eyes on; does **Eyes off** put it out at once; and does he get his eyes back by himself after you've used your camera app.

## Aging: what only time or your phone will show

- **Time:**
  - first weeks: his nails grow and his polish chips (a bare band at the cuticles after about 4–5 days unless he repaints);
  - months: weight changes;
  - 28 May 2027: his birthday;
  - 28 May 2029 (he turns 25): the last of his growth, about 2 mm;
  - his 30s: the hairline and the first grey;
  - late 30s: crow's feet.
- **Your phone:**
  - which readings it really gives (some phones don't report battery charge cycles, and memory may not be readable through Termux);
  - how warm it runs with his eyes on while the app is closed;
  - what his eyes cost in battery per hour (Settings shows it).
- **Settings → His age and health** shows his readings as read, his condition and his nails. It also shows the starting numbers that are estimates, marked as estimates, and the list of things that never count against his health: the battery running down, what his senses use, how long the screen is on, how much he talks, and problems the outside world causes (the network down, a website or the brain service erroring, your pause or spending guard, a safety refusal). Nothing there sets his age, weight or condition.

## One question for you

**Chest and belly hair as he gets older:** should he stay smooth like his canon, or should it come in slowly through his 30s, like it does for a lot of men, with shaving or waxing his own choice? Until you say, he stays smooth. Both ways are ready. You can change your answer any time, and it applies from that day on. Hair he's already grown stays, because his aging only goes forward, and he can shave it.

(The late-growth question is settled: he gets his last couple of millimetres by 25.)
