/* WebKit helper path redirect for the AppImage (#132). MIT, part of this
 * application. linux-library-bytes.mjs compiles it with PREFIX (the
 * compiled-in WebKitGTK helper directory) and NAME (this library's file name
 * under usr/lib) and adds it as the first DT_NEEDED entry of the
 * application binary. See linux-packaging.md.
 *
 * - Only paths under PREFIX "/" are rewritten, to the same path inside the
 *   AppDir that holds this library. The AppDir comes from this library's own
 *   location, never from the environment.
 * - A rewritten path that the AppDir lacks fails. The host path is never used.
 * - A redirected helper receives exactly LD_PRELOAD=<absolute path of this
 *   library>, so it loads this copy without any library search path. An AppDir
 *   path that LD_PRELOAD cannot carry (space, colon, tab or newline) disables
 *   every redirect, which then fails closed.
 * - Everything else is passed through unchanged. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <limits.h>
#include <pthread.h>
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#if !defined(PREFIX) || !defined(NAME)
#error "PREFIX and NAME must be defined"
#endif

extern char **environ;

static const char prefix[] = PREFIX "/";
static const char tail[] = "/usr/lib/" NAME;
static const char preloadKey[] = "LD_PRELOAD=";

static pthread_once_t once = PTHREAD_ONCE_INIT;
static char root[PATH_MAX];
static size_t rootLength;
static char preload[sizeof preloadKey + PATH_MAX];
static const char *disabled = "the redirect library is not inside an AppDir usr/lib";

static int (*realExecve)(const char *, char *const[], char *const[]);
static int (*realSpawn)(pid_t *, const char *, const posix_spawn_file_actions_t *, const posix_spawnattr_t *,
                        char *const[], char *const[]);
static int (*realSpawnp)(pid_t *, const char *, const posix_spawn_file_actions_t *, const posix_spawnattr_t *,
                         char *const[], char *const[]);
static int (*realExecvpe)(const char *, char *const[], char *const[]);
static void *(*realDlopen)(const char *, int);

/* Runs once, from the constructor or from whichever interposed call comes
 * first, under pthread_once. Nothing else writes these statics. */
static void setup(void) {
  realExecve = (__typeof__(realExecve)) dlsym(RTLD_NEXT, "execve");
  realSpawn = (__typeof__(realSpawn)) dlsym(RTLD_NEXT, "posix_spawn");
  realSpawnp = (__typeof__(realSpawnp)) dlsym(RTLD_NEXT, "posix_spawnp");
  realExecvpe = (__typeof__(realExecvpe)) dlsym(RTLD_NEXT, "execvpe");
  realDlopen = (__typeof__(realDlopen)) dlsym(RTLD_NEXT, "dlopen");
  Dl_info info;
  char self[PATH_MAX];
  if (!dladdr((void *) setup, &info) || !info.dli_fname || !realpath(info.dli_fname, self)) return;
  size_t length = strlen(self);
  if (length <= sizeof tail - 1 || strcmp(self + length - (sizeof tail - 1), tail)) return;
  if (strpbrk(self, " :\t\n")) {
    disabled = "the AppDir path contains a space, colon, tab or newline, which LD_PRELOAD cannot carry";
    return;
  }
  rootLength = length - (sizeof tail - 1);
  memcpy(root, self, rootLength);
  root[rootLength] = '\0';
  memcpy(preload, preloadKey, sizeof preloadKey - 1);
  memcpy(preload + sizeof preloadKey - 1, self, length + 1);
  disabled = NULL;
}

static void ready(void) { pthread_once(&once, setup); }

__attribute__((constructor)) static void init(void) { ready(); }

/* write(2) only: execve may run in a child between fork and exec. */
static void say(const char *text) { (void) !write(STDERR_FILENO, text, strlen(text)); }

static void refuse(const char *path) {
  say(NAME ": refusing ");
  say(path);
  say(": ");
  say(disabled ? disabled : "the AppDir has no copy or the path is not canonical");
  say("\n");
}

/* 0: not a WebKit helper path; 1: rewritten into `out`; -1: a WebKit helper
 * path that must not run. `out` then holds the AppDir path when there is one. */
static int map(const char *path, char *out) {
  out[0] = '\0';
  if (!path || strncmp(path, prefix, sizeof prefix - 1)) return 0;
  if (disabled) return -1;
  const char *rest = path + sizeof prefix - 1;
  for (const char *part = rest; *part;) {
    size_t length = strcspn(part, "/");
    if (length == 0 || (length == 1 && part[0] == '.') || (length == 2 && part[0] == '.' && part[1] == '.')) return -1;
    part += length;
    if (*part) part++;
  }
  size_t length = strlen(path);
  if (rootLength + length >= PATH_MAX) return -1;
  memcpy(out, root, rootLength);
  memcpy(out + rootLength, path, length + 1);
  return access(out, F_OK) == 0 ? 1 : -1;
}

/* The helper's environment: ours first, every other LD_PRELOAD dropped. */
static int withPreload(char *const envp[], char **out, size_t room) {
  size_t used = 0;
  out[used++] = preload;
  for (; envp && *envp; envp++) {
    if (!strncmp(*envp, preloadKey, sizeof preloadKey - 1)) continue;
    if (used + 1 >= room) return -1;
    out[used++] = *envp;
  }
  out[used] = NULL;
  return 0;
}

#define ROOM 4096

int execve(const char *path, char *const argv[], char *const envp[]) {
  ready();
  if (!realExecve) { errno = ENOSYS; return -1; }
  char buffer[PATH_MAX];
  int r = map(path, buffer);
  if (r < 0) { refuse(path); errno = ENOENT; return -1; }
  if (!r) return realExecve(path, argv, envp);
  char *env[ROOM];
  if (withPreload(envp, env, ROOM)) { errno = E2BIG; return -1; }
  return realExecve(buffer, argv, env);
}

int execv(const char *path, char *const argv[]) { return execve(path, argv, environ); }

/* Only a name with a slash is used as a path; PATH searches stay untouched. */
int execvpe(const char *file, char *const argv[], char *const envp[]) {
  if (strchr(file, '/')) return execve(file, argv, envp);
  ready();
  if (!realExecvpe) { errno = ENOSYS; return -1; }
  return realExecvpe(file, argv, envp);
}

int execvp(const char *file, char *const argv[]) { return execvpe(file, argv, environ); }

int posix_spawn(pid_t *pid, const char *path, const posix_spawn_file_actions_t *actions,
                const posix_spawnattr_t *attr, char *const argv[], char *const envp[]) {
  ready();
  if (!realSpawn) return ENOSYS;
  char buffer[PATH_MAX];
  int r = map(path, buffer);
  if (r < 0) { refuse(path); return ENOENT; }
  if (!r) return realSpawn(pid, path, actions, attr, argv, envp);
  char *env[ROOM];
  if (withPreload(envp, env, ROOM)) return E2BIG;
  return realSpawn(pid, buffer, actions, attr, argv, env);
}

int posix_spawnp(pid_t *pid, const char *file, const posix_spawn_file_actions_t *actions,
                 const posix_spawnattr_t *attr, char *const argv[], char *const envp[]) {
  if (strchr(file, '/')) return posix_spawn(pid, file, actions, attr, argv, envp);
  ready();
  if (!realSpawnp) return ENOSYS;
  return realSpawnp(pid, file, actions, attr, argv, envp);
}

/* A refused module still goes through the real dlopen with its AppDir path
 * (or a path naming the refusal), so dlerror() reports why it failed and the
 * host copy is never opened. */
void *dlopen(const char *path, int flags) {
  ready();
  if (!realDlopen) return NULL;
  char buffer[PATH_MAX];
  int r = map(path, buffer);
  if (r > 0) return realDlopen(buffer, flags);
  if (!r) return realDlopen(path, flags);
  refuse(path);
  if (!buffer[0]) snprintf(buffer, sizeof buffer, "/nonexistent/" NAME "-refused%s", path);
  return realDlopen(buffer, flags);
}
