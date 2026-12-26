# Linux Utilities

Just a good spot for me to keep these simple utils.

> **Status: Alpha.** This is where I store my projects in their current state. They are early versions: things can change or break, and they have only been used on Arch Linux so far.

Every executable file in this folder is a command. `tools` is the menu; it also copies new and changed commands to `/usr/local/bin` and their Spotlight launchers to `/usr/local/share/applications`, for every account of the computer.

The copies belong to the administrator, so copying asks for approval once. A program of the same name that is not yours stays as it is, and system commands are never hidden. Everybody can read the copies: no passwords or keys in a tool. Other accounts do the same with their own `~/Tools`.

- `mailme FILE...` zips and mails files to yourself through Gmail. Also `*.pdf`, `a.txt,b.txt`, folders, `--to ADDRESS`, `-n` to only look, `-t` or `--interactive` for a prompt of its own. The old name `emailme` still works. First time: `mailme password`, or `mailme password abcd efgh ijkl mnop`. The app password is kept in the login keyring.
- `tools [WORDS]` finds and runs them.

A new tool: put an executable file here with these lines at the top, and start `tools` once (`tools --sync` only copies).

    # title: What Spotlight shows
    # about: One sentence for the menu
    # usage: name FILE...
    # keywords: words, to, find, it
    # icon: utilities-terminal
    # also: other names

On another computer: clone this into `~/Tools`, run `./tools`, allow the copying, then `mailme password`. It needs Python, `libsecret`, a keyring, `foot`, and `pkexec` for the copying. No address or password is ever in this folder, so none can be uploaded with it.

Tests: `python3 -m unittest`

## License

Free to use, change and share for any noncommercial purpose, under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). Commercial use is not allowed.

Required Notice: Copyright 2026 chromedome77 (https://github.com/chromedome77/linux-utilities)
