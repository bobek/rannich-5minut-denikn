// Generative separators for the Ranních 5 minut printout.
//
// `separator(seed: S, index: i)` draws the i-th divider of a page. The design
// is picked so that neighbours always differ and all designs appear before
// any repeats; `seed` (the issue date as YYYYMMDD) makes the page
// reproducible. This file is inlined into the generated .typ by main.py.

#let _M = 2147483648 // 2^31
#let _lcg(x) = calc.rem(x * 1103515245 + 12345, _M)

// Deterministic pseudo-random number in [0, 1) for (seed, i). Squaring modulo
// a prime makes it non-linear in i; a plain LCG gives visibly regular patterns.
#let _P = 2147483647 // 2^31 - 1, prime
#let rnd(seed, i) = {
  let h = calc.rem(calc.rem(seed, _P) * 48271 + i * 69621 + 1, _P)
  h = calc.rem(h * h + 12345, _P)
  h = calc.rem(h * h + 678, _P)
  h / _P
}
// Same, mapped to [lo, hi).
#let rrange(seed, i, lo, hi) = lo + (hi - lo) * rnd(seed, i)

#let W = 56mm   // 60 % of the ~93 mm column
#let H = 10pt   // about one line of text
#let ink = 0.5pt + black

// Taper 0..1..0 across the width, so designs fade at both ends.
#let taper(t) = calc.sin(calc.pi * t)

#let frame(body) = box(width: W, height: H, body)

// Hand-drawn: a gently wobbling double stroke, like a pen line.
#let sep-hand(seed) = frame({
  for pass in range(2) {
    let n = 24
    let pts = range(n + 1).map(i => {
      let t = i / n
      (W * t, H / 2 + (rnd(seed + pass * 7, i) - 0.5) * 2.6pt * taper(t))
    })
    place(curve(
      stroke: (paint: black, thickness: if pass == 0 { 0.6pt } else { 0.25pt }),
      curve.move(pts.first()),
      ..pts.slice(1).map(p => curve.line(p)),
    ))
  }
})

// Wave: sine with seeded frequency and phase, amplitude tapering to the ends.
#let sep-wave(seed) = frame({
  let freq = rrange(seed, 1, 3, 7)
  let phase = rrange(seed, 2, 0, 6.28)
  let n = 120
  let pts = range(n + 1).map(i => {
    let t = i / n
    (W * t, H / 2 + H * 0.4 * taper(t) * calc.sin(2 * calc.pi * freq * t + phase))
  })
  place(curve(stroke: ink, curve.move(pts.first()), ..pts.slice(1).map(p => curve.line(p))))
})

// Braid: three phase-shifted waves interlacing.
#let sep-braid(seed) = frame({
  let freq = rrange(seed, 1, 2, 4)
  let n = 120
  for k in range(3) {
    let phase = k * 2.094 + rrange(seed, 2, 0, 6.28)
    let pts = range(n + 1).map(i => {
      let t = i / n
      (W * t, H / 2 + H * 0.35 * taper(t) * calc.sin(2 * calc.pi * freq * t + phase))
    })
    place(curve(stroke: 0.35pt, curve.move(pts.first()), ..pts.slice(1).map(p => curve.line(p))))
  }
})

// Coil: a looping telephone-cord line.
#let sep-coil(seed) = frame({
  let loops = int(rrange(seed, 1, 9, 16))
  let r = H * 0.3
  let n = loops * 24
  let pts = range(n + 1).map(i => {
    let t = i / n
    let a = 2 * calc.pi * loops * t
    let rr = r * calc.min(1, 4 * taper(t))
    (W * t + rr * calc.sin(a) * 1.6, H / 2 - rr * calc.cos(a))
  })
  place(curve(stroke: 0.4pt, curve.move(pts.first()), ..pts.slice(1).map(p => curve.line(p))))
})

// Dots: a rhythm of dots whose size follows noise and tapers to the ends.
#let sep-dots(seed) = frame({
  let n = 21
  for i in range(n) {
    let t = (i + 0.5) / n
    let d = (0.6pt + 2.4pt * rnd(seed, i)) * taper(t)
    place(dx: W * t - d / 2, dy: H / 2 - d / 2, circle(radius: d / 2, fill: black))
  }
})

// Waveform: symmetric vertical ticks, like an audio waveform.
#let sep-waveform(seed) = frame({
  let n = 48
  for i in range(n) {
    let t = (i + 0.5) / n
    let h = H * (0.1 + 0.9 * rnd(seed, i)) * taper(t)
    place(dx: W * t, dy: H / 2 - h / 2, line(angle: 90deg, length: h, stroke: 0.6pt))
  }
})

// Ten-print: random / and \ diagonals in a strip.
#let sep-tenprint(seed) = frame({
  let s = H / 2
  let n = int(W / s)
  let off = (W - n * s) / 2
  for row in range(2) {
    for i in range(n) {
      let x = off + i * s
      let y = row * s
      let (a, b) = if rnd(seed, i + row * 1000) < 0.5 { ((x, y), (x + s, y + s)) } else { ((x, y + s), (x + s, y)) }
      place(curve(stroke: 0.4pt, curve.move(a), curve.line(b)))
    }
  }
})

// Constellation: scattered stars joined by thin lines.
#let sep-constellation(seed) = frame({
  let n = 9
  let pts = range(n).map(i => {
    let t = (i + 0.2 + 0.6 * rnd(seed, i)) / n
    (W * t, H * (0.15 + 0.7 * rnd(seed, i + 100)))
  })
  place(curve(stroke: 0.25pt, curve.move(pts.first()), ..pts.slice(1).map(p => curve.line(p))))
  for (i, (x, y)) in pts.enumerate() {
    let d = 1pt + 1.2pt * rnd(seed, i + 200)
    place(dx: x - d / 2, dy: y - d / 2, circle(radius: d / 2, fill: black))
  }
})

// Morse dashes: dashes and dots, symmetric, longer toward the centre.
#let sep-morse(seed) = frame({
  let half = range(7).map(i => if rnd(seed, i) < 0.45 { 0.8pt } else { 3pt + 5pt * rnd(seed, i + 50) })
  let gap = 2.2pt
  let segs = half.rev() + (12pt,) + half
  let total = segs.sum() + gap * (segs.len() - 1)
  let x = (W - total) / 2
  for s in segs {
    place(dx: x, dy: H / 2, line(length: s, stroke: (thickness: 1pt, cap: "round")))
    x += s + gap
  }
})

// Fleuron: hairlines leading to a seeded star polygon in the middle.
#let sep-fleuron(seed) = frame({
  let k = int(rrange(seed, 1, 4, 9))
  let ro = H * 0.45
  let ri = ro * rrange(seed, 2, 0.3, 0.55)
  let rot = rrange(seed, 3, 0, 3.14)
  let cx = W / 2
  let cy = H / 2
  let pts = range(2 * k).map(i => {
    let a = rot + i * calc.pi / k
    let r = if calc.rem(i, 2) == 0 { ro } else { ri }
    (cx + r * calc.cos(a), cy + r * calc.sin(a))
  })
  place(polygon(fill: black, ..pts))
  let gap = ro + 3pt
  place(dx: 0pt, dy: cy, line(length: cx - gap, stroke: 0.4pt))
  place(dx: cx + gap, dy: cy, line(length: cx - gap, stroke: 0.4pt))
  place(dx: cx - gap - 3pt, dy: cy - 0.75pt, circle(radius: 0.75pt, fill: black))
  place(dx: cx + gap + 1.5pt, dy: cy - 0.75pt, circle(radius: 0.75pt, fill: black))
})

// Vine: waving stem with seeded leaves, curled tendrils and a flower in the middle.
// A pointed leaf from `base`, pointing at angle `a` (radians), length `len`.
#let leaf(base, a, len) = {
  let (bx, by) = base
  let (dx, dy) = (calc.cos(a), calc.sin(a))
  let (nx, ny) = (-dy, dx)
  let w = len * 0.38
  let tip = (bx + dx * len, by + dy * len)
  let c(f, side) = (bx + dx * len * f + nx * w * side, by + dy * len * f + ny * w * side)
  curve(
    fill: black,
    stroke: none,
    curve.move(base),
    curve.cubic(c(0.25, 1), c(0.7, 1), tip),
    curve.cubic(c(0.7, -1), c(0.25, -1), base),
    curve.close(),
  )
}

#let sep-vine(seed) = frame({
  let amp = H * 0.18
  let freq = rrange(seed, 1, 1.5, 2.5)
  let phase = rrange(seed, 2, 0, 6.28)
  let stem-y(t) = H / 2 + amp * taper(t) * calc.sin(2 * calc.pi * freq * t + phase)
  let n = 100
  let pts = range(n + 1).map(i => (W * i / n, stem-y(i / n)))
  place(curve(stroke: 0.45pt, curve.move(pts.first()), ..pts.slice(1).map(p => curve.line(p))))

  // Leaves on both halves, leaving the centre free for the flower.
  let count = int(rrange(seed, 3, 7, 11))
  for i in range(count) {
    let t = 0.06 + 0.88 * (i + 0.5 + 0.6 * (rnd(seed, 10 + i) - 0.5)) / count
    if calc.abs(t - 0.5) < 0.07 { continue }
    let side = if calc.rem(i, 2) == 0 { -1 } else { 1 }
    // Lean toward the outer end, so both halves grow away from the flower.
    let outward = if t < 0.5 { -1 } else { 1 }
    let a = if outward < 0 { calc.pi - side * rrange(seed, 30 + i, 0.6, 1.1) } else { side * rrange(seed, 30 + i, 0.6, 1.1) }
    let len = (3.5pt + 2pt * rnd(seed, 50 + i)) * calc.min(1, 3 * taper(t))
    place(leaf((W * t, stem-y(t)), a, len))
  }

  // A couple of tendril curls near the ends.
  for (k, t) in ((0.12 + 0.08 * rnd(seed, 70)), (0.8 + 0.08 * rnd(seed, 71))).enumerate() {
    let side = if rnd(seed, 72 + k) < 0.5 { -1 } else { 1 }
    let (x0, y0) = (W * t, stem-y(t))
    let m = 30
    let cpts = range(m + 1).map(j => {
      let u = j / m
      let r = 2.2pt * (1 - 0.75 * u)
      let ang = side * (calc.pi / 2 + 1.6 * calc.pi * u)
      (x0 + r * calc.cos(ang) - 0pt, y0 + side * 2.2pt + r * calc.sin(ang) * -1)
    })
    place(curve(stroke: 0.4pt, curve.move((x0, y0)), ..cpts.map(p => curve.line(p))))
  }

  // Five-petal flower in the middle.
  let (cx, cy) = (W / 2, stem-y(0.5))
  let petals = int(rrange(seed, 80, 5, 7))
  let rot = rrange(seed, 81, 0, 6.28)
  for j in range(petals) {
    let a = rot + j * 2 * calc.pi / petals
    place(leaf((cx, cy), a, 3.6pt))
  }
  place(dx: cx - 1.1pt, dy: cy - 1.1pt, circle(radius: 1.1pt, fill: white, stroke: 0.4pt))
})

#let separator-designs = (
  sep-hand,
  sep-wave,
  sep-braid,
  sep-coil,
  sep-dots,
  sep-waveform,
  sep-tenprint,
  sep-constellation,
  sep-morse,
  sep-fleuron,
  sep-vine,
)

// Which design the index-th separator of a page uses. The count (11) is
// prime, so any step 1..10 visits every design before repeating one.
#let separator-design(seed, index) = {
  let n = separator-designs.len()
  let h = _lcg(calc.rem(seed, _M))
  let step = 1 + calc.rem(h, n - 1)
  calc.rem(h + index * step, n)
}

// The original divider: a plain centred hairline.
#let sep-plain(seed) = frame(place(dy: H / 2, line(length: W, stroke: ink)))

// `plain: true` draws the plain hairline instead of a generative design.
#let separator(
  seed: 0,
  index: 0,
  plain: false,
  top-gap: 0.1em,
  bottom-gap: 0.1em,
) = {
  let draw = if plain { sep-plain } else { separator-designs.at(separator-design(seed, index)) }
  v(top-gap)
  align(center, draw(seed * 1009 + index))
  v(bottom-gap)
}
