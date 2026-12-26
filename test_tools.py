"""python3 -m unittest, in this folder. No mail leaves the computer: a stand-in takes the place of Gmail."""
import email, importlib.machinery, importlib.util, io, os, tempfile, unittest, zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock


def load(name):
    loader = importlib.machinery.SourceFileLoader(name, str(Path(__file__).parent/name))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader))
    loader.exec_module(module)
    return module


import sys; sys.dont_write_bytecode = True
E, T = load("mailme"), load("tools")


class Case(unittest.TestCase):
    def setUp(self):
        self.old, self.tmp = os.getcwd(), tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)
        for name, text in {"a.txt": "A", "b.txt": "B", "c,d.txt": "CD", "[x].md": "X", "dir/one": "1", "dir/sub/.two": "2", "other/a.txt": "OA"}.items():
            Path(name).parent.mkdir(parents=True, exist_ok=True)
            Path(name).write_text(text)

    def tearDown(self):
        os.chdir(self.old)
        self.tmp.cleanup()

    def names(self, *words):
        return [i.name for i in E.find(words)]


class Mailme(Case):
    def test_ways_of_naming(self):
        self.assertEqual(self.names("a.txt"), ["a.txt"])
        self.assertEqual(self.names("a.txt,b.txt, dir"), ["a.txt", "b.txt", "dir"])
        self.assertEqual(self.names("*.txt"), ["a.txt", "b.txt", "c,d.txt"])
        self.assertEqual(self.names("a*,b*", "a.txt"), ["a.txt", "b.txt"])
        self.assertEqual(self.names("c,d.txt", "[x].md"), ["c,d.txt", "[x].md"])

    def test_missing_sends_nothing(self):
        with self.assertRaisesRegex(E.Problem, "nope"):
            E.find(["a.txt,nope"])

    def test_zip(self):
        os.symlink("/etc/passwd", "dir/link")
        name, data, rows, skipped = E.attachment(E.find(["dir"]))
        box = zipfile.ZipFile(io.BytesIO(data))
        self.assertEqual((name, box.namelist(), len(skipped)), ("dir.zip", ["dir/one", "dir/sub/.two"], 1))
        self.assertEqual(box.read("dir/sub/.two"), b"2")

    def test_same_names_and_overlap(self):
        os.chdir("dir")
        rows, _ = E.contents(E.find(["../a.txt", "../other/a.txt", ".", "one"]))
        self.assertEqual(len({n for _, n in rows}), 4)
        self.assertFalse([n for _, n in rows if n.startswith(("/", "..")) or ".." in n.split("/")])

    def test_from_the_root_as_finder_does(self):
        paths = [os.path.abspath(p) for p in ("a.txt", "dir")]
        os.chdir("/")
        self.assertEqual([n for _, n in E.contents(E.find(paths))[0]], ["a.txt", "dir/one", "dir/sub/.two"])

    def test_archive_goes_as_it_is(self):
        Path("x.zip").write_bytes(b"PK")
        self.assertEqual(E.attachment(E.find(["x.zip"]))[:2], ("x.zip", b"PK"))

    def test_too_big_stops_early(self):
        Path("big").write_bytes(os.urandom(5_000_000))
        with mock.patch.object(E, "LIMIT", 2_000_000), self.assertRaisesRegex(E.Problem, "More than"):
            E.attachment(E.find(["big"]))

    def test_whole_way(self):
        sent = []
        class Server:
            def send_message(self, mail): sent.append(mail.as_bytes()); return {}
            def close(self): pass
        with mock.patch.object(E, "account", lambda: ("me@example.org", "pw")), mock.patch.object(E, "connect", lambda *a: Server()), \
             mock.patch("sys.argv", ["mailme", "a.txt,b.txt", "-m", "Hi"]), redirect_stdout(io.StringIO()) as out:
            E.main()
        mail = email.message_from_bytes(sent[0], policy=email.policy.default)
        self.assertEqual((mail["To"], mail["Subject"]), ("me@example.org", "a.txt, b.txt"))
        part = next(mail.iter_attachments())
        self.assertEqual(zipfile.ZipFile(io.BytesIO(part.get_content())).namelist(), ["a.txt", "b.txt"])
        self.assertIn("Sent to me@example.org", out.getvalue())
        self.assertNotIn(os.uname().nodename.encode(), sent[0])

    def test_password(self):
        kept, tried = [], []
        def secret(*args, **more):
            if args[0] == "store":
                kept[:] = [more["input"]]
            return mock.Mock(stdout=kept[0] if kept else "", returncode=0)
        with mock.patch.object(E, "secret", secret), mock.patch.object(E, "connect", lambda *a: tried.append(a) or mock.Mock()), \
             mock.patch("sys.stdin.isatty", lambda: True, create=True), mock.patch("builtins.input", lambda _: "me@example.org"), \
             mock.patch.object(E.getpass, "getpass", lambda _: "new one"), redirect_stdout(io.StringIO()) as out:
            for args in (["password", "abcd", "efgh"], ["password", "ijkl mnop"], ["password"]):
                with mock.patch("sys.argv", ["mailme", *args]):
                    E.main()
            self.assertEqual(tried, [("me@example.org", p) for p in ("abcdefgh", "ijklmnop", "newone")])
            self.assertEqual(E.account(), ("me@example.org", "newone"))
            with mock.patch.object(E, "connect", side_effect=E.Problem("refused")), self.assertRaises(E.Problem):
                E.main(["password", "wrong"])
            self.assertEqual(E.account()[1], "newone")
        self.assertNotIn("efgh", out.getvalue())

    def test_prompt(self):
        lines = iter(["ls", "-n *.txt", "mailme -n a.txt,b.txt", "nope", "--bad", "'open", "cd dir", "-n one", "-t", "q"])
        with mock.patch("builtins.input", lambda _: next(lines)), mock.patch("sys.argv", ["mailme", "-t"]), \
             mock.patch("sys.stderr", io.StringIO()), redirect_stdout(io.StringIO()) as out:
            E.main()
        self.assertEqual(next(lines, "end"), "end")
        for text in ("dir/", "(3 files", "(2 files", "nothing was sent: nope", "one.zip (1 file"):
            self.assertIn(text, out.getvalue())

    def test_odd_name_in_subject(self):
        Path("new\nline").write_text("x")
        E.letter("a@b.c", ["a@b.c"], [Path("new\nline")], "n\n.zip", b"", [(None, "new\nline")]).as_bytes()


class Tools(Case):
    def test_search_and_sync(self):
        home = Path(self.tmp.name)/"home"
        with mock.patch.multiple(T, BIN=home/"bin", APPS=home/"apps"), redirect_stdout(io.StringIO()):
            tools = T.load()
            self.assertEqual((sorted(tools), T.search(tools, "gmail zip")), (["mailme", "tools"], ["mailme"]))
            (home/"bin").mkdir(parents=True)
            (home/"bin/tools").write_text("mine")
            (home/"bin/gone").symlink_to(T.HERE/"gone")
            (home/"bin/mailme").symlink_to(T.HERE/"former-name")
            (home/"apps").mkdir()
            (home/"apps/local.tools.gone.desktop").write_text("")
            T.sync(tools)
            self.assertEqual((home/"bin/tools").read_text(), "mine")
            self.assertEqual((home/"bin/mailme").readlink(), T.HERE/"mailme")
            self.assertEqual(sorted(p.name for p in (home/"bin").iterdir()), ["emailme", "mailme", "tools"])
            self.assertEqual(sorted(p.name for p in (home/"apps").iterdir()), ["local.tools.mailme.desktop", "local.tools.tools.desktop"])


if __name__ == "__main__":
    unittest.main()
