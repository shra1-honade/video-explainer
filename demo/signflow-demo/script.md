# script.md: signflow-demo

Story: demo
Mode: motion
Aspect: 16:9
Audience: customer
Voice: kokoro:af_heart
Voice speed: 0.92
Captions: auto
Music: media/music.wav
Music level: -17
Sound effects: on

## Brief
- Protagonist: Maya, front-desk lead at a busy dental clinic
- Pain: six hours every Monday chasing patient consent forms
- Workflow: upload form once -> patient signs by text -> signed copy files into the chart
- Proof: 92% of forms back the same day (ILLUSTRATIVE: SignFlow is a fictional sample product)
- CTA: Start free at signflow.example

## Treatment
- Signals: frustration -> relief; front-desk staff at a busy clinic; brand teal; paper is the enemy
- Concept: the paper chaos collapses into one calm screen (paper and clutter in the pain, clean glass UI in the fix)
- Palette: "before" in loud flat fields (coral, amber, purple, ink) -> "after" in brand teal with soft mint light
- Type: heavy grotesk, 130 to 300px, word-by-word on spoken words; small UI type only inside product shots
- Editing: hard-cut montage (~1s) through the stakes, one held near-silent beat, a disc wipe into the reveal, longer settled product shots
- Motion: snappy expo/back in the pain, smooth power3 settles and 3D-tilt-to-flat in the product
- Sound: ticking-clock tension -> driving minor groove -> drop -> bright major lift at the reveal, 112 BPM (make_music.py)
- Differs from last project by: color-blocked hard cuts instead of the earlier dark blueprint one-take

## Narration
- s01: Every Monday, Maya loses six hours chasing consent forms.
- s02: She runs the front desk at a busy dental clinic. Clipboards. Voicemails. A patient in the chair who swears he already signed. And when a form goes missing, the appointment slips.
- s03: So this Monday, she tries SignFlow.
- s04: She drops in the consent form once. It finds every signature line on its own.
- s05: The day before each visit, patients get a text. One tap opens the form, and they sign with a finger.
- s06: The signed copy files itself into the right chart, and her board turns green before anyone sits down.
- s07: At the pilot clinic, ninety-two percent of forms now come back the same day. Maya gets her Mondays back.
- s08: Stop chasing paperwork. Start free at signflow dot example.

## Scenes
| id | start | end | visual | note |
|---|---|---|---|---|
| s01 | 0.00 | 4.13 | graphic: graphics/world.html | hook: Monday clock spins over paper pile, 6 HRS |
| s02 | 4.13 | 16.07 | graphic: graphics/world.html | stakes: clipboards, voicemails, missing-form stamp |
| s03 | 16.07 | 18.63 | graphic: graphics/world.html | turning point: laptop opens, logo resolves |
| s04 | 18.63 | 23.70 | graphic: graphics/world.html | upload, signature lines detected |
| s05 | 23.70 | 30.23 | graphic: graphics/world.html | phone: text, tap, finger signature |
| s06 | 30.23 | 36.57 | graphic: graphics/world.html | doc flies into chart, board rows turn green |
| s07 | 36.57 | 43.47 | graphic: graphics/world.html | 0 -> 92% counter, before/after, clock callback |
| s08 | 43.47 | 48.00 | graphic: graphics/world.html | CTA end card |

## Sound
- @s01:six: impact 0.8
- @s02:clipboards: pop 0.7
- @s02:voicemails: pop 0.7
- @s02:swears: tap 0.6
- @s02:missing: impact 0.8
- @s02:slips: whoosh 0.7 pan=0.6
- @s03:sign: impact 0.7
- @s04:drops: whoosh 0.5
- @s05:tap: pop 0.6
- @s06:files: whoosh 0.5
- @s06:green: chime 0.6
- @s07:92: shimmer 0.7
- @s08:start: chime 0.5

## Caption fixes
- Sign Flow -> SignFlow
- signflow dot example -> signflow.example

## Emphasis
- six hours
- 92%
