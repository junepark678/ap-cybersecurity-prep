// Static musl trampoline. Taken from /proc, the absolute path survives both the
// runtime's random extraction directory and an inherited, empty environment.
#define _GNU_SOURCE
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static char root[PATH_MAX];

static char *absolute(const char *suffix) {
  char *value;
  if (asprintf(&value, "%s%s", root, suffix) < 0) abort();
  return value;
}

static void configure(const char *key, const char *suffix) {
  if (setenv(key, absolute(suffix), 1)) abort();
}

int main(int argc, char **argv) {
  ssize_t len = readlink("/proc/self/exe", root, sizeof root);
  if (len < 1 || len >= sizeof root) return 125;
  char *leaf = strrchr(root, '/');
  if (!leaf) return 125;
  char *binary;
  if (strcmp(leaf, "/AppRun") == 0) {
    *leaf = 0;
    binary = absolute("/usr/bin/practice-exam");
  } else {
    const char *prefix = "/usr/libexec/webkit2gtk-4.1";
    if (leaf - root < (long)strlen(prefix)) return 125;
    char *end = leaf - strlen(prefix);
    if (strncmp(end, prefix, strlen(prefix))) return 125;
    if (asprintf(&binary, "%s.bin", root) < 0) return 125;
    *end = 0;
  }
  if (strpbrk(root, " :;\t\n$") || access(binary, X_OK)) return 126;
  unsetenv("LD_PRELOAD");
  unsetenv("LD_LIBRARY_PATH");
  unsetenv("GTK_MODULES");
  unsetenv("GIO_EXTRA_MODULES");
  configure("XDG_DATA_DIRS", "/usr/share");
  configure("GIO_MODULE_DIR", "/usr/lib/gio/modules");
  configure("GSETTINGS_SCHEMA_DIR", "/usr/share/glib-2.0/schemas");
  configure("GTK_PATH", "/usr/lib/gtk-3.0");
  configure("GTK_EXE_PREFIX", "/usr");
  configure("GTK_DATA_PREFIX", "/usr");
  configure("GTK_IM_MODULE_FILE", "/usr/lib/gtk-3.0/3.0.0/immodules.cache");
  configure("GDK_PIXBUF_MODULE_FILE", "/usr/lib/gdk-pixbuf-2.0/2.10.0/loaders.cache");
  configure("GDK_PIXBUF_MODULEDIR", "/usr/lib/gdk-pixbuf-2.0/2.10.0/loaders");
  configure("ICU_DATA", "/usr/share/icu/78.3");
  configure("FONTCONFIG_FILE", "/fonts.conf");
  configure("GST_PLUGIN_SYSTEM_PATH_1_0", "/empty");
  configure("GST_PLUGIN_PATH_1_0", "/empty");
  setenv("GSETTINGS_BACKEND", "memory", 1);
  setenv("WEBKIT_DISABLE_DMABUF_RENDERER", "1", 1);
  setenv("WEBKIT_DISABLE_COMPOSITING_MODE", "1", 1);
  char **args = calloc(argc + 6, sizeof *args);
  if (!args) return 125;
  args[0] = absolute("/usr/lib/ld-musl-x86_64.so.1");
  args[1] = "--library-path";
  args[2] = absolute("/usr/lib");
  args[3] = "--preload";
  args[4] = absolute("/usr/lib/redirect.so");
  args[5] = binary;
  for (int i = 1; i < argc; i++) args[5+i] = argv[i];
  execv(args[0], args);
  perror("bundled musl");
  return 127;
}
