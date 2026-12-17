/* Test helper for apcy-webkit-paths.c, built once as the host copy and once
 * as the AppDir copy (ORIGIN). It reports its environment and, given a module
 * path, what that module turns out to be. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
  const char *preload = getenv("LD_PRELOAD"), *path = getenv("LD_LIBRARY_PATH");
  printf("helper %s preload=%s libpath=%s\n", ORIGIN, preload ? preload : "(none)", path ? path : "(none)");
  if (argc > 1) {
    void *module = dlopen(argv[1], RTLD_NOW);
    if (!module) {
      const char *error = dlerror();
      printf("dlerror %s\n", error ? error : "(null)");
      return 3;
    }
    const char *(*origin)(void) = (const char *(*)(void)) dlsym(module, "fixture_origin");
    printf("module %s\n", origin ? origin() : "(no symbol)");
  }
  return 0;
}
