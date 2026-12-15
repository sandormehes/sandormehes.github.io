# zree — first implementation

## Scope

The implementation includes the static homepage, the Low End Depression archive
at `/radio/`, and individual episodes at `/radio/<slug>/`. Music, Instruments,
Projects, About, and Contact remain homepage sections. Radio navigation opens the
archive, with ordinary links between pages and back to the homepage.

Keep the existing static delivery for this increment. HTML contains all essential
content and navigation, native CSS uses `docs/design-tokens.css`, and a small
JavaScript file adds the mobile menu and current-section state. Radio content is
rendered by a standard-library Python command into checked-in static HTML. There
is no application framework or package installation, and deployment still needs
no build step. A future Astro or TypeScript migration remains a separate decision.

## Files and boundaries

- `index.html`: the new artist homepage.
- `assets/css/zree.css`: the new layout and component styling.
- `assets/js/zree.js`: progressive navigation enhancements.
- `docs/design-tokens.css`: shared design values.
- `content/radio.json`: verified show and episode metadata, with provenance and
  editing instructions in `content/README.md`.
- `templates/radio/` and `scripts/radio.py`: the shared radio layout, archive,
  episode renderer, and content validation.
- `radio/`: generated, checked-in static pages. `make radio` renders them;
  `make check` detects stale pages. Removed slugs need a deliberate URL migration.
- `assets/css/radio.css`: radio archive, artwork, metadata, native audio, and
  tracklist layouts using the same design tokens.
- `archive.html`: the previous homepage, labelled as a historical archive.
- Existing academic HTML, CSS, JavaScript, media, downloads, and `CNAME` remain
  unchanged. Existing homepage fragments `#one` through `#four` resolve to the
  historical archive when JavaScript is available. The archive is also linked
  from the footer, including without JavaScript.

The new header does not import the historical jQuery, Skel, or icon dependencies.
The historical pages retain their existing files and relative URLs.

## Artwork

The tracked site uses the already-published Fields of Feedback image as a truthful
fallback. It can render without JavaScript, canvas, or private files.

The reviewed computational surface remains outside Git at
`../sandormehes-private/artwork/hero.js`. The local preview can inject this one
module into the homepage or radio episode response in memory. It does not modify the source HTML,
create symlinks, or copy artwork into the checkout. The module supplies its own
canvas, pause control, reduced-motion handling, and visibility lifecycle.

`scripts/dev.py serve` binds to `127.0.0.1`. Its only private asset endpoint is
`/__private__/hero.js`; it does not expose a directory or other private files.
`--without-private-artwork` disables the endpoint and injection. An ordinary static
host receives only the tracked fallback and never requests that private endpoint.
The private module must be transferred separately to another computer. Radio
episodes use their published episode or show artwork first; only episodes without
published artwork expose an optional local artwork slot.

Final artwork integration is separate from sharing this implementation. Keep the
illustrative procedural surface private until its publication is deliberately
approved.

## Content

Do not migrate the mockup's sample episodes or tracklist rows into the website.
Pages use confirmed positioning, truthful empty states, and existing documentation.
The first radio episode is Test Tone, using the artist's corrected 31-track list
and 1 December guest-show details from the earlier project discussion. No audio
URL or exact recorded duration has been supplied, so neither is invented. A native
audio player appears only when a public direct-file URL is provided; external
listen-back URLs are supported without automatically loading an embed.

Unknown dates and durations remain absent. Incomplete tracklists are explicitly
labelled as selections without invented running-order positions. User-supplied
text is escaped, links are validated, and rendering validates the whole catalog
before writing pages. The shared header works without JavaScript and keeps Radio
marked as the current page on the archive and episode pages.

Listening destinations and a preferred booking address can be wired once supplied.
Until replaced, contact uses the address already published on the historical site.

## Verification

`make check` verifies the pinned runtime, whitespace, and radio page freshness.
`make test` checks radio content validation, escaping, ordering, playback states,
and repeatable generation. It also checks that the optional private module remains
isolated, HEAD responses are consistent, and previewing never changes source files.
Browser verification covers desktop/mobile layout, menu and keyboard navigation,
reduced motion, the no-JavaScript fallback, and preserved academic destinations.

This implementation remains on `zree`; it does not change `master` or GitHub Pages
deployment settings.
