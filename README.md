# Sandor Mehes website

Source for [www.sandormehes.com](https://www.sandormehes.com/), hosted in the
`sandormehes/sandormehes.github.io` repository. The site uses static HTML, CSS,
JavaScript, and published media. There is no package installation or build step
for the current site.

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
directly; refresh the browser after editing. External fonts, embeds, and contact
services may still require an internet connection.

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
