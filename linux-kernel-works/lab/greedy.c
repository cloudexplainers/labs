// Asks for 10 GB, then uses only a little of it.
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#define GB (1024L * 1024 * 1024)
static void rss(const char *w) { long kb = 0; char l[200]; FILE *f = fopen("/proc/self/status", "r"); while (fgets(l, 200, f)) sscanf(l, "VmRSS: %ld", &kb); fclose(f); printf("%-22s really has %ld MB\n", w, kb / 1024); }
int main() {
    char *m = mmap(0, 10 * GB, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (m == MAP_FAILED) { puts("no"); return 1; }
    rss("asked for 10 GB:");
    memset(m, 1, GB / 10);
    rss("wrote to 100 MB of it:");
}
