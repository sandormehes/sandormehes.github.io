# zree website

## Read first

Read `docs/PROJECT_BRIEF.md`, `docs/DESIGN_SYSTEM.md`, and
`docs/INFORMATION_ARCHITECTURE.md` before design or content changes. Use
`docs/ARCHITECTURE.md` for the current implementation boundaries and
`docs/DEVELOPMENT.md` for local setup and the two-computer Git workflow.

## Repository boundaries

- Develop on `zree`. Preserve `master`; do not commit, push, or merge into it.
- Keep unpublished artwork, mockups, and visual experiments outside this checkout,
  normally in `../sandormehes-private/`. Do not stage them or force-add ignored
  files. Text specifications and setup files can be shared through Git.
- Stage explicit file paths and inspect the staged diff before committing.
- Preserve existing academic URLs, media paths, and `CNAME` during the redesign.
- The current site is static HTML/CSS/JavaScript with a Python preview. Astro and
  TypeScript were proposed for a later foundation; they are not adopted here.
  Treat a framework migration as a separate architecture task.

## Identity and design

- The public identity is lowercase `zree`: musician and DJ, followed by Low End
  Depression and instrument design. Keep the academic archive out of primary
  navigation. Do not recast the website as an engineering portfolio.
- Use dark backgrounds throughout, monochrome imagery, regular-weight typography,
  generous negative space, asymmetric editorial layouts, and hairline dividers.
- The user rejected white backgrounds and loud, oversized typography. Preserve
  that refinement when using the earlier visual references.
- Computational artwork leads visually; the interface stays restrained. Avoid
  rounded card grids, neon accents, fake terminals, decorative waveform controls,
  autoplaying sound, and ornamental loading screens.
- Distinguish approved creative direction from initial numeric design tokens and
  provisional content. Do not invent release titles, episode dates, tracklists,
  bookings, affiliations, or current biographical claims.

## Implementation and verification

- Follow `.editorconfig`; avoid reformatting unrelated legacy files.
- Use semantic HTML, keyboard-accessible controls, visible focus, readable text
  contrast, and a single-column mobile reading order without horizontal overflow.
- Respect `prefers-reduced-motion`; the site must work with artwork motion paused
  and without a canvas. Audio always requires deliberate user playback.
- Run `make check` for tracked setup changes. For visual changes, inspect the
  affected pages in the browser at desktop and mobile sizes; verify navigation,
  focus, overflow, and console errors as relevant. Whitespace checks alone do not
  establish visual or accessibility correctness.
- Keep generative graphics separate from core navigation and content so they can
  be paused, omitted, or replaced without breaking the website.
