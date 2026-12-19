/* libapcy-relocate.so for the Alpine-built AppImage (#132). MIT, part of this
 * application. It replaces the Ubuntu-era apcy-webkit-paths.c.
 *
 * Every process of the application is a musl program started through the musl
 * loader in the AppDir with `--preload <this library>`. Alpine's WebKitGTK has
 * two absolute paths compiled in (its helper directory and its injected
 * bundle), and its helper programs name /lib/ld-musl-x86_64.so.1 as their
 * interpreter, which a glibc host does not have. This library fixes both
 * without changing one byte of an Alpine package:
 *
 * - exec and posix_spawn of a path under a helper folder run the copy inside the
 *   AppDir through the AppDir's loader, with the same --library-path and
 *   --preload this process got. A helper the AppDir lacks fails; the host
 *   path is never run.
 * - dlopen of an absolute path outside the AppDir opens the same path inside
 *   the AppDir or fails. No module of the host is ever mapped. Names without
 *   a slash are left to the loader, whose search path is the AppDir only
 *   (--library-path plus <AppDir>/etc/ld-musl-x86_64.path).
 * - Any other program is started unchanged.
 *
 * The AppDir comes from this library's own location, never from the
 * environment. Colons and newlines split --library-path, so
 * every redirect is then refused. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <limits.h>
#include <pthread.h>
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <unistd.h>

/* Compiled-in helper folders: WebKitGTK's processes and gdk-pixbuf's glycin
 * image loaders. */
static const char *const helperFolders[] = {
  "/usr/libexec/webkit2gtk-4.1/",
  "/usr/libexec/glycin-loaders/",
};
#define NAME "libapcy-relocate.so"

extern char **environ;

static const char tail[] = "/usr/lib/" NAME;
static const char loaderTail[] = "/lib/ld-musl-x86_64.so.1";
static const char libraryTail[] = "/usr/lib";

static pthread_once_t once = PTHREAD_ONCE_INIT;
static char root[PATH_MAX];
static size_t rootLength;
static char self[PATH_MAX];
static char loader[PATH_MAX + sizeof loaderTail];
static char library[PATH_MAX + sizeof libraryTail];
static const char *disabled = NAME " is not inside an AppDir usr/lib";

static int (*realExecve)(const char *, char *const[], char *const[]);
static int (*realExecvpe)(const char *, char *const[], char *const[]);
static int (*realSpawn)(pid_t *, const char *, const posix_spawn_file_actions_t *, const posix_spawnattr_t *,
                        char *const[], char *const[]);
static int (*realSpawnp)(pid_t *, const char *, const posix_spawn_file_actions_t *, const posix_spawnattr_t *,
                         char *const[], char *const[]);
static void *(*realDlopen)(const char *, int);

static void setup(void) {
  realExecve = (__typeof__(realExecve)) dlsym(RTLD_NEXT, "execve");
  realExecvpe = (__typeof__(realExecvpe)) dlsym(RTLD_NEXT, "execvpe");
  realSpawn = (__typeof__(realSpawn)) dlsym(RTLD_NEXT, "posix_spawn");
  realSpawnp = (__typeof__(realSpawnp)) dlsym(RTLD_NEXT, "posix_spawnp");
  realDlopen = (__typeof__(realDlopen)) dlsym(RTLD_NEXT, "dlopen");
  Dl_info info;
  if (!dladdr((void *) setup, &info) || !info.dli_fname || !realpath(info.dli_fname, self)) return;
  size_t length = strlen(self);
  if (length <= sizeof tail - 1 || strcmp(self + length - (sizeof tail - 1), tail)) return;
  if (strpbrk(self, ":\n")) {
    disabled = "the AppDir path contains a library-path separator";
    return;
  }
  rootLength = length - (sizeof tail - 1);
  memcpy(root, self, rootLength);
  root[rootLength] = '\0';
  memcpy(loader, root, rootLength);
  memcpy(loader + rootLength, loaderTail, sizeof loaderTail);
  memcpy(library, root, rootLength);
  memcpy(library + rootLength, libraryTail, sizeof libraryTail);
  disabled = NULL;
}

static void ready(void) { pthread_once(&once, setup); }

/* The kernel names a loader-started process after the loader; restore the
 * program's own name for ps, top and the desktop's task list. */
__attribute__((constructor)) static void init(void) {
  ready();
  if (program_invocation_short_name && *program_invocation_short_name)
    prctl(PR_SET_NAME, program_invocation_short_name, 0, 0, 0);
}

/* write(2) only: execve may run in a child between fork and exec. */
static void say(const char *text) { (void) !write(STDERR_FILENO, text, strlen(text)); }

static void refuse(const char *path) {
  say(NAME ": refusing ");
  say(path);
  say(": ");
  say(disabled ? disabled : "the AppDir has no copy or the path is not canonical");
  say("\n");
}

static int canonical(const char *rest) {
  for (const char *part = rest; *part;) {
    size_t length = strcspn(part, "/");
    if (length == 0 || (length == 1 && part[0] == '.') || (length == 2 && part[0] == '.' && part[1] == '.')) return 0;
    part += length;
    if (*part) part++;
  }
  return 1;
}

static int inside(const char *path) {
  return !disabled && !strncmp(path, root, rootLength) && path[rootLength] == '/';
}

/* <AppDir><path> in `out` when that file exists. */
static int relocate(const char *path, char *out) {
  out[0] = '\0';
  if (disabled || !canonical(path + 1)) return -1;
  size_t length = strlen(path);
  if (rootLength + length >= PATH_MAX) return -1;
  memcpy(out, root, rootLength);
  memcpy(out + rootLength, path, length + 1);
  return access(out, F_OK) == 0 ? 1 : -1;
}

/* 0: not a WebKit helper; 1: `out` holds the AppDir copy; -1: must not run. */
static int helper(const char *path, char *out) {
  out[0] = '\0';
  if (!path) return 0;
  for (size_t i = 0; i < sizeof helperFolders / sizeof *helperFolders; i++) {
    if (!strncmp(path, helperFolders[i], strlen(helperFolders[i]))) return relocate(path, out);
  }
  return 0;
}

#define ROOM 256
/* loader --library-path L --preload S --argv0 A -- helper args... */
struct helperArgs { char *argv[9 + ROOM + 1]; };

static int helperArguments(const char *target, char *const argv[], struct helperArgs *out) {
  size_t n = 0;
  out->argv[n++] = loader;
  out->argv[n++] = "--library-path";
  out->argv[n++] = library;
  out->argv[n++] = "--preload";
  out->argv[n++] = NAME;
  out->argv[n++] = "--argv0";
  out->argv[n++] = (char *) (argv && argv[0] ? argv[0] : target);
  out->argv[n++] = "--";
  out->argv[n++] = (char *) target;
  if (argv && argv[0]) {
    for (size_t i = 1; argv[i]; i++) {
      if (n == sizeof out->argv / sizeof *out->argv - 1) return -1;
      out->argv[n++] = argv[i];
    }
  }
  out->argv[n] = NULL;
  return 0;
}

int execve(const char *path, char *const argv[], char *const envp[]) {
  ready();
  if (!realExecve) { errno = ENOSYS; return -1; }
  char buffer[PATH_MAX];
  int r = helper(path, buffer);
  if (r < 0) { refuse(path); errno = ENOENT; return -1; }
  if (!r) return realExecve(path, argv, envp);
  struct helperArgs args;
  if (helperArguments(buffer, argv, &args)) { errno = E2BIG; return -1; }
  return realExecve(loader, args.argv, envp);
}

int execv(const char *path, char *const argv[]) { return execve(path, argv, environ); }

/* Only a name with a slash is used as a path; PATH searches stay untouched. */
int execvpe(const char *file, char *const argv[], char *const envp[]) {
  ready();
  if (!realExecvpe) { errno = ENOSYS; return -1; }
  if (!file || !strchr(file, '/')) return realExecvpe(file, argv, envp);
  return execve(file, argv, envp);
}

int execvp(const char *file, char *const argv[]) { return execvpe(file, argv, environ); }

int posix_spawn(pid_t *pid, const char *path, const posix_spawn_file_actions_t *actions,
                const posix_spawnattr_t *attr, char *const argv[], char *const envp[]) {
  ready();
  if (!realSpawn) return ENOSYS;
  char buffer[PATH_MAX];
  int r = helper(path, buffer);
  if (r < 0) { refuse(path); return ENOENT; }
  if (!r) return realSpawn(pid, path, actions, attr, argv, envp);
  struct helperArgs args;
  if (helperArguments(buffer, argv, &args)) return E2BIG;
  return realSpawn(pid, loader, actions, attr, args.argv, envp);
}

int posix_spawnp(pid_t *pid, const char *file, const posix_spawn_file_actions_t *actions,
                 const posix_spawnattr_t *attr, char *const argv[], char *const envp[]) {
  ready();
  if (!realSpawnp) return ENOSYS;
  if (!file || !strchr(file, '/')) return realSpawnp(pid, file, actions, attr, argv, envp);
  return posix_spawn(pid, file, actions, attr, argv, envp);
}

/* A pathname must resolve inside the AppDir. Only basenames use the loader's
 * search path. Rejecting a path through real dlopen keeps dlerror working. */
static int modulePath(const char *path, char *out) {
  char candidate[PATH_MAX];
  if (path[0] != '/' || !canonical(path + 1)) return 0;
  if (!inside(path)) {
    if (relocate(path, candidate) < 0) return 0;
    path = candidate;
  }
  return realpath(path, out) && inside(out);
}

void *dlopen(const char *path, int flags) {
  ready();
  if (!realDlopen) return NULL;
  if (!path || !strchr(path, '/')) return realDlopen(path, flags);
  char buffer[PATH_MAX];
  if (modulePath(path, buffer)) return realDlopen(buffer, flags);
  if (getenv("APCY_RELOCATE_DEBUG")) refuse(path);
  return realDlopen("/proc/self/fd/-1/" NAME "-refused", flags);
}
