"""The translation of bwjail, on any system. What the jail holds back is tried in escape/freebsd.py."""
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import json
from pathlib import Path
import subprocess
import sys
import unittest

FILE = Path(__file__).resolve().parent/"bwjail"
spec = spec_from_loader("bwjail", SourceFileLoader("bwjail", str(FILE)))
jail = sys.modules["bwjail"] = module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(jail)
WORDS = ["bwrap", "--unshare-all", "--cap-drop", "ALL", "--clearenv"]


class Translation(unittest.TestCase):
    def refused(self, *words, start=WORDS, program=("--", "/x")):
        with self.assertRaises(jail.Refused, msg=words):
            jail.plan([*start, *words, *program])

    def test_unknown_or_unsafe_words_stop_the_start(self):
        for words in (["--frob"], ["--ro-bind-fd", "5", "/x"], ["--cap-add", "ALL"], ["--dev-bind", "/dev", "/dev"], ["--dev-bind", "/home", "/home"],
                      ["--bind", "/home/a/../b", "/x"], ["--bind", "/", "/"], ["--ro-bind", "//", "/x"], ["--tmpfs", "/"], ["--bind", "home", "/x"], ["--setenv", "A"]):
            self.refused(*words)
        self.refused(program=("--", "sh"))
        self.refused(program=())

    def test_every_wall_has_to_be_asked_for(self):
        for gone in ("--unshare-all", "--clearenv"):
            self.refused(start=[w for w in WORDS if w != gone])
        self.refused(start=["bwrap", "--unshare-all", "--clearenv"])

    def test_network_linux_files_and_gaps(self):
        self.assertFalse(jail.plan([*WORDS, "--", "/x"]).network)
        made = jail.plan([*WORDS, "--share-net", "--ro-bind", "/usr", "/usr", "--bind", "/home/a", "/home/a", "--seccomp", "9", "--", "/x", "--frob"])
        self.assertTrue(made.network)
        self.assertEqual([s[1] for s in made.steps], ["/compat/linux/usr", "/home/a"])
        self.assertEqual((made.argv, made.missing), (["/x", "--frob"], ["system call filter"]))
        with self.assertRaises(jail.Refused):
            jail.run(made, 1000)

    def test_a_mount_that_is_covered_later_is_left_out(self):
        made = jail.plan([*WORDS, "--ro-bind", "/h/a", "/h/a", "--ro-bind", "/h/ab", "/h/ab", "--bind", "/h/a", "/h/a", "--bind", "/h/a/c", "/h/a/c", "--ro-bind-try", "/gone", "/h", "--", "/x"])
        self.assertEqual([(s[2], s[3]["write"]) for s in jail.visible(made.steps, lambda p: p != "/gone")], [("/h/ab", False), ("/h/a", True), ("/h/a/c", True)])

    def test_the_command_line(self):
        def call(*words):
            return subprocess.run([sys.executable, "-B", FILE, *words], capture_output=True, text=True)
        shown = call("check", "--", *WORDS, "--", "/x")
        self.assertEqual((shown.returncode, json.loads(shown.stdout)["argv"]), (0, ["/x"]))
        for words in (("check",), ("check", "--", "ls"), ("run", "--user", "root", "--", *WORDS, "--", "/x")):
            self.assertEqual(call(*words).returncode, 125, words)


if __name__ == "__main__":
    unittest.main()
