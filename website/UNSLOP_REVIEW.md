# Unslop review

Source: the Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots opened: 3 of 3 allowed (desktop-home from the first QA run, tablet-text-200 and phone-text-250 from the third).

## Audit and fixes

- Surfaces and color: one neutral page, one raised card surface, hairline borders. The magenta accent appears on the batch-means series, the selected-case bracket and the primary button border only. No gradients, glows or blobs found.
- Type: headings at weight 500, sentence case labels, no tracked uppercase, figures in one mono face with tabular numerals. Fixed: automatic hyphenation split words like "ra-tios" in the lede; hyphenation is now manual.
- Icons: none used; the window bracket is the only mark.
- Spacing: 4 px steps throughout. Fixed: at 200% text on tablet the evidence values wrapped one character per line because the label column took the full width; the label and value list now stacks label above value below 56rem.
- Copy: no exclamation marks, no hype words, button labels without trailing periods.
- Components: one measured chart with two series and one highlight colour. Fixed: the chart scaled to the full page width, so its labels grew and the target label was clipped ("target 0.92 to 0"); the chart is capped at 44rem and the label is anchored to the band's right edge.
- Landing and hero: asymmetric split, question and results left, saved example right, one primary action.
- Motion: one user-started finite playback, no load animation.

## Remaining

- The 250% phone screenshot is very long (24643 px), which is expected for the amount of copy; text measured afterwards shows no evidence value wrapping onto more than 2 lines and no horizontal overflow.
- Rockwell and Seravek are macOS system fonts; other systems fall back to Georgia and a system sans. Not checked on another OS.
