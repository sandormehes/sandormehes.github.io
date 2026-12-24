# Radio content

`radio.json` contains public, artist-approved show and episode metadata. Keep draft
artwork and private recordings outside the checkout. The renderer never downloads
or copies media files; published artwork and recordings can use stable HTTPS URLs.

## Current sources

- Show identity, station, and published show-artwork URL: the
  [official Lahmacun listing](https://www.lahmacun.hu/shows/low-end-depression),
  checked on 15 December 2026.
- **Test Tone**: the artist's earlier Low End Depression project discussion supplies
  the title, 1 December guest-show context, and corrected 31-track list. The most
  recent corrected list takes precedence over earlier drafts; supplied spelling,
  punctuation, and running order are preserved.
- [Test Tone on Mixcloud](https://www.mixcloud.com/zreehun/low-end-depression-test-tone/)
  supplies the recording and duration (1:37:35), checked on 19 December 2026.
  The episode embeds the Mixcloud Mini player. The artist-supplied broadcast
  poster is stored at `/images/test-tone-poster.webp`.

## Updating the archive

Edit `content/radio.json`, run `make radio`, then review the generated pages under
`radio/`. Run `make check` and `make test` before staging the source and generated
pages together. `make serve` renders the catalog before starting the local server.
GitHub Pages serves the checked-in HTML directly; no deployment build is needed.

Each episode needs:

- `slug`: a unique, stable lowercase slug with hyphens.
- `title`: the confirmed episode title.
- `source_url`: the public source for the show or episode.
- `date`: confirmed `YYYY-MM-DD` broadcast date, or null when unknown.

Optional fields:

- `description` and `credits`: plain text; separate paragraphs with a blank line.
- `duration_seconds`: the verified recording duration, or null.
- `audio_url`: a public direct audio-file URL, or null. A native player appears
  only when this is supplied, with no autoplay and no initial media preload.
- `listen_url`: an external listen-back page when the recording is hosted elsewhere.
- `image`: an approved published image object with `url`, `alt`, and optional
  `caption`. The public show artwork is used when episode artwork is absent.
- `tracklist`: ordered objects with `artist`, `title`, and optional `release`/`label`.
- `tracklist_complete`: true for a full running order; false labels a partial list
  as “Selected tracks” and does not invent track positions.
- `tracklist_url`: an optional link to a separately published tracklist.

Missing dates, durations, artwork, and tracklists are never inferred. Avoid signed
temporary audio URLs, credentials, or links to local private files. A published
recording URL can be added later without changing the episode slug.

Do not silently remove or rename an existing slug. The renderer refuses to leave
behind an obsolete generated route; add an intentional redirect or preserve the
page as part of a separate URL migration. It also refuses to overwrite manually
maintained pages.

## Generated files

`scripts/radio.py` combines this catalog with `templates/radio/` to generate the
archive at `/radio/` and episodes at `/radio/<slug>/`. Generated HTML is marked
with a source comment. Edit the catalog or templates, rather than generated HTML.
`make check` reports when generated pages are stale.

## Music and artist pages

Edit `music.json` for selections. A mix references a radio episode by slug
and adds a listening note. Set `featured_episode` to a selected mix's slug to
link Listen on the homepage to its episode and put it first on Music. That mix
also supplies the Music sharing image. Use a Mixcloud show URL or a direct
audio URL for inline playback. Omit the field to feature the first selection.
With no mixes, the homepage links to the radio archive.

Performances use title, date, venue, role and URL.
Productions use title, date, URL and an optional role. Use confirmed releases
only. The section stays hidden while the list is empty.

The short and long biographies come from the downloadable `press.txt`.
Keep the section headings and contact line order. The instrument examples use
existing WAV files documented in NIME 2017, DAFx 2016 and DAFx 2017. Fields
of Feedback is credited as a performance, with design by Robin Renwick.
The artist's public [Mixcloud profile](https://www.mixcloud.com/zreehun/)
and the two Dead Reference programmes supply the music and biography context.

Run `make radio portfolio` and `make check`. Review the generated artist pages
at /, /music/, /instruments/, /projects/ and /about/ before committing.
Edit the homepage in `templates/portfolio/home.html` and the project index in
`templates/portfolio/projects.html`. The homepage lists the three newest dated
performances, productions and radio episodes across both catalogs.

Instrument sample labels and local WAV paths live in `samples.json`.
The portfolio generator reads WAV headers to display durations without loading
audio in the visitor's browser. Keep sample keys aligned with the instrument
template. Run `make radio portfolio` after adding an episode to refresh both
the public pages and `sitemap.xml`. Shared links use the host from `CNAME`.
