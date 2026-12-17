/* Test parent for apcy-webkit-paths.c. Linked with the redirect as its first
 * DT_NEEDED entry, like usr/bin/practice-exam. It starts argv[2] with a clean
 * environment (no LD_PRELOAD, no LD_LIBRARY_PATH) through the call named by
 * argv[1], passing argv[3...] on, and prints how that went. With
 * FIXTURE_CHILD_LIBPATH set, the child inherits that as LD_LIBRARY_PATH. */
#define _GNU_SOURCE
#include <errno.h>
#include <pthread.h>
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static char *clean[] = { "APCY_FIXTURE=1", NULL, NULL };
static char libpath[4096];

static int finish(pid_t pid) {
  int status;
  if (waitpid(pid, &status, 0) < 0) return 1;
  printf("exit %d\n", WIFEXITED(status) ? WEXITSTATUS(status) : 128);
  return 0;
}

static int viaExec(const char *how, char **argv) {
  fflush(stdout);
  pid_t pid = fork();
  if (pid == 0) {
    if (!strcmp(how, "execve")) execve(argv[0], argv, clean);
    else if (!strcmp(how, "execv")) { environ = clean; execv(argv[0], argv); }
    else if (!strcmp(how, "execvp")) { environ = clean; execvp(argv[0], argv); }
    else execvpe(argv[0], argv, clean);
    printf("error %s\n", strerror(errno));
    fflush(stdout);
    _exit(127);
  }
  return finish(pid);
}

struct job { char **argv; int result; pid_t pid; };

static void *spawnOne(void *data) {
  struct job *job = data;
  job->result = posix_spawn(&job->pid, job->argv[0], NULL, NULL, job->argv, clean);
  return NULL;
}

int main(int argc, char **argv) {
  if (argc < 3) return 2;
  const char *how = argv[1];
  char **child = argv + 2;
  if (getenv("LD_PRELOAD")) printf("parent has LD_PRELOAD\n");
  const char *inherit = getenv("FIXTURE_CHILD_LIBPATH");
  if (inherit) {
    snprintf(libpath, sizeof libpath, "LD_LIBRARY_PATH=%s", inherit);
    clean[1] = libpath;
  }
  if (!strcmp(how, "threads")) {
    enum { COUNT = 8 };
    pthread_t threads[COUNT];
    struct job jobs[COUNT];
    for (int i = 0; i < COUNT; i++) {
      jobs[i] = (struct job) { child, -1, 0 };
      pthread_create(&threads[i], NULL, spawnOne, &jobs[i]);
    }
    for (int i = 0; i < COUNT; i++) {
      pthread_join(threads[i], NULL);
      if (jobs[i].result) printf("error %s\n", strerror(jobs[i].result));
      else finish(jobs[i].pid);
    }
    return 0;
  }
  if (!strcmp(how, "spawn") || !strcmp(how, "spawnp")) {
    pid_t pid;
    int result = !strcmp(how, "spawn") ? posix_spawn(&pid, child[0], NULL, NULL, child, clean)
                                       : posix_spawnp(&pid, child[0], NULL, NULL, child, clean);
    if (result) {
      printf("error %s\n", strerror(result));
      return 0;
    }
    return finish(pid);
  }
  return viaExec(how, child);
}
