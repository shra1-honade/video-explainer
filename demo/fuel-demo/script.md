# script.md: fuel-demo

Story: demo
Mode: motion
Aspect: 16:9
Audience: customer
Voice: kokoro:am_michael
Voice speed: 1.04
Captions: auto
Music: pulse:playful
Music tempo: 118
Music arc: intro@0, tension@s02, drop@s02:again, drive@s04, lift@s05, peak@s06, outro@s07
Music level: -18
Sound effects: on

## Brief
- Protagonist: Arjun, 28, lifts four times a week with a gym group that tracks everything
- Pain: he guesses his protein, and at 7:40 PM he believes he hit it; he is at half
- Workflow: open the dashboard (70 of 140 g) -> Log Food -> Dinner -> one tap on Chicken Breast, one on Greek Yogurt -> the ring jumps to 121 g -> Gym Buddies leaderboard: third to first
- Proof: the real app's own numbers in this run, 70 g -> 121 g and #3 -> #1 (SAMPLE DATA: Arjun and his group are seeded demo users in a local copy of the real app)
- CTA: Add it to your home screen at protein-calorie-tracker.vercel.app

## Treatment
- Signals: guesswork -> certainty and falling behind -> first place; gym-goers in their 20s who compete with friends, watching on phones; brand green #16a34a with trophy gold; the scoreboard and the clock are the world of the problem
- Reference look: screen-first walkthrough wrapped in a live sports-broadcast graphics package (score bug, game clock, standings tower)
- Concept: Arjun's day is a match broadcast live; a score bug tracks his protein against the goal, the clock runs down to dinner, and the standings flip when he scores
- Palette: chalk-white pitch with faint field lines, charcoal broadcast bars, brand green for his score, trophy gold for the lead
- Type: condensed italic sports type (Barlow Condensed 800) with tabular numbers for scores and the clock; the app's own UI type stays inside the phone
- Editing: a whip from the cold open to the standings, slanted green-gold-charcoal stinger wipes into the product and the CTA, then a broadcast split screen (real phone left, live graphics right) with push-ins on each tapped control
- Motion: score flips snap with `back.out`; steady broadcast pushes on the phone; the standings tower reorders with a quick slide; the crawl moves linearly
- Sound: `pulse:playful` at 118 BPM; tension under the guess, a drop before he opens the app, drive through the taps, peak when he takes first
- Differs from last project by: a bright broadcast split screen with stinger wipes and condensed sports type, instead of Kinlight's continuous night-to-dawn take, serif, and piano

## Narration
- s01: Seven forty p.m. Arjun is sure he's hit his protein for the day. He's at half.
- s02: Leg day this morning. A gym group that tracks every gram. And Arjun, guessing. Again.
- s03: So he opens Protein Tracker.
- s04: Seventy of one forty. Seventy grams to go, and dinner is his last shot.
- s05: Log Food. Dinner. One tap on chicken breast, thirty-one grams. One more on Greek yogurt, twenty.
- s06: Seven forty-five. One twenty-one on the ring. And in Gym Buddies, Arjun jumps from third to first.
- s07: Protein Tracker. Track every bite, and race your friends to the goal. Add it to your home screen today.

## Scenes
| id | start | end | visual | note |
|---|---|---|---|---|
| s01 | 0.00 | 5.80 | graphic: graphics/world.html | cold open: game clock 7:40 PM, score bug ARJUN ?? / 140, then 70 reveals |
| s02 | 5.80 | 11.87 | graphic: graphics/world.html | standings tower: Priya 106, Rohan 91, Arjun 70 in third; guess meter |
| s03 | 11.87 | 14.03 | graphic: graphics/world.html | stinger wipe; phone rises with the real app |
| s04 | 14.03 | 19.20 | graphic: graphics/world.html | split screen: real dashboard 70/140, push into the ring; 70 TO GO |
| s05 | 19.20 | 26.10 | graphic: graphics/world.html | real Log Food flow: Dinner, Chicken +31, Greek Yogurt +20, replay |
| s06 | 26.10 | 33.17 | graphic: graphics/world.html | real dashboard 121/140; real leaderboard #3 -> #1, gold |
| s07 | 33.17 | 39.83 | graphic: graphics/world.html | CTA card: logo, tagline, URL |

## Sound
- @s01:half: impact 0.6
- @s03:opens: whoosh 0.7
- @s05:chicken: pop 0.7
- @s05:yogurt: pop 0.7
- @s06:first: impact 0.8
- @s06:first: shimmer 0.5
- @s07:today: chime 0.4

## Caption fixes
- 740 PM -> 7:40 PM
- 745. -> 7:45.
- Buddy's un -> Buddies, Arjun
