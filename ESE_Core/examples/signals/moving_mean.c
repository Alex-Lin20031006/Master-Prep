#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>

enum { CAPACITY = 10 };
typedef struct {
    int16_t data[CAPACITY];
    size_t next;      /* slot to overwrite next */
    size_t count;     /* number of valid slots */
    int64_t sum;
} MovingMean;

static void mean_init(MovingMean *m) {
    *m = (MovingMean){0};
}
static void mean_push(MovingMean *m, int16_t sample) {
    if (m->count == CAPACITY) {
        m->sum -= m->data[m->next];
    } else {
        ++m->count;
    }
    m->data[m->next] = sample;
    m->sum += sample;
    m->next = (m->next + 1U) % CAPACITY;
}
static bool mean_get(const MovingMean *m, double *result) {
    if (m->count == 0) return false;
    *result = (double)m->sum / (double)m->count;
    return true;
}
static void require(bool ok, const char *what) {
    if (!ok) {
        fprintf(stderr, "FAIL: %s\n", what);
        exit(EXIT_FAILURE);
    }
}

int main(void) {
    MovingMean m;
    double y = 123.0;
    mean_init(&m);
    require(!mean_get(&m, &y), "empty rejected");
    require(y == 123.0, "empty preserves output");
    for (int i = 1; i <= 14; ++i) {
        mean_push(&m, (int16_t)i);
        require(mean_get(&m, &y), "nonempty");
        int oldest = i > CAPACITY ? i - CAPACITY + 1 : 1;
        require(fabs(y - (double)(oldest + i) / 2.0) < 1e-12,
                "mean matches independent arithmetic");
    }
    mean_init(&m);
    for (int i = 0; i < 40; ++i) {
        mean_push(&m, i % 2 != 0 ? INT16_MIN : INT16_MAX);
        require(m.count <= CAPACITY && m.next < CAPACITY,
                "bounds preserved");
    }
    require(mean_get(&m, &y) && fabs(y + 0.5) < 1e-12,
            "extrema mean");
    puts("PASS: empty, warm-up, wrap and signed extrema");
    return EXIT_SUCCESS;
}
