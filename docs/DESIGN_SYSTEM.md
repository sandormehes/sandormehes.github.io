# zree — design system, initial specification

The creative direction below is settled. Numeric tokens and component details are
a first working specification to evaluate in the private design study. They may
be refined without reopening the artist positioning or dark-only direction.

## Colour

Use `design-tokens.css` as the machine-readable source for these starting values.

| Role | Value | Use |
| --- | --- | --- |
| Background | `#080808` | Entire page, including mobile navigation |
| Surface | `#101010` | Player and small supporting regions |
| Text | `#d8d8d8` | Body text, headings, links |
| Muted text | `#969696` | Supporting copy and metadata |
| Strong text | `#ededed` | Hover, active controls, focus |
| Rule | `#303030` | Decorative hairlines and separators |
| Control boundary | `#777777` | Controls that need a visible outline |

Do not use the low-contrast rule colour for text or essential control boundaries.
Use shapes, text, underlines, and state attributes alongside colour. Verify at
least 4.5:1 for normal text and 3:1 for essential graphics and control boundaries
against their actual backgrounds.

## Typography

Use a regular system grotesk for the initial review: `Helvetica Neue`, Helvetica,
Arial, sans-serif. Metadata uses the system monospace stack. This keeps the study
independent of third-party font requests and unapproved commercial font licences.
Choose any permanent typeface deliberately during the foundation phase.

| Role | Desktop | Mobile | Weight / line height |
| --- | --- | --- | --- |
| Wordmark | 30px | 26px | 400 / 1 |
| Page title | 28px | 24px | 400 / 1.25 |
| Section title | 20px | 19px | 400 / 1.4 |
| Introduction | 20px | 18px | 400 / 1.55 |
| Body | 16px | 16px | 400 / 1.65 |
| Navigation | 14px | 16px | 400 / 1.4 |
| Metadata | 13px | 13px | 400 / 1.5 |

Keep headings in sentence case and `zree` lowercase. Avoid ultra-wide letter
spacing, heavy weights, overlapping letters, and oversized marketing headlines.
Use hierarchy through placement and space. Body copy is left-aligned and normally
limited to 60–68 characters per line.

## Space and grid

- Space scale: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128px.
- Desktop: a 12-column editorial grid, 24px gutters, maximum 1320px content width,
  and 48–64px outer margins where space permits.
- Tablet, below 960px: simplify to a six-column composition and 32px margins.
- Mobile, below 640px: a single reading column, 24px margins, and 48–64px between
  sections. Preserve breathing space without pushing all useful content below
  the first screen.
- Keep computational imagery visually dominant, roughly two-thirds of the desktop
  hero field. Position short introductory copy asymmetrically in the remaining
  space. On mobile, give the artwork its own region before the compact introduction.
- Use 1px rules between major sections and archive rows. Surfaces stay square;
  do not turn the archive into a repeated grid of rounded cards.

Breakpoints are driven by readable content; verify 390px mobile and 1440px desktop
first, then intermediate widths and 200% zoom.

## Artist page layout

Use the shared `page-heading` and `editorial-section` grid for artist subpages.
Place the title and section labels on the left and the introduction and content
on the right. Optional decorative canvases span both columns below the introduction.
Music has a title only. About uses the same grid without a canvas. Detail pages share a back link and
`detail-heading`. Keep square episode covers in the content grid alongside
playback details. On narrow screens the player or listening link precedes the cover.
The homepage keeps its asymmetric hero and the historical pages keep their layout.

## Navigation and actions

The wordmark links home. The main navigation is Music, Radio, Instruments,
Projects, About, Contact. Mark the current page with a short underline and
`aria-current="page"`. Mobile navigation uses a labelled Menu button, exposes its
expanded state, and keeps the same reading order. An overlay implementation must
manage focus and support Escape; an in-flow disclosure is simpler.

Lead with **Listen** and **Bookings & collaborations** on the homepage. Underline
text actions; small arrows may reinforce direction but cannot replace labels.
Use generous clickable padding, aiming for a 44px target even when the visible
label is restrained. Keyboard focus is a clear, offset 2px light outline.

## Artwork and image treatment

Use monochrome computational forms, documentary photographs, and precise
instrument diagrams. The interface provides quiet framing. Keep artwork distinct
from controls and do not overlay body copy onto dense forms.

The private study may use a procedural wire surface to explore scale and density.
It is a visual experiment, not final identity artwork or an audio-reactive system.
The eventual generative identity should derive from original sound material,
physical models, or algorithms with a specific relationship to the work.

Keep unapproved imagery outside Git. When approved assets enter the site, provide
responsive sizes, preserve aspect ratios, and give informative images useful alt
text. Decorative graphics must not carry essential information.

## Radio archive

Use editorial rows divided by hairlines. Each episode exposes its title, date,
station where relevant, duration if known, and an action to open the episode.
Group by year when the archive needs it. Search and filters appear only when real
content justifies them. Do not populate sample rows with invented release facts.

On mobile, stack title and metadata inside each row. Let long titles wrap; avoid
horizontal scrolling and tiny condensed text.

## Episode and audio

Provide a title, verified metadata, artwork, deliberate playback control, tracklist,
and any applicable credits. Use native audio or an accessible enhancement with
clear play/pause, seek, time, and volume controls. Load media metadata or audio
only when appropriate; never autoplay.

The episode remains readable if audio is unavailable. Use a truthful empty state
until a recording is supplied. Placeholder tracklist rows in a private study are
explicitly labelled and are not publishable content.

## Motion

Use 160–240ms for small state transitions. Artwork motion, where enabled, should
be slow and restrained. Provide an accessible pause control. Respect
`prefers-reduced-motion: reduce` by rendering a still composition and removing
nonessential transitions. Pause animation offscreen or when the tab is hidden.
Avoid flashing, cursor trails, scroll hijacking, and loading theatrics.

## Review criteria

The initial study should demonstrate a desktop and mobile homepage, radio archive,
episode layout, and token/component specimen. Confirm the type stays quiet while
remaining readable, artwork leads without obscuring navigation, and the archive
can handle long real titles. Verify keyboard interaction, focus visibility,
reduced motion, mobile overflow, and console errors in the browser.

The study is not the production rebuild. Content completion, media playback with
real recordings, framework selection, full accessibility validation, and migration
of preserved URLs remain implementation work.
