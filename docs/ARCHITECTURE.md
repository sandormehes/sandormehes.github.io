# zree — first implementation

## Scope

The first implementation translates the reviewed design into a static homepage
with Music, Radio, Instruments, Projects, About, and Contact sections. The section
links work as ordinary HTML anchors. Separate collection and episode routes remain
future work once verified content is available.

Keep the existing static delivery for this increment. HTML contains all essential
content and navigation, native CSS uses `docs/design-tokens.css`, and a small
JavaScript file adds the mobile menu and current-section state. There is no
application framework, build step, or package installation. A future Astro or
TypeScript migration remains a separate architecture decision.

## Files and boundaries

- `index.html`: the new artist homepage.
- `assets/css/zree.css`: the new layout and component styling.
- `assets/js/zree.js`: progressive navigation enhancements.
- `docs/design-tokens.css`: shared design values.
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
module into the homepage response in memory. It does not modify the source HTML,
create symlinks, or copy artwork into the checkout. The module supplies its own
canvas, pause control, reduced-motion handling, and visibility lifecycle.

`scripts/dev.py serve` binds to `127.0.0.1`. Its only private asset endpoint is
`/__private__/hero.js`; it does not expose a directory or other private files.
`--without-private-artwork` disables the endpoint and injection. An ordinary static
host receives only the tracked fallback and never requests that private endpoint.
The private module must be transferred separately to another computer.

Final artwork integration is separate from sharing this implementation. Keep the
illustrative procedural surface private until its publication is deliberately
approved.

## Content

Do not migrate the mockup's sample episodes or tracklist rows into the website.
The first page uses only confirmed positioning, truthful empty states, and existing
instrument/project documentation. Listening destinations and a preferred booking
address can be wired once supplied. Until replaced, contact uses the address
already published on the historical site.

## Verification

`make check` verifies the pinned runtime and whitespace. `make test` checks that
the optional module remains isolated, only the fixed private module can be read,
HEAD responses are consistent, and serving a preview never changes source files.
Browser verification covers desktop/mobile layout, menu and keyboard navigation,
reduced motion, the no-JavaScript fallback, and preserved academic destinations.

This implementation remains on `zree`; it does not change `master` or GitHub Pages
deployment settings.
