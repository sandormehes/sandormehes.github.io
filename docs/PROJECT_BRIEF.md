# zree — project brief

This records the decisions from the earlier website design discussion, recovered
on 14 December 2026. It is the continuity brief for work on either computer.
The latest refinements supersede the earlier light-background and large-type
concepts.

## Purpose

The website is the official artistic platform for **zree**, combining selected
work, a music and radio archive, current activities, and sonic experiments.
Within 30 seconds, visitors should understand: “I create music, DJ, and am open
to new opportunities.”

Support performances and DJ bookings, commissions, workshops, collaborations,
and intellectual exchange. Music and artwork lead the experience, supported by
radio and instrument design. Give visitors direct paths to listen and make contact.

## Identity and audience

Identity priority:

1. zree — musician and DJ.
2. Low End Depression — radio and musical curation.
3. Instrument design — tools and systems for sonic exploration.

Dead Reference is a featured project with external links. Keep Sandor Mehes to
necessary credits and administration. Software architecture, researcher as a
public identity, and Acre Recordings are excluded from the new public positioning.
Preserve academic material as a separate archive with existing URLs; selectively
draw on it for artistic instrument documentation.

Audience priority is promoters, curators and cultural organisations; artists and
musicians; collaborators; potential employers; researchers; software engineers;
then the general public. This does not imply separate navigation for every group.

## Content

Use English. Combine thematic collections with a chronological stream of current
activities on the homepage. Low End Depression establishes a monthly publishing
rhythm; other work appears when there is relevant material.

Include selected music, releases, DJ mixes, radio recordings and tracklists,
performances, instruments, demonstrations, sound experiments, generative work,
collaborations, workshops, and press materials. Selected creative notes can follow
later. Keep the biography reserved, with relevant portraits or documentation and
minimal private information. A conventional professional CV and personal blog
are outside the brief.

## Confirmed visual direction

The selected concepts combined computational material and experimental editorial
composition. The final refinements were:

- Dark-only backgrounds and a monochromatic palette.
- Quiet, regular-weight typography, with reduced size and weight.
- Generous negative space and an asymmetric editorial grid.
- Thin horizontal dividers and minimal text navigation.
- Computational artwork as the primary visual element.
- Subtle, purposeful motion.

The principle is **visual restraint surrounding computational complexity**.
Earlier examples with white backgrounds, heavy rules, or oversized bold wordmarks
are superseded. The earlier typeface suggestions were references, not final font
or licensing decisions.

## Current phase

The local environment and initial design study are established on `zree`. The
implementation includes the responsive static homepage, the Low End Depression
archive, and individual episode pages. Test Tone uses the artist-supplied title,
1 December guest-show context, and corrected 31-track list. The episode embeds
the recording on Mixcloud and uses the original broadcast poster. Private mockup sample data
is not used as published episode content.

`DESIGN_SYSTEM.md` separates approved direction from the initial measurable
specification. Numeric values are an initial working proposal, not a claim that
the user previously approved exact tokens.

The first implementation keeps the existing static delivery. Astro, TypeScript,
and content collections were proposed; adopting them remains a separate framework
migration. See `ARCHITECTURE.md` for the current boundaries, private artwork
integration, and preserved historical archive.

## Storage and publication

Keep text briefs, design rules, and project instructions in Git. Keep draft
artwork, visual references, rendered mockups, and visual experiments in the sibling
private workspace. A public development branch does not make drafts private.
Approved artwork exports can enter the site deliberately during implementation.

Publishing or merging into `master` is separate from design development.
