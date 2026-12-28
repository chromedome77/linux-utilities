# Linux Utilities

Find a command by keyword with [`tools`](tools). Pack files into a ZIP, check the contents and send it through Gmail with [`mailme`](mailme).

[Download source ZIP](https://github.com/chromedome77/linux-utilities/archive/refs/heads/main.zip) · [Try it locally](#try-it-locally) · [Browse all 22 commands](#command-catalog)

![Terminal example of tools finding mailme and a dry run giving two files with identical names distinct ZIP entries](docs/preview.svg)

**Two commands ship here.** The [command catalog](#command-catalog) also covers 20 commands installed separately across the Linux and Nautica OS projects.

> **Alpha** · Tested on Arch Linux. Interfaces may change.

## Try it locally

With Python 3 available, open the extracted repository directory, search the menu and preview an attachment. These examples run without installing anything or sending email.

```sh
chmod +x tools mailme
./tools mail </dev/null
./mailme --dry-run README.md
```

When two files would have the same ZIP entry, `mailme` adds a number, such as `notes (2).txt`. This keeps the second file’s absolute path out of both the archive and the message. Use `-n` or `--dry-run` to check the names before sending.

## Command catalog

### Included here

| Command | What it does | Example |
| --- | --- | --- |
| [`tools`](tools) | Finds and runs registered utilities by name or keyword. | `tools mail` |
| [`mailme`](mailme) | Packages files and folders and sends them through Gmail. | `mailme -n notes.txt` |

`emailme` is an alias for `mailme`. The count treats aliases, subcommands and shell built-ins as part of their parent command.

### Installed separately

These commands come from other projects or desktop packages. Cloning this repository leaves them untouched. To check whether a command is available, run `command -v` followed by its name.

| Area | Command | What it does |
| --- | --- | --- |
| Mail | `receivemail` | Reads the Gmail inbox using the account configured by `mailme`. |
| Archives | `roller` | Creates, lists, tests and extracts archives. |
| Packages | `ppm` | Inspects Linux packages and builds or installs Pacific packages. |
| Scripts | `run-script` | Runs a shell script in its own directory and opens a terminal when needed. |
| System | `tidefetch` | Prints a system summary with a choice of color themes. |
| System | `pacific-net` | Reports network status, radio settings and device counts. |
| System | `pacific-cpu-limit` | Checks and adjusts processor speed, power and temperature limits. |
| Desktop | `pacific` | Builds, checks, converts, installs and runs Pacific apps. |
| Desktop | `pacific-admin` | Shows a command for approval before running it with administrator privileges. |
| Desktop | `pacific-cocoa` | Lists, registers and opens Cocoa apps. |
| Desktop | `pacific-control` | Drives desktop tests from the terminal using Pacific Pilot. |
| Desktop | `pacific-native` | Starts a private desktop and manages Native preferences, extensions and pending work. |
| Diagnostics | `pacific-native-check` | Checks the installed desktop files, assets and layout. |
| Diagnostics | `pacific-check-browser` | Checks that the desktop opens a test page in a browser. |
| Recovery | `pacific-sentinel` | Tracks working desktop versions and restores packages or settings after a failed start. |
| Recovery | `lifeline` | Checks system health and provides a local recovery console. |
| Login | `pacific-login` | Shows or changes the login screen selected for the next restart. |
| Updates | `pacific-update` | Submits a local Native package to the update service for verification and installation. |
| Updates | `pacific-autoupdate` | Reviews available updates and manages the automatic update schedule. |
| Shell | `shoal` | Starts an interactive shell with suggestions, folder shortcuts, aliases and keyring access. |

## Set up the two included commands

Clone this repository into `~/Tools`. The commands use Python 3. Gmail setup needs `secret-tool` from `libsecret` and an unlocked keyring. Spotlight launchers use `foot`. System-wide installation uses Pacific Admin or `pkexec`.

1. Review the executable files in `~/Tools`. Everyone on the machine can read installed copies. Keep credentials and personal data out of these files.
2. Run `./tools` in that folder. Approve the copy to install commands in `/usr/local/bin` and Spotlight launchers in `/usr/local/share/applications`. Use `./tools --sync` to synchronize without opening the menu. The installer preserves system commands and other accounts’ tools.
3. Run `mailme password` and enter the Gmail app password at the hidden prompt. The login keyring stores the credentials. Use `mailme --forget` to remove them.

By default, `mailme` sends to your own account. It accepts files, folders, patterns like `*.pdf` and comma-separated names like `a.txt,b.txt`. Use `--to ADDRESS` to choose a recipient, `-n` to preview, or `-t` for an interactive prompt.

## Add a tool

Place an executable in `~/Tools`, add the following metadata near the top and run `tools --sync`.

    # title: What Spotlight shows
    # about: One sentence for the menu
    # usage: name FILE...
    # keywords: words, to, find, it
    # icon: utilities-terminal
    # also: other names

## Tests

Run `python3 -m unittest` from the repository directory.

## License

Free to use, change and share for any noncommercial purpose, under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). Commercial use is not allowed.

Required Notice: Copyright 2026 chromedome77 (https://github.com/chromedome77/linux-utilities)
