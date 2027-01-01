"""The things outside a space that nothing inside may reach. Prints the probe's arguments after PRIVATE and OWN, then waits."""
import ctypes, os, signal, socket, sys, time
MARK = "bwjail-outside"                    # also the name of this process, through its arguments
assert MARK in sys.argv
signal.signal(signal.SIGUSR1, signal.SIG_IGN)
c = ctypes.CDLL(None, use_errno=True)
key = 0x4e410000+os.getpid()%65536
memory = c.shmget(key, 4096, 0o1600)        # IPC_CREAT, for this user only, as the probe is the same user
tcp = socket.create_server(("127.0.0.1", 0))
name = f"bwjail-hidden-{os.getpid()}"      # not MARK: the probe is given this name, and would find itself
if sys.platform == "linux":
    quiet = socket.socket(socket.AF_UNIX); quiet.bind("\0"+name); quiet.listen()
shm = "/dev/shm/"+name
if sys.platform == "linux": open(shm, "w").close()
try:
    print(os.getpid(), tcp.getsockname()[1], key, name, socket.gethostname(), flush=True)
    sys.stdin.read()
finally:
    c.shmctl(memory, 0, None)
    if os.path.exists(shm): os.unlink(shm)
