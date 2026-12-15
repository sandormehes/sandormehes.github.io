# zree website

Source for [www.sandormehes.com](https://www.sandormehes.com/), hosted in the
`sandormehes/sandormehes.github.io` repository. The site uses static HTML, CSS,
JavaScript, and published media. There is no package installation or deployment
build step. A Python command renders radio metadata into checked-in HTML.

Development takes place on **`zree`**, created from `master`. Keep `master` as the
baseline; publishing or merging into it is a separate, explicitly authorized task.

From the repository folder, with Git, Make, and the Python version recorded in
[.python-version](.python-version) available:

```sh
make setup
make serve
```

Open <http://127.0.0.1:8000>. Stop the preview with Ctrl+C. Run `make check` before
committing and `make status` to inspect the checkout. The preview serves files
directly; refresh the browser after editing. The new homepage uses native HTML,
CSS, and JavaScript. Historical pages and their external embeds remain available
through the academic archive.

`make serve` optionally loads `../sandormehes-private/artwork/hero.js` in memory
for local review. That artwork is never copied into Git. Use
`make serve-public PORT=8002` to inspect the tracked site and its published artwork
fallback, or `make test` to verify preview isolation. See
[the architecture notes](docs/ARCHITECTURE.md) for the implementation boundaries.

The [Low End Depression archive](radio/index.html) and
[Test Tone episode](radio/test-tone/index.html) use the agreed editorial design.
Edit [the radio catalog](content/radio.json), then run `make radio` to regenerate
the pages. [The content guide](content/README.md) explains the fields, sources,
and missing-recording states. `make serve` renders the catalog automatically.

Keep unpublished artwork and mockups in **`../sandormehes-private/`**, outside this
checkout. Setup creates `artwork/` and `mockups/` there. Copy only deliberately
approved publication exports into the site's media folders.

See [the development guide](docs/DEVELOPMENT.md) for installing prerequisites,
setting up a second computer, synchronizing work, and checking what will be pushed.

The new artist website follows the recovered [zree brief](docs/PROJECT_BRIEF.md),
[design system](docs/DESIGN_SYSTEM.md), and
[information architecture](docs/INFORMATION_ARCHITECTURE.md). These document the
dark, restrained creative direction; visual studies remain in the private workspace.
Read [AGENTS.md](AGENTS.md) before continuing work in a new session.
