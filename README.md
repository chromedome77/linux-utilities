# Tools

Every executable file in this folder is a command. `tools` is the menu; it also puts each command on the PATH and into Spotlight.

- `emailme FILE...` zips and mails files to yourself through Gmail. Also `*.pdf`, `a.txt,b.txt`, folders, `--to ADDRESS`, `-n` to only look, `-t` or `--interactive` for a prompt of its own. `mailme` is the same command. First time: `emailme --setup`. The app password is kept in the login keyring.
- `tools [WORDS]` finds and runs them.

A new tool: put an executable file here with these lines at the top, and start `tools` once.

    # title: What Spotlight shows
    # about: One sentence for the menu
    # usage: name FILE...
    # keywords: words, to, find, it
    # icon: utilities-terminal
    # also: other names

Tests: `python3 -m unittest`
