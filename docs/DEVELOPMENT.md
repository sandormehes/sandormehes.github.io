# Development workflow

## Repository and site layout

- Remote: `https://github.com/sandormehes/sandormehes.github.io.git`
- Development branch: `zree`, created from `master` at
  `984691bf95ab4f53446ee08be54588c4c90eb4c2`.
- `master` is the baseline. This setup does not change it, merge into it, or change
  GitHub Pages settings. A push to `zree` shares source work; it is not a request
  to publish the website.
- Root `*.html` files are pages; `assets/css/` and `assets/js/` are served directly.
  `images/`, `publications/`, and `download/` contain published media and downloads.
- `assets/sass/` contains legacy stylesheet sources. The current CSS is already
  committed, and the preview does not compile Sass. Establish a separate, pinned
  Sass workflow before attempting to regenerate the existing stylesheets.
- `CNAME` records the existing custom domain. Preserve it during development.

The first `zree` implementation replaces only the homepage and adds isolated
styles/navigation. The previous homepage is preserved as `archive.html`; existing
academic detail pages and their assets retain their original URLs. See
`ARCHITECTURE.md` for the current implementation scope.

The Low End Depression archive is now available at `/radio/`, with episode pages
at `/radio/<slug>/`. `content/radio.json` and `templates/radio/` are the sources;
the generated HTML in `radio/` is checked in so GitHub Pages needs no build step.

## Prerequisites on each computer

Use a separate local clone on each computer. Do not copy `.git` between machines
or put the checkout in a live cloud-synced folder. GitHub is the source-code sync
point; keep private media in a separate storage or backup system.

Required tools are Git, Python **3.15.3** (pinned in `.python-version`), and Make
for the shortcut commands. This computer already has these tools. There are no
third-party Python or JavaScript dependencies to install and no virtual environment
is needed for the development commands.

On another Mac, install Apple's Command Line Tools if Git or Make is missing:

```sh
xcode-select --install
```

Install the exact Python version in `.python-version` using your normal Python
installer or version manager. For example, with an existing pyenv installation,
run these commands from the checkout:

```sh
pyenv install -s "$(cat .python-version)"
pyenv local "$(cat .python-version)"
python3 --version
```

Make uses `python3` by default. If needed, select an installed interpreter with
`make PYTHON=/absolute/path/to/python3 setup` and use the same override for
`check` and `serve`. Setup and checks reject a different Python version so both
computers use the same preview runtime. Change the pin deliberately in a future
commit when upgrading both computers.

Authenticate Git for GitHub HTTPS pushes on each computer, for example with an
existing GitHub CLI installation:

```sh
gh auth login --hostname github.com --git-protocol https
git config --local --replace-all credential.https://github.com.helper ''
git config --local --add credential.https://github.com.helper '!gh auth git-credential'
```

Run the local Git configuration commands from the checkout after cloning. They
select the authenticated GitHub CLI for this repository without changing global
credential settings; the empty helper resets inherited credential helpers for
GitHub. This is also the configuration used on the first computer.
Use GitHub's interactive authentication; keep credentials outside the repository.
Verify `git config user.name` and `git config user.email` before committing.
Set them locally if needed, using your own name and chosen GitHub email:

```sh
git config --local user.name "Your Name"
git config --local user.email "your-verified-email@example.com"
```

## First clone on the second computer

After the setup branch has been pushed, clone it directly:

```sh
git clone --branch zree https://github.com/sandormehes/sandormehes.github.io.git
cd sandormehes.github.io
make setup
make check
make serve
```

If the repository is already cloned, with no uncommitted changes, run
`git fetch origin`, then `git switch --track origin/zree` when no local `zree`
exists, or `git switch zree` when it does. Run `git pull --ff-only origin zree`
before `make setup`.

Setup is repeatable and applies only to the current clone. It requires `zree`,
creates the private folders, and sets local Git configuration:

- `pull.ff=only`: synchronization stops if histories diverge.
- `push.default=simple` and
  `remote.origin.push=refs/heads/zree:refs/heads/zree`: an unqualified `git push`
  targets `zree`.
- `core.autocrlf=false`: Git preserves file line endings; `.editorconfig` requests
  LF endings for edits. Avoid bulk reformatting the existing site files.

These settings live in `.git/config` and are recreated by setup on each computer.
Enable EditorConfig support in your editor. The Makefile requires literal tabs.

## Private artwork and mockups

The recommended layout on either computer is:

```text
workspace/
  sandormehes.github.io/       # Git checkout ("My website" on the first computer)
  sandormehes-private/         # outside the checkout
    artwork/
    mockups/
```

For a different private storage location, run:

```sh
python3 scripts/dev.py setup --private-dir "/absolute/path/to/private-work"
```

The setup command rejects a private location inside the checkout. Arrange a
separate private backup or private file sync between the computers; Git does not
transfer these folders. There are no symlinks to them in the site.

The reviewed hero artwork is a private module at `artwork/hero.js`. `make serve`
can load it through a fixed loopback-only preview endpoint, injecting its script
into the homepage response without changing any source files. Only that one module
is exposed; the private folders cannot be browsed through the server. Copy the
module separately through your private storage to review the same artwork on
both computers. Without it, the site uses an already-published archive image.

The same optional module can appear on radio episode pages with artwork slots,
when neither published episode nor show artwork exists. Published artwork takes
priority on episode pages.
Music, the radio archive, Instruments, Projects and Dead Reference also accept an optional
decorative canvas. Compatible modules append it to the element marked
`data-artwork-slot`. Public mode disables private artwork on every page.

For a custom private location, use `make setup PRIVATE_DIR="/path/to/private-work"`
and `make serve PRIVATE_DIR="/path/to/private-work"`. To inspect the exact tracked
site without private artwork, run `make serve-public PORT=8002` and open
`http://127.0.0.1:8002/`.

`.gitignore` also excludes reserved local directories, common editable design
formats, secrets, editor settings, and OS files as a fallback. It intentionally
allows public image, PDF, audio, and video exports. An unpublished PNG, PDF, or
similar export still belongs outside the checkout until approved for publication.
Never force-add private files. Ignore rules do not remove files already in history;
existing tracked media and `.DS_Store` files are unchanged by this setup.

## Daily work and switching computers

1. On the computer where you are starting work, confirm the worktree is clean and
   update `zree`:

   ```sh
   git status --short --branch
   git switch zree
   git fetch origin
   git pull --ff-only origin zree
   make serve
   ```

2. Edit the site and refresh <http://127.0.0.1:8000>. For a different port, use
   `make serve PORT=8001`. The server binds to this computer's loopback interface.
   Stop it with Ctrl+C. Without Make, use `python3 scripts/dev.py check` followed
   by `python3 scripts/dev.py serve --port 8000` from the root. A plain
   `python3 -m http.server` also serves the static site with its published fallback,
   but does not load the optional private artwork.

3. Check changes and stage only the intended files by their explicit paths:

   ```sh
   make check
   git diff --stat
   git diff
   git add path/to/changed-file
   git diff --cached --name-status
   git diff --cached
   git commit -m "Describe the change"
   git push origin zree
   ```

4. Verify the push before switching computers:

   ```sh
   git fetch origin
   git status --short --branch
   git rev-list --left-right --count HEAD...origin/zree
   git rev-parse HEAD origin/zree
   git ls-remote --heads origin zree master
   ```

   A completed sync has a clean worktree, `0 0` ahead/behind counts, and matching
   local `HEAD`, `origin/zree`, and remote `zree` hashes. Uncommitted files never
   transfer to the other computer. Leave a coherent commit pushed before moving.

If a pull or push reports divergence, stop and inspect `git log --oneline --graph
--all -12`. Save local work before reconciling; agree on which development changes
to keep. Do not force-push or merge into `master` to resolve a sync problem.

## What the checks cover

`make check` verifies the pinned Python version and checks staged and unstaged
diffs for whitespace errors. It also checks radio freshness, local targets, document policies
and media controls. It does not exercise external services or validate layout. Preview the affected pages and check the browser console and
network panel before committing content changes.

`make status` is read-only and shows branch tracking and remote URLs. Use the
explicit fetch and remote-verification commands above when checking synchronization.

`make test` uses Python's standard-library test runner to check optional-artwork
isolation, unchanged source files, private endpoint boundaries, and HTTP HEAD
responses. It starts temporary loopback servers. When the OS denies binding a port,
the tests use connected local sockets to exercise the handler. This fallback
does not verify TCP binding. No dependencies are installed.

## Adding or editing radio episodes

Read `content/README.md` for the content format and current sources. Edit the
catalog and templates, then run:

```sh
make radio portfolio
make check
make test
make serve
```

`make serve` renders radio pages before checking and starting the server. Review
`http://127.0.0.1:8000/radio/` and the affected episode at desktop/mobile sizes.
Stage the catalog, templates, sitemap, and regenerated HTML including the homepage together using explicit paths.
Both computers reproduce the same pages using the pinned Python version; rendering
does not make network requests or download audio or artwork.

Keep a published episode's slug stable. A new recording URL or tracklist correction
can update the existing page. The generator stops if a removed catalog entry would
leave an obsolete route, so redirects or intentional removals can be reviewed.
