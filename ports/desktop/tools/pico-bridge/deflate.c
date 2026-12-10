// This file is part of the CircuitPython project: https://circuitpython.org
//
// SPDX-FileCopyrightText: Copyright (c) 2026 Vladimir Smitka
//
// SPDX-License-Identifier: MIT

// A small deflate encoder for the host side of PB_SPI_WRITE_Z (RFC 1951): matches from a hash of
// three bytes and from one and two bytes back (a run of one RGB565 colour), written with the
// fixed Huffman codes. Display data shrinks well with that; anything else is sent plain.

#include <string.h>

#include "deflate.h"

#define HASH_BITS 12
#define MIN_MATCH 3
#define MAX_MATCH 258

typedef struct {
    uint8_t *out;
    size_t cap, at;
    uint32_t bits;
    int nbits;
    int full;
} bitwriter_t;

static void _bits(bitwriter_t *w, uint32_t value, int n) {
    w->bits |= value << w->nbits;
    w->nbits += n;
    while (w->nbits >= 8) {
        if (w->at >= w->cap) {
            w->full = 1;
            w->nbits = 0;
            return;
        }
        w->out[w->at++] = (uint8_t)w->bits;
        w->bits >>= 8;
        w->nbits -= 8;
    }
}

// A Huffman code goes out most significant bit first.
static void _code(bitwriter_t *w, uint32_t code, int n) {
    uint32_t r = 0;
    for (int i = 0; i < n; i++) {
        r = (r << 1) | ((code >> i) & 1);
    }
    _bits(w, r, n);
}

static void _symbol(bitwriter_t *w, int s) {
    if (s < 144) {
        _code(w, 0x30 + s, 8);
    } else if (s < 256) {
        _code(w, 0x190 + s - 144, 9);
    } else if (s < 280) {
        _code(w, s - 256, 7);
    } else {
        _code(w, 0xC0 + s - 280, 8);
    }
}

static const uint16_t _len_base[29] = {
    3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258
};
static const uint8_t _len_extra[29] = {
    0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0
};
static const uint16_t _dist_base[24] = {
    1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073
};
static const uint8_t _dist_extra[24] = {
    0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10
};

static void _match(bitwriter_t *w, int len, int dist) {
    int i = 28;
    while (_len_base[i] > len) {
        i--;
    }
    _symbol(w, 257 + i);
    _bits(w, len - _len_base[i], _len_extra[i]);
    int d = 23;
    while (_dist_base[d] > dist) {
        d--;
    }
    _code(w, d, 5);
    _bits(w, dist - _dist_base[d], _dist_extra[d]);
}

static int _hash(const uint8_t *p) {
    return ((p[0] << 8 ^ p[1] << 4 ^ p[2]) * 2654435761u) >> (32 - HASH_BITS);
}

static int _length(const uint8_t *in, size_t len, size_t at, size_t from) {
    size_t most = len - at < MAX_MATCH ? len - at : MAX_MATCH;
    size_t n = 0;
    while (n < most && in[from + n] == in[at + n]) {
        n++;
    }
    return (int)n;
}

size_t pb_deflate(const uint8_t *in, size_t len, uint8_t *out, size_t cap) {
    static int16_t head[1 << HASH_BITS];
    if (len > PB_DEFLATE_MAX_IN) {
        return 0;
    }
    memset(head, 0xff, sizeof(head));
    bitwriter_t w = { out, cap, 0, 0, 0, 0 };
    _bits(&w, 1, 1);                    // the final block
    _bits(&w, 1, 2);                    // fixed Huffman codes
    size_t at = 0;
    while (at < len && !w.full) {
        int best = 0;
        size_t best_from = 0;
        if (len - at >= MIN_MATCH) {
            int h = _hash(in + at);
            size_t candidates[3] = { at >= 1 ? at - 1 : at, at >= 2 ? at - 2 : at, head[h] >= 0 ? (size_t)head[h] : at };
            for (int c = 0; c < 3; c++) {
                if (candidates[c] < at) {
                    int n = _length(in, len, at, candidates[c]);
                    if (n > best) {
                        best = n;
                        best_from = candidates[c];
                    }
                }
            }
        }
        int step = 1;
        if (best >= MIN_MATCH) {
            _match(&w, best, (int)(at - best_from));
            step = best;
        } else {
            _symbol(&w, in[at]);
        }
        for (int i = 0; i < step; i++, at++) {
            if (len - at >= MIN_MATCH) {
                head[_hash(in + at)] = (int16_t)at;
            }
        }
    }
    _symbol(&w, 256);
    if (w.nbits > 0) {
        _bits(&w, 0, 8 - w.nbits);
    }
    return w.full ? 0 : w.at;
}
