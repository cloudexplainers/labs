// A clock with tenths of a second, and nothing else.
#include <stdio.h>
#include <time.h>
#include <unistd.h>
int main() {
    for (;;) { struct timespec t; clock_gettime(CLOCK_REALTIME, &t); struct tm *l = gmtime(&t.tv_sec);
        printf("\r   %02d:%02d:%02d.%ld ", l->tm_hour, l->tm_min, l->tm_sec, t.tv_nsec / 100000000); fflush(stdout); usleep(50000); }
}
