/* Create N small files, list them (name and size of each), delete them. Same source on both systems. */
#include <dirent.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; }
int main(int argc, char **argv) {
  int n = atoi(argv[1]), seen = 0; char name[64]; char body[100]; struct stat s; long bytes = 0;
  memset(body, 'x', sizeof body);
  if (mkdir(argv[2], 0755) || chdir(argv[2])) { perror(argv[2]); return 1; }
  double a = now();
  for (int i = 0; i < n; i++) {
    snprintf(name, sizeof name, "file-%05d.txt", i);
    int fd = open(name, O_CREAT | O_WRONLY | O_EXCL, 0644);
    if (fd < 0 || write(fd, body, sizeof body) != sizeof body) { perror(name); return 1; }
    close(fd);
  }
  double b = now();
  DIR *d = opendir("."); struct dirent *e;
  while ((e = readdir(d))) if (e->d_name[0] != '.') { if (stat(e->d_name, &s)) { perror("stat"); return 1; } bytes += s.st_size; seen++; }
  closedir(d);
  double c = now();
  for (int i = 0; i < n; i++) { snprintf(name, sizeof name, "file-%05d.txt", i); if (unlink(name)) { perror(name); return 1; } }
  double z = now();
  if (seen != n || bytes != (long)n * 100) { fprintf(stderr, "listed %d files, %ld bytes\n", seen, bytes); return 1; }
  if (chdir("..") || rmdir(argv[2])) { perror("rmdir"); return 1; }
  printf("%d files: create %.1f ms, list %.1f ms, delete %.1f ms, total %.1f ms\n", n, b - a, c - b, z - c, z - a);
}
