// Works for a number of seconds and never asks the kernel for anything.
#include <stdlib.h>
#include <time.h>
#include <stdio.h>
int main(int c, char **v) { volatile unsigned long n = 0; for (;;) n++; }
