#include "../relocate.c"
#include <assert.h>
#include <fcntl.h>

static void arguments(size_t count, int status) {
  char *inputs[ROOM + 3] = { "helper" };
  for (size_t i = 1; i <= count; i++) inputs[i] = "argument";
  struct {
    struct helperArgs args;
    char *sentinel;
  } out = { .sentinel = "unchanged" };

  assert(helperArguments("/helper", inputs, &out.args) == status);
  assert(!strcmp(out.sentinel, "unchanged"));
  assert(!strcmp(out.args.argv[4], NAME));
  if (!status) {
    assert(out.args.argv[8 + count] == inputs[count]);
    assert(out.args.argv[9 + count] == NULL);
  }
}

static void modules(void) {
  char temp[] = "/tmp/apcy-relocate.XXXXXX";
  assert(mkdtemp(temp));
  rootLength = strlen(temp);
  memcpy(root, temp, rootLength + 1);
  disabled = NULL;
  char module[PATH_MAX], escaped[PATH_MAX], link[PATH_MAX], resolved[PATH_MAX];
  assert(snprintf(module, sizeof module, "%s/module.so", temp) > 0);
  int fd = open(module, O_WRONLY | O_CREAT | O_EXCL, 0600);
  assert(fd >= 0 && close(fd) == 0);
  assert(modulePath(module, resolved) && !strcmp(resolved, module));
  assert(modulePath("/module.so", resolved) && !strcmp(resolved, module));
  assert(!modulePath("relative/module.so", resolved));
  assert(!modulePath("./module.so", resolved));
  assert(snprintf(escaped, sizeof escaped, "%s/../%s/module.so", temp, strrchr(temp, '/') + 1) > 0);
  assert(!modulePath(escaped, resolved));
  assert(snprintf(link, sizeof link, "%s/link.so", temp) > 0);
  assert(symlink("/dev/null", link) == 0);
  assert(!modulePath(link, resolved));
  assert(unlink(link) == 0 && unlink(module) == 0 && rmdir(temp) == 0);
}

int main(void) {
  arguments(ROOM - 1, 0);
  arguments(ROOM, 0);
  arguments(ROOM + 1, -1);
  modules();
  puts("9 relocation checks passed (3 argument counts, 6 module paths)");
}
