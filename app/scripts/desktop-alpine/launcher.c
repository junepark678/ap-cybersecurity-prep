/* AppRun for the Alpine-built AppImage (#132). MIT, part of this application.
 *
 * Linked statically against musl, so it has no PT_INTERP and starts on any
 * x86-64 Linux kernel whatever libc the host uses. It then starts the real
 * binary through the musl loader shipped in the AppDir:
 *
 *   <AppDir>/lib/ld-musl-x86_64.so.1 --library-path <AppDir>/usr/lib
 *       --preload <AppDir>/usr/lib/libapcy-relocate.so --argv0 practice-exam
 *       -- <AppDir>/usr/bin/practice-exam [args]
 *
 * - The AppDir comes from /proc/self/exe, never from the environment.
 * - The library path and the preload are loader arguments, not LD_* variables,
 *   so they override whatever the host set and are not inherited by host
 *   programs. Children that belong to the AppDir get the same arguments from
 *   libapcy-relocate.so.
 * - The variables set below only point the bundled GTK stack at its own data
 *   and modules. PRACTICE_EXAM_RENDERER=cpu|gl is the one user switch. */
#define _GNU_SOURCE
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#ifndef PROGRAM
#define PROGRAM "practice-exam"
#endif
#ifndef RENDERER
#define RENDERER "cpu"
#endif
#ifndef ICU_VERSION
#error "ICU_VERSION must name the folder under usr/share/icu"
#endif
#define LOADER "/lib/ld-musl-x86_64.so.1"
#define SHIM "/usr/lib/libapcy-relocate.so"

static char root[PATH_MAX];

static void fail(const char *what) {
  fprintf(stderr, PROGRAM ": %s: %s\n", what, strerror(errno));
  exit(127);
}

static char *join(const char *rest) {
  size_t a = strlen(root), b = strlen(rest);
  char *out = malloc(a + b + 1);
  if (!out) fail("out of memory");
  memcpy(out, root, a);
  memcpy(out + a, rest, b + 1);
  return out;
}

/* NAME=<AppDir><rest>, always replacing the host value. */
static void own(const char *name, const char *rest) {
  if (setenv(name, join(rest), 1)) fail(name);
}

int main(int argc, char **argv) {
  ssize_t length = readlink("/proc/self/exe", root, sizeof root - 1);
  if (length <= 0) fail("cannot read /proc/self/exe");
  root[length] = '\0';
  char *slash = strrchr(root, '/');
  if (!slash || slash == root) { errno = EINVAL; fail("unexpected launcher location"); }
  *slash = '\0';
  /* A colon would split --library-path and XDG_DATA_DIRS. */
  if (strchr(root, ':')) {
    fprintf(stderr, PROGRAM ": the application folder path must not contain ':' (%s)\n", root);
    return 127;
  }

  /* GLib, GIO, GSettings: bundled modules and schemas only, no dconf. */
  own("GIO_MODULE_DIR", "/usr/lib/gio/modules");
  unsetenv("GIO_EXTRA_MODULES");
  own("GSETTINGS_SCHEMA_DIR", "/usr/share/glib-2.0/schemas");
  setenv("GSETTINGS_BACKEND", "memory", 1);
  /* GTK 3: modules, immodules and data from the AppDir; the built-in light theme. */
  own("GTK_EXE_PREFIX", "/usr");
  own("GTK_DATA_PREFIX", "/usr");
  own("GTK_PATH", "/usr/lib/gtk-3.0");
  own("GTK_IM_MODULE_FILE", "/usr/lib/gtk-3.0/3.0.0/immodules.cache");
  own("GDK_PIXBUF_MODULE_FILE", "/usr/lib/gdk-pixbuf-2.0/2.10.0/loaders.cache");
  setenv("GTK_THEME", "Adwaita:light", 1);
  unsetenv("GTK_MODULES");
  unsetenv("GTK3_MODULES");
  /* Fonts: the bundled configuration, which also lists the host font folders. */
  own("FONTCONFIG_FILE", "/etc/fonts/fonts.conf");
  unsetenv("FONTCONFIG_PATH");
  own("XLOCALEDIR", "/usr/share/X11/locale");
  /* ICU keeps its data in a file beside the libraries on Alpine. */
  own("ICU_DATA", "/usr/share/icu/" ICU_VERSION);
  /* gdk-pixbuf decodes through glycin loader programs. Its bubblewrap sandbox
   * binds the host's /usr and looks for the loaders there, so they run
   * directly from the AppDir instead (libapcy-relocate.so redirects them).
   * glycin accepts only this exact value and says so once on stderr. */
  setenv("GLYCIN_DISABLE_SANDBOX", "i-know-the-risks", 1);
  /* Cursor themes: the user's and the host's first, the bundled Adwaita last. */
  const char *cursors = getenv("XCURSOR_PATH");
  if (!cursors || !*cursors) cursors = "~/.local/share/icons:~/.icons:/usr/share/icons:/usr/share/pixmaps";
  char *bundled = join("/usr/share/icons");
  char *cursorPath = malloc(strlen(cursors) + strlen(bundled) + 2);
  if (!cursorPath) fail("out of memory");
  sprintf(cursorPath, "%s:%s", cursors, bundled);
  setenv("XCURSOR_PATH", cursorPath, 1);
  /* Data folders: ours first, then the host's (icons, MIME data; no code). */
  const char *data = getenv("XDG_DATA_DIRS");
  if (!data || !*data) data = "/usr/local/share:/usr/share";
  char *ours = join("/usr/share");
  char *dirs = malloc(strlen(ours) + strlen(data) + 2);
  if (!dirs) fail("out of memory");
  sprintf(dirs, "%s:%s", ours, data);
  setenv("XDG_DATA_DIRS", dirs, 1);
  /* GStreamer is linked by WebKit but no plugin is shipped; never scan the host. */
  own("GST_PLUGIN_SYSTEM_PATH_1_0", "/usr/lib/gstreamer-1.0");
  unsetenv("GST_PLUGIN_PATH_1_0");
  unsetenv("GST_PLUGIN_PATH");
  setenv("GST_REGISTRY_FORK", "no", 1);
  setenv("GST_REGISTRY_UPDATE", "no", 1);
  /* Graphics. Alpine's WebKitGTK links Mesa, so Mesa is in the AppDir either
   * way; it is pinned to its software rasteriser so no host GPU driver is ever
   * involved. PRACTICE_EXAM_RENDERER picks how WebKit paints:
   *   cpu  no compositing, no GL context at all (the default)
   *   gl   accelerated compositing on the bundled llvmpipe */
  setenv("LIBGL_ALWAYS_SOFTWARE", "1", 1);
  setenv("GALLIUM_DRIVER", "llvmpipe", 1);
  own("LIBGL_DRIVERS_PATH", "/usr/lib/dri");
  own("GBM_BACKENDS_PATH", "/usr/lib/gbm");
  own("DRIRC_CONFIGDIR", "/usr/share/drirc.d");   /* not the host's Mesa defaults */
  setenv("MESA_SHADER_CACHE_DISABLE", "true", 1);
  const char *renderer = getenv("PRACTICE_EXAM_RENDERER");
  if (!renderer || !*renderer) renderer = RENDERER;
  if (!strcmp(renderer, "gl")) {
    unsetenv("WEBKIT_DISABLE_COMPOSITING_MODE");
    unsetenv("WEBKIT_DISABLE_DMABUF_RENDERER");
  } else if (!strcmp(renderer, "cpu")) {
    setenv("WEBKIT_DISABLE_COMPOSITING_MODE", "1", 1);
    setenv("WEBKIT_DISABLE_DMABUF_RENDERER", "1", 1);
  } else {
    fprintf(stderr, PROGRAM ": PRACTICE_EXAM_RENDERER must be cpu or gl\n");
    return 127;
  }

  char **out = calloc((size_t) argc + 10, sizeof *out);
  if (!out) fail("out of memory");
  int n = 0;
  out[n++] = join(LOADER);
  out[n++] = "--library-path";
  out[n++] = join("/usr/lib");
  out[n++] = "--preload";
  out[n++] = join(SHIM);
  out[n++] = "--argv0";
  out[n++] = PROGRAM;
  out[n++] = "--";
  out[n++] = join("/usr/bin/" PROGRAM);
  for (int i = 1; i < argc; i++) out[n++] = argv[i];
  out[n] = NULL;
  execv(out[0], out);
  fail(out[0]);
  return 127;
}
