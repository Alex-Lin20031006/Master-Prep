/* Original host-side teaching lab. No sensor, OS timing, or board claims. */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

#define MAX_COUNT 32u

struct stats {
    uint32_t sum;
    uint16_t min;
    uint16_t max;
    double average;
};

/* count == 0 or count > capacity is rejected; output stays unchanged on failure.
 * Caller must provide at least capacity valid uint16_t elements.
 * Capacity is an argument contract, not something C checks from the pointer.
 */
static bool compute_stats(const uint16_t *samples, size_t capacity,
                          size_t count, struct stats *out)
{
    if (samples == NULL || out == NULL || count == 0 ||
        count > capacity || count > MAX_COUNT) {
        return false;
    }
    struct stats next = {0u, samples[0], samples[0], 0.0};
    for (size_t i = 0; i < count; ++i) {
        uint16_t value = samples[i];
        next.sum += value; /* 32 * 65535 <= UINT32_MAX */
        if (value < next.min) next.min = value;
        if (value > next.max) next.max = value;
    }
    next.average = (double)next.sum / (double)count;
    *out = next;
    return true;
}

/* Unlike assert(), this check still executes when NDEBUG is defined. */
#define CHECK(expr) do { \
    if (!(expr)) { fprintf(stderr, "FAIL line %d: %s\n", __LINE__, #expr); return 1; } \
} while (0)

int main(void)
{
    const uint16_t input[] = { 100u, 104u, 98u, 103u };
    const size_t capacity = sizeof input / sizeof input[0];
    struct stats result = {0};
    CHECK(compute_stats(input, capacity, capacity, &result));
    CHECK(result.sum == 405u);
    CHECK(result.min == 98u && result.max == 104u);
    CHECK(result.average == 101.25); /* exactly representable in binary */
    CHECK(compute_stats(input, capacity, 1, &result));
    CHECK(result.sum == 100u && result.min == 100u && result.max == 100u);
    CHECK(!compute_stats(input, capacity, 0, &result));
    CHECK(result.sum == 100u); /* failure preserves previous result */
    CHECK(!compute_stats(input, capacity, capacity + 1, &result));
    CHECK(!compute_stats(NULL, capacity, 1, &result));
    CHECK(!compute_stats(input, capacity, 1, NULL));
    uint16_t high[MAX_COUNT];
    for (size_t i = 0; i < MAX_COUNT; ++i) high[i] = UINT16_MAX;
    CHECK(compute_stats(high, MAX_COUNT, MAX_COUNT, &result));
    CHECK(result.sum == MAX_COUNT * UINT32_C(65535));
    puts("PASS: normal, single, empty, bounds, null and maximum-value cases");
    return 0;
}
