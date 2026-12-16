# Interaction patterns that hold up in use

Use this when building or auditing controls, inputs, waiting states, and
transitions in an existing product. Each pattern earns its place on particular
surfaces; none is a checklist every screen must satisfy. The failures below
were common in an audit of six working web apps in December 2026: undersized
touch targets and unforgiving input appeared in all six. Treat them as places to
look first, not as proof that a given product has them.

Motion mechanics (ease-out entrances, opening from the trigger, interruption,
exit cleanup, reduced motion) are covered in `motion-and-interaction.md`.

## Size targets for the pointer in use

Fingers need more room than a cursor. Useful starting points: about 44 × 44 CSS
px for a coarse pointer ([Apple](https://developer.apple.com/design/human-interface-guidelines/accessibility)
uses 44 pt; Material 48 dp; [WCAG 2.5.5](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html)
44 px at AAA) and at least 24 × 24 CSS px, or equivalent spacing, for a fine
pointer ([WCAG 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html), AA).
Measure the clickable box, not the drawn glyph: icon buttons, close controls,
checkboxes, pagers, and info buttons are the usual offenders.

The hit area can grow without changing the drawing. A transparent `::before` or
`::after` inset by a negative amount extends a positioned control; an ancestor
with `overflow: hidden` clips it, and overlapping extensions resolve to whichever
paints last. Rows packed too tightly for invisible extensions need to actually
grow, usually only under `@media (pointer: coarse)` so mouse layouts keep their
density.

| Observed behavior | Investigate | Useful repair |
| --- | --- | --- |
| The whole phone layout looks zoomed out and every target is small | Some content is wider than the viewport, so the browser scales the page | Find the element forcing width; a flex child may need `min-inline-size: 0`, a grid track `minmax(0, 1fr)`. Fix this before resizing controls. |
| A tap lands on the neighbor or nothing | An extended hit area is clipped, covered by a later sibling or a fixed bar, or the gap between items belongs to no control | Let the control own its padding instead of spacing items apart; lift the extension above siblings; keep fixed bars from covering content. |
| Tab stops twice on one visible button | A link wraps a button (or the reverse), nesting interactive elements | Render one element: a link styled as a button (`asChild` in Radix-style components). |
| A clickable card or `div` works with a mouse only | The handler is on a non-interactive element | Use a button or link with the right role and pressed or expanded state. |

To check, emulate a touch device and first confirm `matchMedia('(pointer: coarse)')`
is true; otherwise the run measures a mouse layout. After entrance animations
settle, call `document.elementFromPoint` at points just inside a 44 px square
around each control's center and require, at every point, the control, its
descendant, or an element that activates it: a native checkbox or radio is also
hit through its associated `<label>` (in `input.labels`), which is not its
descendant even when it wraps the input. Where the mapping is unclear, tap the
point and assert the intended control's state changed. Covered and undersized
controls both fail. Pair it with a check that the
fine-pointer layout keeps its intended size when that matters.

## Accept what people actually type

Apply [Postel's principle](https://www.rfc-editor.org/rfc/rfc9413.html) to people,
not peers: accept the variations a person plausibly means, then store, link, and
display one canonical form so the leniency does not spread. When input cannot be
read, say so; silently substituting a different value is worse than an error.

| Input | Failure seen | Remedy |
| --- | --- | --- |
| Search text | Case, accents, curly apostrophes, punctuation, a trailing comma, or word order returned nothing | Fold the query and the searched text the same way: lowercase, strip combining marks after NFD normalization, drop apostrophes, turn other punctuation into spaces, collapse whitespace. Match every word in any order. Keep a case where a nonsense word still matches nothing. |
| Search with a query language (FTS, Lucene-style) | Ordinary text such as a filename or `key: value` raised a syntax error | Run the query as syntax first; if the parser rejects it, retry once with each word quoted as a literal. Valid syntax keeps its meaning. Clients that relied on the error see a contract change. |
| Addresses, slugs, and IDs in URLs | Wrong case or spacing hit a bare 404, or silently loaded a different record | Look up case- and space-insensitively and redirect to the canonical URL. For an unknown value, return a real not-found response that names what was not found and links to the likely page. |
| Numeric fields | `type="number"` let the browser discard or blank text: in Chromium, typing `1.2k` saved `1.2`; other engines report an empty value that schemas may coerce to `0` | Use a text input with `inputmode="decimal"` and an explicit parser that accepts surrounding spaces, a currency sign, valid grouping, and `%` where it fits. Refuse anything else with a message, keep the previous value, and feed the same parsed value to derived totals. Spin buttons and arrow-key stepping go away; decide whether that matters. |
| Keyboard shortcuts | A shortcut worked only in one letter case | Compare keys case-insensitively when case carries no meaning; ignore events during IME composition and while focus is in a text field. |

To check, drive the real input with a table of plausible variants and their
expected results, and include plain input that must store exactly what it
stored before.

## Acknowledge actions and waiting

People notice a gap between action and response well before a second passes;
around 400 ms is a useful bound for feedback ([Doherty and Thadani, 1982](https://lawsofux.com/doherty-threshold/)).

- **Confirm in place.** When an action succeeds, briefly animate the element it
  changed (a short scale pulse or fading ring on `transform` and `opacity`) and
  keep a non-motion signal: text, state, or a polite live region. Pulse only on
  accepted actions; a refusal needs its own feedback.
- **Navigation.** Show route-level loading UI as soon as navigation starts
  (Next.js `loading.tsx`, a router's pending state) instead of leaving the old
  page unchanged. A skeleton should match the page it replaces and be announced
  politely.
- **Refresh in place.** When new results replace old ones, mark the old content
  stale after a short delay (about 100–150 ms, so fast responses do not flash),
  set `aria-busy` on it, and announce the status from a live region outside the
  busy content. Keep the controls usable so people can change their mind.

To check, delay the server response (for example 1.5 s), perform the click, and
require the indicator within 400 ms. Run the same check against the build before
the change to confirm it fails there.

## Keep people oriented through change

- **Expand the same element.** When a card opens into a detail view, a shared
  element transition (`view-transition-name`; React `<ViewTransition>`; for
  multi-page sites `@view-transition { navigation: auto; }`) keeps the clicked
  thing in view. Names must be unique on each page. Browsers without support
  just navigate. Disable it with reduced motion.
- **Reveal with a mask.** `clip-path: inset(...)` can wipe content in from the
  edge it relates to. `none` does not interpolate with `inset()`; start from a
  clipped inset and end at `inset(0)`, then remove the clip.
- **Crossfade icons.** Keep both icons stacked and fade between them (opacity,
  a few pixels of blur, a slight scale) instead of swapping in one frame. Rotate
  a single glyph for disclosure. Expose state through `aria-pressed` or
  `aria-expanded`, not the icon.
- **Stage the focus.** While one item is active among many (a map pin, a list
  row), fade the others back with opacity (`:has([data-active])` works) and
  leave them clickable. A transition reverses smoothly as the pointer moves.

To check, perform the action and read `element.getAnimations()` or
`transitionrun` events during it, plus the end state's computed values; then
repeat with reduced motion emulated and confirm the action still completes.

## Progress, emphasis, and choice

- **Goal gradient.** Show how much is left ("3 / 33 levels · 30 to go") and
  per-section counts. Animate a progress fill when it changes, not on every
  load. Check its rendered geometry: a shared class rule once collapsed a fill
  to zero height while the element was present and correct in markup.
- **One distinct primary action.** Emphasis works only while it is rare. If the
  filled accent style marks both the selected tab and the call to action, the
  action no longer stands out. Label a recommended choice in text, not color
  alone.
- **Fewer equal-weight choices.** Offer a recommended default and group or
  defer rare options.
- **Gestures.** Rubber-band resistance and velocity-based dismissal matter only
  on custom drag surfaces; prefer the platform or library behavior. As a tuning
  start, dismiss above roughly 0.5 px/ms or past about a quarter of the
  distance. Desktop emulation does not establish how a gesture feels on a phone.

## Evidence

Prove each check can fail: run it against the build before the change and watch
it fail for the reason it names. Touch emulation, slow-network emulation, and a
single browser engine each leave a stated gap (physical touch, production
latency, other engines). Record those limits rather than implying coverage.
