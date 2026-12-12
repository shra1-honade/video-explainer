---
name: video-explainer
description: "Turn a product, topic, article, codebase, or URL into a ~1-minute narrated video (60 to 75s target, 2-minute max): a story-driven customer demo, a customer success story, or an explainer, in Motion (default), Illustrated, or 3D style with real product captures, web media, voiceover, synchronized captions, and a frame-pinned browser review page. Use when someone wants a product demo video, sales or launch walkthrough, customer story, or animated explainer."
---

# Video Explainer

Input: a product (URL, screenshots, screen recordings, docs), a customer story, a topic, article, codebase, or rough notes. Output: a single `renders/<slug>-vN.mp4` at 1920x1080 (`16:9`) and 30 fps (or `9:16` / `1:1` when requested), plus the `script.md`, `media/`, and `graphics/` files that produced it (pass `--share` to `render.py` only when a smaller 720p copy in `renders/share/` is requested).

You write the script, narration, and scene code; the scripts fetch media, synthesize voice, align words, compile HyperFrames, render MP4, run 10-check QA, and serve the review page. Commands, `script.md` syntax, engine APIs, and `style.json` keys live in [reference.md](reference.md).

On first use, run `setup.sh` (or `setup.sh --voice` when using spoken narration). If tools are missing, list them and ask before installing. Put optional `GEMINI_API_KEY=...` in `~/.config/video-explainer/.env` rather than chat.

## 1. Pick the story and the visual mode

**Story** (`Story:` in `script.md`) decides the narrative arc. Infer it from the request and the materials:

- **`demo`**: the user shows a product to customers, prospects, or stakeholders ("demo", "walkthrough", "launch video", "pitch", "show what our app does", a product URL or screen recording). Treat any request about the user's own product as a demo.
- **`case study`**: a real customer's before-and-after ("customer story", "testimonial", "how Acme used us").
- **`explainer`** (default): teaches how something works, with no product to sell.

**Visual mode** (`Mode:`, default `motion`):

1. **Motion (default)** (`Mode: motion`): Full-frame 2D kinetic graphics, live SVG routes and charts, CSS 3D cards or devices, and documentary press clippings on `ExplainerStage`. Fastest and cheapest, and the best fit for demos because real UI captures stay crisp.
2. **Illustrated** (`Mode: illustrated`): Hand-drawn picture-book animation with gouache, pastel, paper grain, 10 fps line boil, and word-synced characters on `StoryBrush` and `IllustratedStage`. Good for persona-driven "day in the life" stories. Uses about 6x the tokens of Motion.
3. **3D** (`Mode: 3d`): Single-take Three.js camera flythroughs with studio lighting, bloom, camera-facing labels, and optional Blender meshes on `Studio3D`. Good for hardware or launch reveals. Uses about 7x the tokens of Motion.

If the user already named a mode or asked to run with defaults, proceed immediately (`Mode: motion`, captions on). Otherwise, show the numbered list above with its token costs, ask whether they want burned-in captions (on by default), and wait for their reply before building. For `demo` and `case study`, put the story brief questions (section 2) in that same message so the user answers once.

## 2. Build the story brief (`demo` and `case study`)

A demo is a story about a customer, with the product as the turning point. Before writing, fill this five-line brief from the user's materials. In one message, ask only for the lines you can't fill:

1. **Protagonist:** who the viewer should see themselves as (role, team, company type). Give them a first name (for example, "Maya, an ops lead at a 40-person clinic"). Use real customer names and logos only when the user supplies them and confirms that permission exists.
2. **Pain:** the moment it hurts, in the customer's own words, with a concrete cost (hours, dollars, missed deals, angry patients).
3. **The one workflow:** the single product flow that removes that pain, in 3 to 5 on-screen steps. Leave out everything else; a demo that tours every feature tells no story.
4. **Proof:** one outcome number or real quote, plus where it comes from. Never invent metrics, logos, or testimonials. If proof is missing, write a clearly marked `[PLACEHOLDER: ...]` and flag it to the user before the final render.
5. **Call to action:** the single next step (book a demo, start a trial, visit a URL) and the logo, URL, or QR to show on the end card.

Default `Audience: customer` for `demo` and `case study`: speak in outcomes and the buyer's vocabulary, not internal feature names. Use `technical` instead when the viewers are evaluating engineers.

## 3. Research, source media, and write `script.md`

Create one project folder named with a short slug (`graphics/`, `media/`, `captures/`) where the user asks, else `projects_dir` from `style.json`, else the current folder.

Verify every claim, number, quote, and step against the user's files or primary sources. Pull real photos, product visuals, clips, or page captures when they ground the story (`media.py image`, `media.py clip`, `capture.py`), and inspect each downloaded image so broken or irrelevant assets stay out of the render. **For demos, the real product is the hero:** capture each screen of the workflow with `capture.py` (or trim the user's screen recording with `media.py clip`), crop to the part being clicked, and never mock up UI that the product doesn't have. Put the user's logo and brand colors into `media/` and a project `style.json` (`theme.accent`, `caption.emphasis`).

### Story arcs

Plan scenes on the arc for the chosen `Story`, with time shares as a guide for a 60 to 75s video:

| Beat | `demo` | `case study` | `explainer` |
|---|---|---|---|
| Hook (0 to 3s) | The pain as a felt moment or number: "Maya spends 6 hours a week chasing signatures." | The customer's "before" number or quote | A concrete question, tension, or number |
| Stakes (~15%) | What the old way costs her: the spreadsheet, the 40 email threads, the deal that slips | What was at risk for their business | Why it matters |
| Turning point (~5%) | The product enters in one line, named once, plainly | The decision to switch | The key idea |
| Walkthrough (~45%) | The one workflow, step by step on real UI, each step narrated as what Maya **does**, then what it **gets her** | How they rolled it out, on real UI or photos | One example traced end-to-end |
| Payoff (~20%) | The same moment from the hook, now resolved, with the proof number | The "after" number plus a real quote | Answer the opening question |
| Close (~10%) | CTA end card: logo, one line, URL | CTA end card | One-line takeaway |

The payoff must mirror the hook: the same person, the same moment, now fixed. That callback is what makes it feel like a story rather than a feature list.

### Narrate like a storyteller, not a brochure

- **One protagonist, one thread.** Follow the same person from pain to payoff. In demos, alternate between third person ("Maya opens...") and the viewer ("...and so can you") only at the payoff and CTA.
- **Translate every feature into a benefit:** feature, then what it lets her do, then why it matters. "Smart routing sends each contract to the right signer, so nothing sits in an inbox overnight."
- **Name the product at most 3 times.** Talk about what she achieves instead.
- **Use present tense, short sentences, and concrete nouns.** Write the way a founder tells the story to one customer across the table. Skip throat-clearing openers, binary contrasts, colon reveals, superlatives ("revolutionary", "seamless", "game-changing"), and unverifiable claims.
- **Let the turning point breathe.** Leave a short beat (an ellipsis or a sentence break) before the product appears and before the proof number, and add a `Music lift` or a `riser` → `impact` sound cue there.

### Script rules

- **Keep runtime to 60 to 75 seconds (2-minute cap).** Target `135 to 185` spoken words across `5 to 8` scenes when voiced, or `8 to 12` beats when `Voice: none` (`45 to 60s` / `100 to 150` words for `Audience: eli5`). Stay at or under `120s` (`~260` words). Short ads and social cuts often run `15`, `30`, or `45s`: for any other length, write about 2.5 spoken words per second and set `Max duration: <seconds>`, keeping hook, turning point, payoff, and CTA while you shrink the walkthrough. Cut tangents rather than rushing speech.
- **Match the `Audience`.** `general` (default for explainers, smart non-engineer): plain English, concrete mental models, no raw file paths, internal names, error codes, CLI flags, or unexplained acronyms. `customer` (default for demos and case studies): the same plain English in the buyer's words, focused on time, money, risk, and outcomes. `eli5`: physical metaphors, zero jargon. `technical`: architecture names, protocols, tradeoffs.
- **Land the hook in 3 seconds so it reads with the sound off,** and close the loop it opens.
- **Set the headers:** `Story: explainer | demo | case study`, `Mode: motion | illustrated | 3d`, `Audience: general | customer | eli5 | technical`, `Voice: kokoro:af_heart` (warm, conversational voices such as `af_heart`, `am_adam`, or `gemini:Kore` with `Voice style: warm, confident, conversational` suit demos; or an audio file, or `none`), `Music: synth:warm` for demos (`synth:cosmic`, `synth:minimal`, path, or `none`), `Sound effects: on` with word-anchored `## Sound` cues (`- @s05:iron: rumble 0.8`), `Captions: auto` (or `off` when the user turned them off), and `Style: default | paper | blueprint` or the brand `style.json`.

Go straight from `script.md` into narration, graphics, QA, and the browser review page unless the user asked to approve the script first, a `demo` or `case study` script still has a `[PLACEHOLDER]`, or the user requested a paid Gemini API call without a configured key. For demos, show the user the 5-line brief and the narration lines (not the whole file) when you share Draft 1, so they can correct story points before tweaking visuals.

## 4. Direct a creative treatment

Every video gets its own look, derived from the problem; no house style. Before narrating or coding, write a `## Treatment` section in `script.md` (the parser ignores it, and the review loop and fresh-eyes check read it). Keep it to about 8 lines:

```markdown
## Treatment
- Signals: frustration -> relief; front-desk staff at a clinic; brand teal; paper is the enemy
- Concept: the paper pile becomes one calm screen (paper textures in the pain, clean glass UI in the fix)
- Palette: "before" in loud flat fields (coral, amber, purple) -> "after" in brand teal and soft mint light
- Type: heavy grotesk, 130 to 300px, word-by-word on spoken words; small UI type only inside product shots
- Editing: hard-cut montage through the stakes, one held silent beat, a disc wipe into the reveal, longer settled shots for the product
- Motion: snappy expo/back eases in the pain, smooth power3 settles in the product
- Sound: `pulse:drive` at 112 BPM; arc tension@0, drive@s02, drop@s03, lift@s03:sign, outro@s08:start
- Differs from last project by: color-blocked cuts instead of a continuous dark one-take
```

1. **Read the signals in the problem, not in the last video.** Note the emotional arc (frustration to relief, fear to safety, chaos to order, slow to instant, invisible to visible), who is watching and where (a clinic manager on a phone, a CFO in a board deck, developers at a conference, kids in class), the brand (logo, colors, fonts, existing tone of voice; ask for them or capture them from the product's site), the physical world of the problem (paper, money, cables, traffic, food, code), and the stakes.
2. **Pick one concept that comes from that world.** A visual idea specific to this problem carries the whole film: paperwork collapsing into a single screen, money leaking from a pipe that gets sealed, a tangled cable pulling straight, a night shift turning to morning. Generic stand-ins (floating cards, glowing dots, a dark grid) are not concepts.
3. **Choose each dimension on purpose and justify it from the signals:**
   - **Palette:** start from the brand. Use color to separate the "before" world from the "after" world (desaturated to brand color, warm to cool, night to day, paper texture to glass). Don't default to dark navy with neon accents.
   - **Type:** match the audience and brand voice. Editorial serif for health, luxury, or trust; a heavy grotesk for bold consumer launches; mono or tabular for developer tools; rounded or hand-drawn for kids and playful brands. Decide whether type is the hero (full-screen statements) or supports the visuals (short labels).
   - **Editing grammar:** fit it to the tone. Urgent pain or launch energy calls for a hard-cut montage. Calm, trust, and safety (finance, healthcare, security) call for long takes and slow continuous camera moves. Playful consumer products suit match cuts and bouncy transitions. Systems and technical products suit one precise diagrammatic camera path or a split-screen before/after. Shape wipes should borrow a shape from the concept.
   - **Motion personality:** pick the easing language: snappy (`expo`, `back`), gentle (`sine`, `power1`), mechanical (`linear`, `steps`), or organic (`elastic` used sparingly).
   - **Sound:** set energy, tempo, and genre to the arc and audience. A calm piano bed for healthcare trust, a driving pulse for a launch, lo-fi for a creator tool, near silence plus sound design for a premium reveal. Pick the user's licensed track, a slow `synth:*` pad, or a rhythmic `pulse:drive | lofi | piano | tech | playful` bed with a `Music tempo` and a `Music arc` that puts sections on story beats (tension under the hook, a drop before the turning point, a lift on the reveal); see [reference.md](reference.md#settings).
   - **Rhythm map:** mark where the film runs fast and where it breathes. Every film needs at least one change of pace, usually a held beat right before the turning point.
4. **Don't repeat yourself.** Before settling, `grep -A9 "## Treatment"` the other `script.md` files in `projects_dir` (and any project folders the user mentioned). Change at least the concept, palette, and editing grammar from the most recent ones, and fill in the "Differs from last project by" line. The SignFlow example in this repository is one treatment, not a template.
5. **Show the user the treatment** in one short paragraph alongside the story brief when you share Draft 1, so they can redirect the look early. If the user or the brand already dictates a look, follow it and vary concept and rhythm instead.

## 5. Narrate and align

Run `narrate.py` to synthesize cached per-scene audio, trim dead air, align words with Parakeet, sync `start` and `end` times back into `script.md`, and write `work/transcript.md`. Read `work/transcript.md` before coding graphics so animations and sound cues hit exact spoken words via `stage.cue("s03", "keyword", 1.2)`.

## 6. Build graphics efficiently

Point consecutive rows in `## Scenes` at `graphics/world.html` so `build.py` mounts one continuous composition and auto-injects `stage.css`, `stage.js`, `explainer-data.js`, plus `illustrated.js` (`Mode: illustrated`) or `three.min.js` and `studio3d.js` (`Mode: 3d`).

Build in one agent; the engines are designed for it. The engine APIs and a starter composition per mode are in [reference.md](reference.md).

- **Build on the engines.** Use `ExplainerStage`, `StoryBrush` / `IllustratedStage`, `Studio3D`, and `blender_export.py` instead of writing your own noise, shaders, or mesh packers.
- **Make it a moving film, never slides.** One hero visual fills 60 to 85% of the frame and visibly transforms every 2 to 3 seconds: the camera dives, pans, or draws a live path, and objects morph rather than swap. Cards or text on a flat background with no moving hero visual read as a slide deck. Save the built-in single-beat visuals (`card:`, `flow:`, `number:`, and the rest) for one-off moments.
- **Demo visuals: the product is the moving hero.** Put real UI captures inside a device or browser frame (`.st-phone-shell`, `.st-media-card`, `.st-3d-rig`) and have the camera push into the exact control being used as the narrator says the verb (`stage.cue("s04", "approve")` → `camTo` + `highlightSweep` or a cursor path drawn with `drawStroke`). Show the pain as a visual too: a pile of tabs, a stuttering spreadsheet, a clock spinning. Land the payoff with a `counter` on the proof number and a before/after split. End on a CTA card (logo, one-line promise, URL) readable for 3+ seconds: keep it calm with only a slow camera drift or logo shimmer, since `qa.py` flags any stretch frozen for 4s or more.
- **Execute the treatment, shot by shot.** Every shot must serve the `## Treatment` concept and its editing grammar. Build techniques for each grammar (hard-cut shot layers, one-take worlds, match cuts, split screens, shape wipes, 3D-tilted UI, drifting light, beat-synced type) are in [reference.md](reference.md#treatment-toolbox). Combine them as the treatment says rather than reusing the last project's composition.
- **Keep labels readable.** Callouts are 1 to 4 words (`28px+` labels, `88px to 160px` hero numbers) with WCAG AA contrast, above the caption band (`y < 860` on `16:9`, `y < 1400` on `9:16`).
- **Spend tokens where they show (Illustrated and 3D).** Pick one setting and move the camera through it instead of building a new world per scene. In Illustrated, bake each prop and character once and reuse it across scenes. In 3D, use procedural meshes and turn to Blender only when sculpted or fractured geometry clearly adds value.
- **Keep every frame deterministic on seek.** Bind updates to `stage.onTick` / `stage.onDraw` and end with `.finalize()`. Load 3D assets synchronously. Skip `Math.random()` and CSS `transform` rules on GSAP-animated elements, and put `data-layout-allow-overflow` on full-bleed `<canvas>` or offscreen art.

## 7. Preview, draft, QA, review, and final

1. **Token-light pre-flight:** Run `render.py "$P" --preview` (~3s) and inspect the single tiled `work/preview/contact.jpg` first to catch framing, contrast, or whiteout bugs. Open individual `work/preview/frame-*.png` files only when diagnosing a specific beat.
2. **Draft and QA:** Run `render.py "$P" --draft` and `qa.py "$P"`. Fix any failed check (`10/10` required) and inspect `work/qa/contact.jpg` and `work/qa/opening.jpg` (plus `work/qa/cuts/*.jpg` only around suspect transitions).
3. **Fresh-eyes check before the user sees it:** `qa.py` measures motion, not whether the video looks like slides. Give `work/qa/contact.jpg` and `work/qa/opening.jpg` to a fresh subagent with only the mode, the story type, the hook line, and the `## Treatment` section (judge them yourself if your agent has no subagents), and ask: Does any frame read as a slide, meaning text or cards on a flat background with no moving hero visual? Do the first 15 seconds open on a striking visual that changes every 2 to 3 seconds? Does any art look like generic clip art? Do the frames visibly deliver the treatment's concept, palette, and editing grammar, and is there at least one change of pace, or could these frames belong to any other video? For `demo` and `case study`, also ask: Could a buyer tell from the frames alone what pain is solved, what the product does, and what to do next? Fix every yes (and every no on the buyer question), re-render the draft, and check again.
4. **Browser review loop:** Start `review.py "$P"` in a background shell, share its URL, and run `review.py --poll "$P/work"` in the foreground. Apply feedback, re-run `narrate.py` only if spoken words changed, render `--draft`, refresh with `review.py "$P" --no-open`, run `review.py --ack "$P/work" BATCH_ID`, and poll again until approved.
5. **Final delivery:** Run `render.py "$P"` and `qa.py "$P"`, verify [eval.md](eval.md), confirm no `[PLACEHOLDER]` text remains in narration or on screen, ask the user to check voice pacing and mix balance, and report the final `.mp4` path, duration, and loudness. Offer to save custom theme/caption tweaks to `~/.config/video-explainer/style.json`.
