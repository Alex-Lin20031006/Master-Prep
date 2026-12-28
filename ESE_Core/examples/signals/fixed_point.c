#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static int16_t mul_scaled_256(int16_t a, int16_t b) {
    int32_t product = (int32_t)a * (int32_t)b;
    int32_t scaled = product / 256;
    if (scaled > INT16_MAX) return INT16_MAX;
    if (scaled < INT16_MIN) return INT16_MIN;
    return (int16_t)scaled;
}
int main(void) {
    if (mul_scaled_256(384, 128) != 192 ||
        mul_scaled_256(384, -64) != -96 ||
        mul_scaled_256(-1, 128) != 0 ||
        mul_scaled_256(INT16_MIN, INT16_MIN) != INT16_MAX ||
        mul_scaled_256(INT16_MIN, INT16_MAX) != INT16_MIN) {
        fputs("FAIL\n", stderr);
        return EXIT_FAILURE;
    }
    puts("PASS: signed scale, rounding and saturation");
    return EXIT_SUCCESS;
}
