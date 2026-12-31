// Puts a number at one fixed address, waits, and reads it back. Run two at once.
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/mman.h>
int main(int argc, char **argv) {
    int *box = mmap((void *)0x500000, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED, -1, 0);
    *box = atoi(argv[1]);
    printf("wrote %d at address %p\n", *box, (void *)box);
    fflush(stdout);
    sleep(3);
    printf("address %p holds %d\n", (void *)box, *box);
    fflush(stdout);
    if (argc > 2) sleep(atoi(argv[2]));
}
