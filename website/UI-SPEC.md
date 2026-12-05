# UI spec: interval coverage for a probabilistic task system sampler

## Audience and job

A real-time systems researcher who knows weakly-hard constraints and wants to judge, in under two minutes, whether a sampler's error bars can be trusted. The job: see the question and what the paper showed, see our coverage result with its denominator, then open one real task from the cohort, compare the two intervals against the exact rate, and export that case with provenance.

## Direction

- Product: a reading of one RTNS 2024 paper plus one measured extension, with a case inspector over 237 real task rows.
- Character: exact, instrument-like, unhurried.
- World: the bench where schedulers are debugged, a logic analyzer printout. Job releases are ticks on a time axis, deadlines are short verticals, a (3,4) window is a bracket over four consecutive jobs.
- Moment: the interval strip in the application, where the exact rate is a fixed vertical line and the two intervals are drawn as horizontal bars around the estimate on one shared axis. Whether each bar crosses the line is the whole question, so that is where the colour goes.
- Signature: the window bracket. A thin four-tick bracket marks section labels and the selected case, drawn the way a logic analyzer marks a trigger window. Used for labels only, never as decoration on cards.

## Type pairing

Rockwell for headings (slab serif, reads like printed instrument labels), Seravek for running text and controls, ui-monospace (SF Mono, Menlo) for every figure, with tabular numerals. Weights 400 and 500 only. Sizes from one scale: 14, 16, 18, 22, 30 px at 100% text; rem units so 200% and 250% text scale the whole page.

## Palette and contrast

Light: page #fbfaf7, raised #ffffff, hairline #dcd8e0, text #1d1b20 (16.4:1 on page), muted text #57525e (7.3:1), accent #bb22cc (4.8:1 on page, used for the batch-means interval and the selected case only), binomial series #3a3640 graphite. Dark: page #141216, text #ece8ef, muted #aaa3b2, accent #de7ae6, binomial #c9c3cf. All pairs are listed in palette.json and checked by `prt contrast`.

## Spacing

4 px grid. Section gap 48, inside a group 12 to 16, card padding 20, page edge 24 (phone 16). Controls at least 44 px tall.

## Layout archetype

Scope printout split: first screen is a two-column split, the question and results on the left, the saved example case with its interval strip on the right; below it, the paper section, the extension section with the one measured chart, the application, then disclosures. Below 900 px the columns stack.

## Signature visualisation

Interval strip (application) and coverage chart (extension). The coverage chart is the one measured chart: two horizontal bars (batch means, binomial) for coverage over 237 tasks, each with its cluster-bootstrap 95% interval as a whisker, and the registered target band 0.92 to 0.98 shaded in hairline grey. Values come from claims.json via data.json.

## Control states

Buttons and selects: rest (hairline border), hover (raised surface step), focus (2 px accent outline, offset 2), pressed (surface step down), disabled (muted text, no pointer). Filter radios show the chosen state with a filled bracket mark and text, not colour alone.

## Motion

One user-started, finite playback: "Step through discordant cases" walks the 43 tasks that only batch means covered, one every 1.4 s, then stops. Pause and Reset beside it. Pauses on hidden tabs. Under reduced motion the Play button is hidden and a static list of the same cases is shown instead. No load animation.

## Copy tone

Plain statements with denominators. Headings name their own setting (for example "Our extension: 5-task sets, uniform distribution"), so no claim about one condition sits under a heading about another. No exclamation marks, no hype, sentence case labels.

## References used

1. Tektronix and Rigol oscilloscope channel colours (magenta as a trigger channel): informed the single magenta accent reserved for the measured interval.
2. Logic analyzer timing diagrams (Saleae Logic window brackets): informed the window bracket signature.
3. Unslop signs list by Damir Sokolovsky (CC BY 4.0): informed quiet chrome, one accent, no uppercase tracked labels, no glows.
4. Tufte's range-frame and dot-and-whisker plots: informed drawing intervals as bars on a shared axis with a fixed truth line instead of separate cards.
