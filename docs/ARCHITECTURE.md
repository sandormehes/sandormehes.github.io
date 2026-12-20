# zree — first implementation

## Scope

The implementation includes the static homepage, the Low End Depression archive
at `/radio/`, individual episodes at `/radio/<slug>/`, and the Dead Reference
project at `/projects/dead-reference/`. Music, Radio, Instruments, Projects and
About each have a dedicated page. Contact remains at `/#contact`.

Keep the existing static delivery for this increment. HTML contains all essential
content and navigation, native CSS uses `docs/design-tokens.css`, and a small
JavaScript file adds the mobile menu and current-section state. Radio content is
rendered by a standard-library Python command into checked-in static HTML. There
is no application framework or package installation, and deployment still needs
no build step. A future Astro or TypeScript migration remains a separate decision.

## Files and boundaries

- `index.html`: generated from `templates/portfolio/home.html` by `make portfolio`.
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
- `projects/dead-reference/index.html`: static project introduction and event archive,
  linked from `/projects/` and dated activity entries.
- `assets/css/dead-reference.css`: isolated project layout using shared design tokens.
- `archive.html`: the previous homepage, labelled as a historical archive.
- Academic URLs, media paths, downloads and `CNAME` are preserved. Existing homepage fragments `#one` through `#four` resolve to the
  historical archive when JavaScript is available. The archive is also linked
  from the footer, including without JavaScript.

## Artist pages

`scripts/portfolio.py` combines the shared layout and page templates under
`templates/portfolio/` with the music catalog, radio metadata and press text.
Run `make radio portfolio` after source changes. The checked-in HTML is usable
without JavaScript. The artist pages use local media and `assets/css/portfolio.css`.
The original WAV files are shared with the academic archive.

## Archive and browser policy

The archive uses the local icon font and `assets/css/archive.css`. Navigation
and WAV controls work without JavaScript. No pages load jQuery, Skel, the old
player or an external icon kit. Legacy script files remain on disk for URL
compatibility. The old contact section links to the artist contact section.
`assets/js/archive.js` adds a button for each YouTube example. Only a deliberate
click creates an iframe. Direct YouTube links remain usable without scripting.

Each document declares its content security policy before loading assets. The
default is deny, with local CSS and page-specific allowances for scripts and
media. Only video pages allow YouTube frames. The Test Tone WebP is a local copy
of the published Mixcloud cover. The radio template also allows the station's
fallback artwork and HTTPS recordings. Check any new media hosts against the
policy when editing the catalog.

The HTML policy cannot set frame-ancestors or HSTS. Verify HTTPS enforcement,
response headers, repository rules and deployment access separately at the host.
The read-only site-checks workflow runs on pushes and pull requests to `zree`
and has no deployment step.

## Artwork

The tracked site uses the already-published Fields of Feedback image as a truthful
fallback. It can render without JavaScript, canvas, or private files.

The reviewed computational surface remains outside Git at
`../sandormehes-private/artwork/hero.js`. The local preview can inject this one
module into the homepage, eligible radio episodes and the marked headers on
Music, Radio, Instruments, Projects and Dead Reference in memory. It does not modify the source HTML,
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
and 1 December guest-show details from the earlier project discussion. Mixcloud
provides the episode cover, recording duration and external listening page. A native
audio player appears only when a public direct-file URL is provided; external
listen-back URLs are supported without automatically loading an embed.

Unknown dates and durations remain absent. Incomplete tracklists are explicitly
labelled as selections without invented running-order positions. User-supplied
text is escaped, links are validated, and rendering validates the whole catalog
before writing pages. The shared header works without JavaScript and keeps Radio
marked as the current page on the archive and episode pages.

The Dead Reference archive uses the published programmes for the 10 and 18
December 2026 events, checked against project documentation and the final 1.5
event flyer. Set times describe the advertised programme, not an actual event log.
Unapproved artwork, internal production details and attendance figures remain
outside the public page.

The homepage links directly to the Mixcloud recording. Contact uses the address
already published on the historical site.

## Verification

`make check` verifies the pinned runtime, whitespace, radio page freshness,
local links, media controls and document policies.
`make test` checks radio content validation, escaping, ordering, playback states,
and repeatable generation. It also checks that the optional private module remains
isolated, HEAD responses are consistent, and previewing never changes source files.
Browser verification covers desktop/mobile layout, menu and keyboard navigation,
reduced motion, the no-JavaScript fallback, and preserved academic destinations.

This implementation remains on `zree`; it does not change `master` or GitHub Pages
deployment settings.
