/* Start one tiny program N times, one after another, and time it. Same source on both systems. */
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <time.h>
extern char **environ;
int main(int argc, char **argv) {
  int n = atoi(argv[1]), status; pid_t pid; struct timespec a, b;
  char *args[] = {argv[2], NULL};
  clock_gettime(CLOCK_MONOTONIC, &a);
  for (int i = 0; i < n; i++) {
    if (posix_spawn(&pid, argv[2], NULL, NULL, args, environ)) { perror("spawn"); return 1; }
    waitpid(pid, &status, 0);
    if (status) { fprintf(stderr, "program failed\n"); return 1; }
  }
  clock_gettime(CLOCK_MONOTONIC, &b);
  double ms = (b.tv_sec - a.tv_sec) * 1e3 + (b.tv_nsec - a.tv_nsec) / 1e6;
  printf("started %d programs in %.1f ms (%.3f ms each)\n", n, ms, ms / n);
}
