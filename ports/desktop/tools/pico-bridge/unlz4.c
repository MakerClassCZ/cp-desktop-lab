// This file is part of the CircuitPython project: https://circuitpython.org
//
// SPDX-FileCopyrightText: Copyright (c) 2026 Vladimir Smitka
//
// SPDX-License-Identifier: MIT

#include <stdbool.h>
#include <string.h>

#include "unlz4.h"

// A length that goes on in bytes of 255 after its 4 bits; false when the input ends first.
static bool _more(const uint8_t **ip, const uint8_t *end, size_t *n) {
    uint8_t b;
    do {
        if (*ip >= end) {
            return false;
        }
        b = *(*ip)++;
        *n += b;
    } while (b == 255);
    return true;
}

int pb_unlz4(const uint8_t *in, size_t len, uint8_t *out, size_t cap) {
    const uint8_t *ip = in, *iend = in + len;
    uint8_t *op = out, *oend = out + cap;
    while (ip < iend) {
        unsigned token = *ip++;
        size_t n = token >> 4;
        if (n == 15 && !_more(&ip, iend, &n)) {
            return -1;
        }
        if (n > (size_t)(iend - ip) || n > (size_t)(oend - op)) {
            return -1;
        }
        memcpy(op, ip, n);
        op += n;
        ip += n;
        if (ip == iend) {
            break;                      // the last sequence has no match
        }
        if (iend - ip < 2) {
            return -1;
        }
        size_t off = ip[0] | ip[1] << 8;
        ip += 2;
        if (off == 0 || off > (size_t)(op - out)) {
            return -1;
        }
        n = (token & 15) + 4;
        if ((token & 15) == 15 && !_more(&ip, iend, &n)) {
            return -1;
        }
        if (n > (size_t)(oend - op)) {
            return -1;
        }
        const uint8_t *m = op - off;
        if (off >= n) {
            memcpy(op, m, n);
            op += n;
        } else {
            while (n--) {               // overlapping: a run
                *op++ = *m++;
            }
        }
    }
    return (int)(op - out);
}
