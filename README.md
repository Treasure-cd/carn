# carn

Track what's installed on your Linux machine, and why. Carn makes it easy to find all installed packages on your computer, along with their metadata, package manager and description.

![Carn desktop app](carn/public/screenshot.png)

## Requirements

- Python 3.12 or newer (developed and tested on 3.12).
- Linux only for now; Debian/Ubuntu is what's tested.
- The GUI additionally needs the system GTK/WebKitGTK bindings (see [GUI](#gui)).

## Install

### pipx (recommended)

The primary install target is pipx straight from GitHub:

```bash
pipx install git+https://github.com/treasure-cd/carn.git
```

This creates a command that works from any directory:

| Command | What it does |
|---|---|
| `carn` | Same as `python3 -m carn` (CLI). |

### GUI

The desktop app needs the `gui` extra and the system GTK bindings. A plain pipx environment can't see the system `gi` module, so install the Debian/Ubuntu packages and let the pipx environment use system site packages:

```bash
sudo apt install python3-gi python3-gi-cairo gir1.2-webkit2-4.1
pipx install --system-site-packages "carn[gui] @ git+https://github.com/treasure-cd/carn.git"
```

If you already ran the CLI install above, add `--force` to replace it.

`carn-gui` then opens the native desktop window with the Installed / Notes / Projects tabs. `carn-gui` and `python3 -m carn_gui.main` start the same app and share the database at `~/.local/share/carn/carn.db`. The `gui` extra pins `nicegui` to 4.0.0 and includes its `native` extra (pywebview).

### Development

For working on carn, clone the repo and install it editable inside a virtualenv. Debian-based systems (Ubuntu 24.04 and similar) block plain `pip install` outside a venv (PEP 668), so activate one first:

```bash
git clone https://github.com/treasure-cd/carn.git
cd carn
python3 -m venv --system-site-packages .venv  # only needed for the GUI
source .venv/bin/activate
python -m pip install -e .          # CLI only
python -m pip install -e '.[gui]'   # CLI + desktop GUI
```

`--system-site-packages` lets the venv see the system GTK bindings for the GUI; for CLI-only development, `python3 -m venv .venv` is enough.

## Features

- **Installed packages** — every package carn finds, with version, description, size, install date and source. Filter by source or status, search names, summaries, notes and tags, and optionally include base-system packages.
- **Annotations** — add a note (why it's installed), a status (`keep`, `review`, `remove`) and free-form tags to any package.
- **Notes** — a flat, searchable list of everything you've annotated, filterable by status.
- **Projects** — group packages by what they're for, so related packages stay together.
- **Two front ends** — `carn` for the CLI and `carn-gui` for the native desktop app.

## Usage

Run `sync` once first; the database starts empty.

From the project root (or use `carn` from anywhere after installing):

```bash
carn sync                              # scan all package managers into the db
carn list                              # software you installed yourself
carn list --all                        # ...plus base-system packages
carn list --source snap                # one source only (-s)
carn list docker                       # search name, summary, notes and tags
carn note apt docker-ce containers for local dev
```

If you're running from a checkout without installing, replace `carn` with `python3 -m carn`.

| Command | What it does |
|---|---|
| `sync` | Runs every available scanner and updates the database. Prints one status line per source. |
| `list [search]` | Shows packages. Default: ones you installed manually that are still installed, excluding OS baseline packages. |
| `list -a / --all` | Also includes baseline packages. |
| `list -s / --source` | Filters to one source, e.g. `apt`, `snap`, `flatpak`, `pipx`, `bin` or `appimage`. |
| `note <source> <name> <text>` | Adds or overwrites a note (quotes optional). Warns if the package hasn't been scanned yet, but still saves it. |

Status and tags are edited in the GUI for now; `note` only changes the note.

## How it works

- **Scanners** (`carn/scanners/`) fetch and parse one package manager each into `Package` objects. They know nothing about the database.
- **Core data** (`packages` table) is rewritten on every `sync`. Packages that disappear get a `removed_at` timestamp instead of being deleted.
- **Annotations** (`annotations` and `tags` tables) are what you add on top of a scan: a note explaining why something is installed, a status (`keep`, `review`, `remove`) and free-form tags. A scan never touches them, so they survive removing and reinstalling a package.
- **Projects** (`projects` and `project_packages` tables) group packages by the thing they're for, independent of source.
- **Default view** = `manual = 1` and `baseline` is not 1 (`NULL` still counts as yours); removed packages are hidden.
  - `manual`: you installed it, rather than it arriving as a dependency (apt: `apt-mark showmanual`; snap: a heuristic on snap type and apps).
  - `baseline`: it shipped with the OS (apt: first installed within 24h of the oldest `dpkg.log` event; snap: listed in `/var/lib/snapd/seed/seed.yaml`).
- The baseline is stored the first time a scan can determine it and never recomputed, because dpkg logs rotate. If a scan can't determine it, a later scan can still fill it in.

## Layout

```
carn/
├── __main__.py        # python3 -m carn
├── cli.py             # argparse commands
├── sync.py            # runs all scanners into the db
├── models.py          # Package dataclass
├── scanners/          # base.py, apt.py, snap.py, ...
└── db/                # schema.py, store.py (writes), queries.py (reads)

carn_gui/              # what carn-gui runs
├── main.py            # NiceGUI app and tabs
├── theme.py           # colors and global CSS
├── data.py            # GUI's bridge to the database
├── tabs/              # installed.py, notes.py, projects.py
└── components/        # package_picker.py
```

Run a single scanner to inspect its output: `python3 -m carn.scanners.apt`

The db lives at `~/.local/share/carn/carn.db`.

## Sources

apt, snap, flatpak, bin, appimage, pipx

## Contributing

Scanners for other distros (Fedora, Arch, ...) are welcome. To add one, subclass `Scanner` in [`carn/scanners/base.py`](carn/scanners/base.py), implement `scan()` to return `Package` objects, then register the scanner in `ALL_SCANNERS` in [`carn/sync.py`](carn/sync.py). The CLI and GUI pick it up automatically.

Open an issue or a pull request on [GitHub](https://github.com/treasure-cd/carn).

## License

MIT — see [LICENSE](LICENSE).

## Ideas / later

- Pin a package into the default view even if it's a baseline package (e.g. Firefox).
- Downloads scanner (pending): a more general downloads keeper for software-ish downloads and anything else, with Chromium and Gecko compatibility.
- Reverse search in the CLI (a relatively easy addition).
- Deleting packages from carn.
- Scanners for other Linux distros' package managers.
