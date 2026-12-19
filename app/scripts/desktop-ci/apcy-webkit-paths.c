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
 *   library>, so it loads this copy without any library search path, and
 *   LD_LIBRARY_PATH=<AppDir>/usr/lib followed by any inherited value, so its
 *   own dependencies come from the AppDir even from an empty environment.
 * - An AppDir path that those variables cannot carry literally disables every
 *   redirect, which then fails closed: a space, colon, semicolon, tab or
 *   newline splits them, and a '$' would let the loader expand $ORIGIN, $LIB
 *   or $PLATFORM into some other, possibly host, directory.
 * - Everything else, including how libc's execvpe and posix_spawnp treat a
 *   path outside PREFIX, is passed through unchanged. */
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
static const char libraryKey[] = "LD_LIBRARY_PATH=";
static const char libraryDir[] = "/usr/lib";
/* Characters that split LD_PRELOAD or LD_LIBRARY_PATH, or start a dynamic
 * string token ($ORIGIN, $LIB, $PLATFORM) that the loader would expand. */
static const char unsafe[] = " :;\t\n$";

static pthread_once_t once = PTHREAD_ONCE_INIT;
static char root[PATH_MAX];
static size_t rootLength;
static char preload[sizeof preloadKey + PATH_MAX];
static char library[sizeof libraryKey + PATH_MAX + sizeof libraryDir];
static size_t libraryLength;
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
  if (strpbrk(self, unsafe)) {
    disabled = "the AppDir path contains a space, colon, semicolon, tab, newline or '$', which LD_PRELOAD and LD_LIBRARY_PATH cannot carry literally";
    return;
  }
  rootLength = length - (sizeof tail - 1);
  memcpy(root, self, rootLength);
  root[rootLength] = '\0';
  memcpy(preload, preloadKey, sizeof preloadKey - 1);
  memcpy(preload + sizeof preloadKey - 1, self, length + 1);
  libraryLength = sizeof libraryKey - 1 + rootLength + sizeof libraryDir - 1;
  memcpy(library, libraryKey, sizeof libraryKey - 1);
  memcpy(library + sizeof libraryKey - 1, root, rootLength);
  memcpy(library + sizeof libraryKey - 1 + rootLength, libraryDir, sizeof libraryDir);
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
#ifdef APCY_ALPINE
  /* Alpine splits the WebKit helpers and the injected module. Its GTK
   * loader registries also refer to /usr/lib on the build machine. */
  const char *allowed[] = {
    "/usr/libexec/webkit2gtk-4.1/", "/usr/lib/webkit2gtk-4.1/injected-bundle/",
    "/usr/lib/gdk-pixbuf-2.0/", "/usr/lib/gtk-3.0/", "/usr/lib/gio/modules/"
  };
  size_t i = 0;
  for (; i < sizeof allowed / sizeof *allowed; ++i)
    if (!strncmp(path, allowed[i], strlen(allowed[i]))) break;
  if (i == sizeof allowed / sizeof *allowed) return 0;
#endif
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

#define ROOM 4096
#define LIBRARY_ROOM (sizeof library + 8192)

/* A redirected helper's environment: our LD_PRELOAD replacing any other, and
 * LD_LIBRARY_PATH starting with the AppDir's usr/lib, then the first inherited
 * value if there is one. Stack only: execve may run between fork and exec. */
struct helperEnv { char *env[ROOM]; char library[LIBRARY_ROOM]; };

static int helperEnvironment(char *const envp[], struct helperEnv *out) {
  size_t used = 0;
  const char *inherited = NULL;
  out->env[used++] = preload;
  out->env[used++] = out->library;
  for (; envp && *envp; envp++) {
    if (!strncmp(*envp, preloadKey, sizeof preloadKey - 1)) continue;
    if (!strncmp(*envp, libraryKey, sizeof libraryKey - 1)) {
      if (!inherited) inherited = *envp + sizeof libraryKey - 1;
      continue;
    }
    if (used + 1 >= ROOM) return -1;
    out->env[used++] = *envp;
  }
  out->env[used] = NULL;
  size_t extra = inherited && *inherited ? strlen(inherited) + 1 : 0;
  if (libraryLength + extra + 1 > sizeof out->library) return -1;
  memcpy(out->library, library, libraryLength);
  if (extra) {
    out->library[libraryLength] = ':';
    memcpy(out->library + libraryLength + 1, inherited, extra);
  } else {
    out->library[libraryLength] = '\0';
  }
  return 0;
}

int execve(const char *path, char *const argv[], char *const envp[]) {
  ready();
  if (!realExecve) { errno = ENOSYS; return -1; }
  char buffer[PATH_MAX];
  int r = map(path, buffer);
  if (r < 0) { refuse(path); errno = ENOENT; return -1; }
  if (!r) return realExecve(path, argv, envp);
  struct helperEnv env;
  if (helperEnvironment(envp, &env)) { errno = E2BIG; return -1; }
  return realExecve(buffer, argv, env.env);
}

int execv(const char *path, char *const argv[]) { return execve(path, argv, environ); }

/* Only a name with a slash is used as a path; PATH searches stay untouched.
 * Every call ends in libc's own execvpe, so its behaviour (such as running a
 * file without a #! line through /bin/sh after ENOEXEC) is kept. */
int execvpe(const char *file, char *const argv[], char *const envp[]) {
  ready();
  if (!realExecvpe) { errno = ENOSYS; return -1; }
  if (!strchr(file, '/')) return realExecvpe(file, argv, envp);
  char buffer[PATH_MAX];
  int r = map(file, buffer);
  if (r < 0) { refuse(file); errno = ENOENT; return -1; }
  if (!r) return realExecvpe(file, argv, envp);
  struct helperEnv env;
  if (helperEnvironment(envp, &env)) { errno = E2BIG; return -1; }
  return realExecvpe(buffer, argv, env.env);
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
  struct helperEnv env;
  if (helperEnvironment(envp, &env)) return E2BIG;
  return realSpawn(pid, buffer, actions, attr, argv, env.env);
}

/* Like execvpe: anything not redirected goes to libc's own posix_spawnp. */
int posix_spawnp(pid_t *pid, const char *file, const posix_spawn_file_actions_t *actions,
                 const posix_spawnattr_t *attr, char *const argv[], char *const envp[]) {
  ready();
  if (!realSpawnp) return ENOSYS;
  if (!strchr(file, '/')) return realSpawnp(pid, file, actions, attr, argv, envp);
  char buffer[PATH_MAX];
  int r = map(file, buffer);
  if (r < 0) { refuse(file); return ENOENT; }
  if (!r) return realSpawnp(pid, file, actions, attr, argv, envp);
  struct helperEnv env;
  if (helperEnvironment(envp, &env)) return E2BIG;
  return realSpawnp(pid, buffer, actions, attr, argv, env.env);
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
