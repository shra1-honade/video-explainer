# Video Explainer checks

Answer each check yes or no before delivering the final video. Fix any no first.

## Script and audience

1. Does the opening 3 seconds pose a concrete question, tension, or number that reads clearly with the sound off?
2. Does the final scene directly answer the question opened by the hook?
3. Are every claim, number, quote, and step verified against the user's files or primary sources?
4. Is the video at or under the `Max duration` cap (`120s` default, aiming for `60 to 75s`)?
5. Do both narration and on-screen labels match the `Audience` level (`general` for explainers and `customer` for demos: plain English with zero file paths, variable names, error codes, or unexplained acronyms)?
6. Is one concrete example (or, for demos, one protagonist) traced end-to-end without AI-slop or brochure phrasing?

## Story (`demo` and `case study`)

Skip this section for `Story: explainer`.

7. Does one named protagonist carry the video from pain to payoff, with the payoff resolving the exact moment from the hook?
8. Does the walkthrough show one workflow on real product captures or footage (no mocked features), with the action aimed at the real control on each verb and every step framed as a customer benefit rather than a feature name?
9. Is every metric, logo, customer name, and quote real, sourced, and cleared by the user, with zero `[PLACEHOLDER]` text left?
10. Does the video end on a single, readable call to action (logo, one line, URL) held for at least 3 seconds?

## Visual craft and audio

11. Does `script.md` have a `## Treatment` whose reference look, concept, palette, type, editing grammar, and sound each trace back to this problem, audience, and brand, and that differs in concept, palette, and editing grammar from the most recent other project?
12. Do the frames deliver that treatment, with at least one change of pace, rather than looking like they could belong to any other video?
13. Does the draft meet the [craft standards](reference.md#craft-standards) (hook in 1s and 3s, varied shot lengths, reading time, title-safe text, at most 2 type families, product on screen 40%+ in demos, a CTA held for 3s or more), with any exception justified in the treatment?
14. Does the render match the chosen `Mode` (`motion`, `illustrated`, or `3d`) with full-frame visuals (60 to 85% of viewport) that visibly transform every 2 to 3 seconds?
15. Did a fresh-eyes check of the contact sheet and opening find no slide-like frames, no clip-art look, and a striking first 15 seconds?
16. Are all on-screen labels short (1 to 4 words), high-contrast, camera-facing in `3d`, and positioned above the bottom caption band?
17. Does every scene that shows a real product, page, or number use a real capture, and were all downloaded or captured images and clips inspected for sharpness, attribution, clean framing, and hidden personal data?

## QA and review

18. Does `qa.py` pass all `10/10` checks (`duration_cap`, `motion_liveliness`, loudness, sync, black frames, and `hyperframes check` with `errors=0`)?
19. Did you inspect `work/qa/contact.jpg` and `work/qa/opening.jpg` to confirm zero whiteouts, clipped text, broken media, or frozen stretches?
20. Were all browser review notes applied and acknowledged before the final render, and did you ask the user to listen for voice pacing and music balance?
