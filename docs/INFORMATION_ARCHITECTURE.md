# zree — information architecture

The first implementation uses homepage sections `#music`, `#radio`, `#instruments`,
`#projects`, `#about`, and `#contact`. They remain usable without JavaScript.
The route structure below is the intended later collection structure, once there
is verified content to populate it. The private episode mockup is not a real
published episode.

| Section | Proposed route | Purpose |
| --- | --- | --- |
| Home | `/` | Introduction, selected work, chronological current activities |
| Music | `/music/` | Productions, releases, DJ mixes, selected performances |
| Radio | `/radio/` | Low End Depression episode archive |
| Episode | `/radio/<episode-slug>/` | Recording, artwork, verified metadata, tracklist |
| Instruments | `/instruments/` | Instrument designs, demonstrations, documentation |
| Projects | `/projects/` | Dead Reference and selected collaborations |
| About | `/about/` | Reserved artistic biography and press materials |
| Contact | `/contact/` | Bookings, commissions, workshops, collaborations |

The wordmark provides the Home link. Use Music, Radio, Instruments, Projects,
About, Contact as primary navigation, with a labelled mobile disclosure.

## Homepage reading order

1. Compact wordmark and navigation.
2. Computational artwork, with short artist positioning in the same visual field.
3. Listen and Bookings & collaborations actions.
4. Latest verified Low End Depression episode and current activities.
5. A curated selection of music, instruments, and projects as content is supplied.
6. Quiet contact and credits footer.

Mobile preserves this semantic order. The artwork becomes a bounded composition
rather than a desktop image cropped across text. The introduction and primary
actions remain readily discoverable.

## Minimum content per item

- Music: verified title, type, publication date where relevant, approved image,
  and a real listening or release link.
- Radio episode: title, stable slug, verified date, recording or external listening
  link, artwork where available, and tracklist or a truthful unavailable state.
- Instrument: plain-language purpose, documentation, sound examples, and a link
  to a working demonstration when one exists.
- Project: concise description, the artist's role, credits, approved documentation,
  and external links where relevant.

Optional metadata stays absent until verified. Private mockups may use explicitly
labelled placeholders, which must not be copied into production as facts.

## Academic archive

Preserve existing root HTML paths, downloadable publications, audio examples,
and their relative asset paths. Academic publications stay outside primary
navigation. They are publicly reachable historical material; “unlisted” does not
mean private. Selective links from relevant instrument projects are appropriate.

Any later migration needs an explicit URL inventory and link verification before
replacing the existing homepage. Preserve the existing custom domain configuration.

The first homepage replacement preserves the previous homepage as `archive.html`
and leaves all academic detail pages and assets untouched. The footer provides
an archive link; legacy homepage fragments also resolve there with JavaScript.
