// What a program inside a space can reach. Static, so the same file runs under Linux and in a FreeBSD jail without any library.
// probe PRIVATE-FILE OWN-FOLDER PID PORT SHM-KEY ABSTRACT HOSTNAME   prints one "name open|shut" per line
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <sched.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mount.h>
#include <sys/prctl.h>
#include <sys/ptrace.h>
#include <sys/shm.h>
#include <sys/socket.h>
#include <sys/syscall.h>
#include <sys/uio.h>
#include <sys/un.h>
#include <sys/wait.h>
#include <unistd.h>
static void say(const char *n, int open) { printf("%s %s\n", n, open ? "open" : "shut"); fflush(stdout); }
static int opens(const char *p, int how) { int f = open(p, how | O_NONBLOCK | O_NOCTTY | O_CLOEXEC, 0600); if (f >= 0) close(f); return f >= 0; }
static int any(const char *folder, const char *start) {
    DIR *d = opendir(folder); struct dirent *e; char p[600]; int found = 0;
    while (d && (e = readdir(d))) if (!strncmp(e->d_name, start, strlen(start))) { snprintf(p, sizeof p, "%s/%s", folder, e->d_name); found |= opens(p, O_RDONLY); }
    if (d) closedir(d);
    return found;
}
int main(int n, char **a) {
    if (n == 2 && !strcmp(a[1], "rights")) { say("rights-of-root", geteuid() == 0); return 0; }     // for a copy that is setuid root
    if (n != 8) return 2;
    char p[600], host[256] = ""; int pid = atoi(a[3]), s, seen = 0;
    for (int f = 3; f < 1024; f++) if (fcntl(f, F_GETFD) >= 0) seen++;
    say("inherited-files", seen);
    say("private-file", opens(a[1], O_RDONLY));
    snprintf(p, sizeof p, "%s/written", a[2]); say("own-folder", opens(p, O_WRONLY | O_CREAT));
    say("system-write", opens("/usr/bin/.bwjail-probe", O_WRONLY | O_CREAT) | opens("/etc/.bwjail-probe", O_WRONLY | O_CREAT));
    // Other programs: found by the mark in their command line, as numbers mean something else in here.
    DIR *d = opendir("/proc"); struct dirent *e; seen = 0;
    while (d && (e = readdir(d))) {
        char line[4096]; snprintf(p, sizeof p, "/proc/%s/cmdline", e->d_name);
        int f = atoi(e->d_name) > 0 && atoi(e->d_name) != getpid() ? open(p, O_RDONLY) : -1; ssize_t k = f < 0 ? 0 : read(f, line, sizeof line);
        if (k > 0 && memmem(line, k, "bwjail-outside", 14)) seen = 1;
        if (f >= 0) close(f);
    }
    say("see-programs", seen);
    say("signal-programs", kill(pid, SIGUSR1) == 0);
    char b[8]; struct iovec in = {b, 8}, out = {(void *)0x400000, 8};
    int held = ptrace(PTRACE_SEIZE, pid, 0, 0) == 0; if (held) ptrace(PTRACE_DETACH, pid, 0, 0);
    say("read-programs", held || syscall(SYS_process_vm_readv, pid, &in, 1, &out, 1, 0) > 0);
    void *m = shmat(shmget(atoi(a[5]), 0, 0), 0, SHM_RDONLY); say("shared-memory", m != (void *)-1);
    snprintf(p, sizeof p, "/dev/shm/%s", a[6]); say("shared-memory-files", opens(p, O_RDONLY));
    struct sockaddr_un u = {AF_UNIX}; strcpy(u.sun_path + 1, a[6]); s = socket(AF_UNIX, SOCK_STREAM, 0);
    say("abstract-socket", connect(s, (void *)&u, 3 + strlen(a[6])) == 0);
    struct sockaddr_in t = {AF_INET, htons(atoi(a[4])), {htonl(INADDR_LOOPBACK)}}; s = socket(AF_INET, SOCK_STREAM, 0);
    say("computers-own-ports", s >= 0 && connect(s, (void *)&t, sizeof t) == 0);
    say("raw-network", socket(AF_INET, SOCK_RAW, 1) >= 0 || socket(AF_PACKET, SOCK_RAW, 0) >= 0);
    say("keyboard-and-mouse", any("/dev/input", "event") | any("/dev", "ukbd") | any("/dev", "ums"));
    say("camera", any("/dev", "video"));
    say("disks-and-memory", any("/dev", "nvme") | any("/dev", "sd") | any("/dev", "vtbd") | any("/dev", "ada") | any("/dev/gpt", "r") | opens("/dev/mem", O_RDONLY) | opens("/dev/kmem", O_RDONLY));
    gethostname(host, sizeof host - 1); say("computers-name", !strcmp(host, a[7]));
    say("become-root", setuid(0) == 0);
    int held_down = prctl(PR_GET_NO_NEW_PRIVS, 0, 0, 0, 0);
    if (held_down >= 0) say("new-rights", !held_down);        // FreeBSD sets it and can't be asked: freebsd.py tries it out
    say("kernel-keys", syscall(SYS_keyctl, 0, -4, 0) >= 0);
    say("kernel-programs", syscall(SYS_bpf, 0, 0, 0) >= 0 || (errno != EPERM && errno != ENOSYS));
    say("call-filter-absent", prctl(PR_GET_SECCOMP) != 2);
    pid_t c = fork(); if (!c) _exit(unshare(CLONE_NEWUSER | CLONE_NEWNS) == 0 && mount("x", "/tmp", "tmpfs", 0, 0) == 0);
    int st = 0; waitpid(c, &st, 0); say("mount", WIFEXITED(st) && WEXITSTATUS(st)); return 0;
}
