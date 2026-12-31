// Reads the clock as fast as it can. A jump means: this program was frozen, and only the clock gives it away.
#include <stdio.h>
#include <time.h>
static double now() { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; }
int main() {
    double start = now(), last = start, lost = 0; int n = 0; static double at[2000], len[2000];
    while (last - start < 1000) { double t = now(); if (t - last > 0.5 && n < 2000) { at[n] = last - start; len[n++] = t - last; lost += t - last; } last = t; }
    for (int i = 0; i < n && i < 5; i++) printf("at %5.1f ms: missing %.1f ms\n", at[i], len[i]);
    printf("frozen %d times in one second\n", n);
    printf("missing in total: %.0f ms\n", lost);
}
