# Generative separators

## Intent

The printed overview separates items with a plain hairline. Replace it with
small generative drawings that make the page nicer to look at. They carry no
information and take no more space than today (about one line of text).

## Goals

- 11 designs: hand-drawn, wave, braid, coil, dots, waveform, ten-print,
  constellation, morse, fleuron, vine (picked from a rendered gallery;
  "ridge" and "truchet arcs" were rejected).
- Every separator on a page differs; the same design never appears twice in a
  row.
- Deterministic: re-printing the same day gives the identical page.
- Black ink only, prints cleanly on a monochrome laser printer.

## Non-goals / anti-goals

- No colour, no CLI options to choose designs, no extra vertical space.
- No content-driven separators.

## Approaches considered

1. **Typst draws, Python passes a seed** (chosen). Drawing code lives in Typst
   with a tiny integer hash for randomness; Python only emits
   `#separator(seed: …, index: …)`.
2. Python computes geometry and emits literal shapes — testable but noisy
   output and drawing logic mixed into `main.py`.
3. Typst `suiji` package for randomness — an extra dependency for 5 lines.

## Design

- `separators.typ` (repo root) holds the hash, the 11 designs and
  `separator(seed: int, index: int)`.
- Design choice: `step = 1 + h(seed) mod 10`, `design = (h(seed) + index * step) mod 11`.
  11 is prime, so consecutive indices never repeat and a full page cycles
  through all designs before any repeats. Detail randomness uses a seed mixed
  from `seed` and `index`.
- `main.py` reads `separators.typ` (next to `main.py`) and inlines it into the
  generated `.typ`. Reason: the systemd service runs with
  `WorkingDirectory=/tmp` and tests compile in temp dirs, so a relative import
  would not resolve. (Call: builder's.)
- Seed = the article date as `YYYYMMDD` integer; 0 when the date is unknown.
- No separator after the last item (the source footer follows).
- Size: 60 % of column width, 10 pt tall, centred, same small gaps as today.

## Tests

- Generated Typst contains one `#separator(seed: S, index: i)` per gap between
  items, with `S` derived from the date and `i` running 0, 1, 2, ….
- Same article → identical output.
- No trailing separator after the last item.
- Existing compile tests (online) still compile with the inlined designs.
- Offline compile test of a synthetic article with many items (exercises all 11
  designs) when `typst` is available.
