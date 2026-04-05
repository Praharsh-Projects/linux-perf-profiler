#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec * 1000.0 + (double)ts.tv_nsec / 1.0e6;
}

int main(int argc, char **argv) {
    int n = 50000000;
    int seed = 42;

    if (argc > 1) {
        n = atoi(argv[1]);
    }
    if (argc > 2) {
        seed = atoi(argv[2]);
    }

    srand((unsigned int)seed);

    double start = now_ms();

    uint64_t acc = 0;
    for (int i = 0; i < n; i++) {
        int r = rand();
        if ((r & 1) == 0) {
            acc += (uint64_t)(r % 97);
        } else {
            acc -= (uint64_t)(r % 89);
        }

        if ((r % 7) == 0) {
            acc ^= (uint64_t)(r * 2654435761u);
        }
    }

    double elapsed = now_ms() - start;

    printf("WORKLOAD=branch_stress\n");
    printf("ITERATIONS=%d\n", n);
    printf("CHECKSUM=%llu\n", (unsigned long long)acc);
    printf("ELAPSED_MS=%.3f\n", elapsed);

    return 0;
}
