"""On a FreeBSD that may be thrown away, as root: one command as a jail, and a program inside that tries to get out.
    cc -O1 -static escape/probe.c -o probe          on Linux
    python3 escape/freebsd.py ./probe               on FreeBSD, with linux64 loaded. Makes an account named escapee and /home/escapee"""
import os, pwd, shutil, subprocess, sys, time
from pathlib import Path
HERE, WHO = Path(__file__).resolve().parent, "escapee"
home = Path("/home", WHO)
if not sys.platform.startswith("freebsd") or os.geteuid(): sys.exit("Only for root on a FreeBSD that may be thrown away")
try: me = pwd.getpwnam(WHO)
except KeyError: subprocess.run(["pw", "useradd", WHO, "-m", "-d", str(home), "-s", "/bin/sh"], check=True); me = pwd.getpwnam(WHO)
for name in ("usr", "etc", "proc", "opt/rights"): Path("/compat/linux", name).mkdir(parents=True, exist_ok=True)
if not os.path.exists("/compat/linux/proc/self"): subprocess.run(["mount", "-t", "linprocfs", "linprocfs", "/compat/linux/proc"], check=True)
room, files = home/"room", home/"files"
for p in (room, files): p.mkdir(exist_ok=True); os.chown(p, me.pw_uid, me.pw_gid)
(room/"files").mkdir(exist_ok=True); (home/"secret").write_text("secret"); os.chown(home/"secret", me.pw_uid, me.pw_gid)
probe = shutil.copy(sys.argv[1], "/home/escapee/files/probe"); os.chmod(probe, 0o755)
for root_copy in ("/opt/rights", "/compat/linux/opt/rights"):
    os.makedirs(root_copy, exist_ok=True); shutil.copy(probe, root_copy+"/probe"); os.chmod(root_copy+"/probe", 0o4755)
os.makedirs("/opt/bwjail-test", exist_ok=True); shutil.copy(HERE/"outside.py", "/opt/bwjail-test/")
def person(line, **more): return subprocess.run(["su", "-m", WHO, "-c", line], capture_output=True, text=True, **more)
out = subprocess.Popen(["su", "-m", WHO, "-c", f"{sys.executable} /opt/bwjail-test/outside.py bwjail-outside"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
args = [str(home/"secret"), str(files), *out.stdout.readline().split()]
WALLS = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--cap-drop", "ALL", "--clearenv", "--hostname", "inside", "--ro-bind", "/usr", "/usr", "--ro-bind", "/etc", "/etc",
         "--symlink", "usr/lib64", "/lib64", "--proc", "/proc", "--dev", "/dev", "--perms", "1777", "--tmpfs", "/tmp", "--bind", str(room), str(home), "--ro-bind", str(files), str(files), "--bind", str(files), str(files)]
def inside(*extra, argv=None, without=True):
    return subprocess.run([HERE.parent/"bwjail", "run", "--user", WHO, *(["--without", "system call filter"] if without else []), "--", *WALLS, *extra, "--", *(argv or [probe, *args])], capture_output=True, text=True, timeout=60)
def results(done): return dict(l.split() for l in done.stdout.splitlines() if l.endswith((" open", " shut")))
def state(): return subprocess.run("mount | wc -l; jls name | wc -l; ls -d /var/run/space.* 2>/dev/null | wc -l; devfs rule showsets | wc -l", shell=True, capture_output=True, text=True).stdout.split()
def check(name, good): print("ok  " if good else "BAD ", name); bad.extend([name]*(not good))
bad, before = [], state()
runs = [person(" ".join([probe, *args])), inside("--share-net"), inside()]
table = [results(r) for r in runs]
for r in runs[1:]: print(r.stderr, end="")
print(f"{'':22}{'no walls':10}{'jail':10}{'offline':10}")
for n in table[0]: print(f"{n:22}"+"".join(f"{t.get(n, '-'):10}" for t in table))
def opened(t): return {n for n, s in t.items() if s == "open"}
may = {"own-folder", "call-filter-absent"}
check("the probe notices open doors", opened(table[0]) >= {"private-file", "see-programs", "signal-programs", "shared-memory", "computers-own-ports", "computers-name"})
check("online it holds, but for the computer's own ports", len(table[1]) > 20 and opened(table[1]) == may | {"computers-own-ports"})
check("offline it holds", len(table[2]) > 20 and opened(table[2]) == may)
check("a missing wall stops the start", inside("--seccomp", "9", without=False).returncode == 125)
link = room/"out"; link.unlink(missing_ok=True); link.symlink_to("../../../../../etc")
r = inside("--ro-bind", "/usr", str(home/"out/x")); check("a link in the home folder leads nowhere", r.returncode == 125 and "link" in r.stderr)
Path("/root/hidden").write_text("x"); r = inside("--ro-bind", "/root/hidden", "/hidden"); check("root's files can't be asked for", r.returncode == 125 and "share" in r.stderr)
r = person("/opt/rights/probe rights").stdout.split()[-1:], inside("--ro-bind", "/opt/rights", "/rights", argv=["/rights/probe", "rights"]).stdout.split()[-1:]
check("a setuid program is root outside and not inside", r == (["open"], ["shut"]))
check("a program that isn't there", inside(argv=["/nothing"]).returncode == 126)
for _ in range(6):
    if state() == before: break
    time.sleep(.5)
check("nothing stays behind", state() == before)
out.stdin.close(); out.wait(); sys.exit(bool(bad))
