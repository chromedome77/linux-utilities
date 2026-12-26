# Tools

Every executable file in this folder is a command. `tools` is the menu; it also puts each command on the PATH and into Spotlight.

- `mailme FILE...` zips and mails files to yourself through Gmail. Also `*.pdf`, `a.txt,b.txt`, folders, `--to ADDRESS`, `-n` to only look, `-t` or `--interactive` for a prompt of its own. The old name `emailme` still works: Finder in Native up to 0.4.0-29 calls it. First time: `mailme password`, or `mailme password abcd efgh ijkl mnop`. The app password is kept in the login keyring.
- `tools [WORDS]` finds and runs them.

A new tool: put an executable file here with these lines at the top, and start `tools` once.

    # title: What Spotlight shows
    # about: One sentence for the menu
    # usage: name FILE...
    # keywords: words, to, find, it
    # icon: utilities-terminal
    # also: other names

On another computer: clone this into `~/Tools`, run `./tools`, then `mailme password`. It needs Python, `libsecret`, a keyring and `foot`. No address or password is ever in this folder, so none can be uploaded with it.

Tests: `python3 -m unittest`
